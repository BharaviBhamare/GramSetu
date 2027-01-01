"""
GramSetu Reusable, Idempotent Government Scheme Ingestion CLI

Features:
- Loads verified scheme catalog JSON (default: data/schemes/verified_schemes_catalog.json).
- Deduplicates by scheme_code AND normalized lowercase scheme_name.
- Preserves existing scheme records (including scheme_status='under_verification') without deleting data.
- Enforces PostgreSQL CHECK constraints (pending sources, valid rule_type, non-empty accepted_formats).
- Distinguishes:
    1) official_info_url       -> scheme_sources (source_type='government_portal', verification_status='pending')
    2) application_portal_url  -> schemes.application_url
    3) direct_form_url         -> scheme_sources (source_type='other', source_title='Direct Registration Form: ...')
       ONLY stored when explicitly provided and not rejected by URL validation.
- Optional live HTTP reachability validation (--validate-urls) with polite timeouts & error logging.
- Outputs detailed import summary JSON (--report).

Usage:
    python backend/scripts/ingest_schemes.py --validate-urls
    python backend/scripts/ingest_schemes.py --dry-run
"""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys
from typing import Any, Dict, List, Optional, Tuple

import httpx

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_ROOT = PROJECT_ROOT / "backend"
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.core.database import SessionLocal
from database.models.government_department import GovernmentDepartment
from database.models.scheme import Scheme
from database.models.scheme_application_checklist import SchemeApplicationChecklist
from database.models.scheme_application_checklist_item import SchemeApplicationChecklistItem
from database.models.scheme_document_requirement import SchemeDocumentRequirement
from database.models.scheme_rule import SchemeRule
from database.models.scheme_source import SchemeSource

DEFAULT_CATALOG = PROJECT_ROOT / "data" / "schemes" / "verified_schemes_catalog.json"
DEFAULT_REPORT = PROJECT_ROOT / "data" / "schemes" / "last_ingestion_report.json"

ALLOWED_RULE_TYPES = {
    "age", "income", "occupation", "land_ownership", "residence", "category", "family", "other"
}
ALLOWED_FREQUENCIES = {"one_time", "monthly", "quarterly", "yearly", "other"}
ALLOWED_LEVELS = {"central", "state", "district", "local"}
ALLOWED_CHECKLIST_ITEM_TYPES = {
    "registration", "document", "verification", "application", "payment", "follow_up", "other"
}
DIRECT_FORM_PREFIX = "Direct Registration Form:"

USER_AGENT = "GramSetu-SchemeValidator/1.0 (+public-info-verification)"


def _norm_name(name: str) -> str:
    return re.sub(r"\s+", " ", (name or "").strip().casefold())


def _is_valid_http_url(url: Optional[str]) -> bool:
    if not url or not isinstance(url, str):
        return False
    return url.startswith("https://") or url.startswith("http://")


def _probe_url(client: httpx.Client, url: str) -> Dict[str, Any]:
    """Politely check URL reachability without bypassing access controls."""
    try:
        resp = client.head(url, follow_redirects=True)
        # Some government portals reject HEAD with 403/405 even when GET works.
        if resp.status_code in (403, 405, 400, 501):
            resp = client.get(url, follow_redirects=True)
        ok = 200 <= resp.status_code < 400
        return {
            "url": url,
            "ok": ok,
            "status_code": resp.status_code,
            "final_url": str(resp.url),
            "error": None if ok else f"HTTP {resp.status_code}",
        }
    except Exception as exc:
        return {
            "url": url,
            "ok": False,
            "status_code": None,
            "final_url": None,
            "error": f"{type(exc).__name__}: {str(exc)[:180]}",
        }


def _get_or_create_department(
    db,
    name: str,
    level: str,
    state: Optional[str],
    cache: Dict[Tuple[str, str, str], GovernmentDepartment],
    dry_run: bool,
) -> Optional[GovernmentDepartment]:
    if not name:
        return None
    lvl = level if level in ALLOWED_LEVELS else "central"
    key = (_norm_name(name), lvl, _norm_name(state or ""))
    if key in cache:
        return cache[key]

    existing = (
        db.query(GovernmentDepartment)
        .filter(
            GovernmentDepartment.department_name == name,
            GovernmentDepartment.department_level == lvl,
        )
        .first()
    )
    if existing:
        cache[key] = existing
        return existing

    dept = GovernmentDepartment(
        department_name=name,
        department_level=lvl,
        state=state,
        description=f"Official {lvl} government department ingested via GramSetu catalog.",
        is_active=True,
    )
    if not dry_run:
        db.add(dept)
        db.flush()
    cache[key] = dept
    return dept


def ingest_catalog(
    catalog_path: Path,
    validate_urls: bool = False,
    dry_run: bool = False,
    report_path: Optional[Path] = None,
) -> Dict[str, Any]:
    raw = json.loads(catalog_path.read_text(encoding="utf-8"))
    entries: List[Dict[str, Any]] = raw.get("schemes", [])
    now = datetime.now(timezone.utc)

    summary: Dict[str, Any] = {
        "ran_at": now.isoformat(),
        "catalog_path": str(catalog_path),
        "dry_run": dry_run,
        "validate_urls": validate_urls,
        "discovered": len(entries),
        "imported": 0,
        "updated": 0,
        "skipped": 0,
        "failed": 0,
        "direct_forms_added": 0,
        "direct_forms_rejected": 0,
        "url_checks": {"checked": 0, "ok": 0, "unreachable": 0, "details": []},
        "errors": [],
        "categories": sorted({e.get("scheme_category") for e in entries if e.get("scheme_category")}),
        "states": sorted({e.get("state") or "All India" for e in entries}),
    }

    url_cache: Dict[str, Dict[str, Any]] = {}
    client: Optional[httpx.Client] = None
    if validate_urls:
        client = httpx.Client(
            timeout=httpx.Timeout(8.0, connect=5.0),
            headers={"User-Agent": USER_AGENT, "Accept": "text/html,application/xhtml+xml,*/*;q=0.8"},
            verify=True,
        )

    def check_url(url: Optional[str]) -> Optional[Dict[str, Any]]:
        if not validate_urls or not _is_valid_http_url(url) or client is None:
            return None
        if url in url_cache:
            return url_cache[url]
        res = _probe_url(client, url)
        url_cache[url] = res
        summary["url_checks"]["checked"] += 1
        if res["ok"]:
            summary["url_checks"]["ok"] += 1
        else:
            summary["url_checks"]["unreachable"] += 1
        summary["url_checks"]["details"].append(res)
        return res

    db = SessionLocal()
    try:
        dept_cache: Dict[Tuple[str, str, str], GovernmentDepartment] = {}
        existing_by_code = {
            s.scheme_code: s for s in db.query(Scheme).all() if s.scheme_code
        }
        existing_by_name = {
            _norm_name(s.scheme_name): s for s in db.query(Scheme).all()
        }

        for entry in entries:
            code = (entry.get("scheme_code") or "").strip() or None
            name = (entry.get("scheme_name") or "").strip()
            if not name:
                summary["failed"] += 1
                summary["errors"].append({"scheme_code": code, "error": "Missing scheme_name"})
                continue

            try:
                info_url = entry.get("official_info_url")
                portal_url = entry.get("application_portal_url")
                direct_url = entry.get("direct_form_url")

                info_probe = check_url(info_url) if _is_valid_http_url(info_url) else None
                portal_probe = check_url(portal_url) if _is_valid_http_url(portal_url) else None
                direct_probe = check_url(direct_url) if _is_valid_http_url(direct_url) else None

                # Never store a direct_form_url that fails live validation with 404/410
                if direct_probe is not None and not direct_probe["ok"] and direct_probe.get("status_code") in (404, 410):
                    summary["direct_forms_rejected"] += 1
                    summary["errors"].append({
                        "scheme_code": code,
                        "error": f"Rejected direct_form_url ({direct_probe['status_code']}): {direct_url}",
                    })
                    direct_url = None

                existing = (existing_by_code.get(code) if code else None) or existing_by_name.get(_norm_name(name))

                if existing:
                    touched = False
                    # Preserve existing status and verified fields; only fill missing category or direct form source
                    if not existing.scheme_category and entry.get("scheme_category"):
                        if not dry_run:
                            existing.scheme_category = entry["scheme_category"]
                        touched = True
                    if not existing.application_url and _is_valid_http_url(portal_url):
                        if not dry_run:
                            existing.application_url = portal_url
                        touched = True

                    # Add verified direct registration form source if missing
                    if _is_valid_http_url(direct_url) and not dry_run:
                        has_direct = (
                            db.query(SchemeSource)
                            .filter(
                                SchemeSource.scheme_id == existing.scheme_id,
                                SchemeSource.source_url == direct_url,
                            )
                            .first()
                        )
                        if not has_direct:
                            db.add(SchemeSource(
                                scheme_id=existing.scheme_id,
                                source_title=f"{DIRECT_FORM_PREFIX} {existing.scheme_name}",
                                source_url=direct_url,
                                source_type="other",
                                verification_status="pending",
                                last_checked_at=now if direct_probe else None,
                            ))
                            summary["direct_forms_added"] += 1
                            touched = True

                    if touched and not dry_run:
                        db.commit()
                        summary["updated"] += 1
                    else:
                        summary["skipped"] += 1
                    continue

                # Insert new scheme safely with under_verification status
                dept = _get_or_create_department(
                    db=db,
                    name=entry.get("department_name") or "",
                    level=entry.get("department_level") or entry.get("government_level") or "central",
                    state=entry.get("state"),
                    cache=dept_cache,
                    dry_run=dry_run,
                )

                gov_level = entry.get("government_level") or "central"
                if gov_level not in ALLOWED_LEVELS:
                    gov_level = "central"

                freq = entry.get("benefit_frequency")
                if freq is not None and freq not in ALLOWED_FREQUENCIES:
                    freq = "other"

                amount = entry.get("benefit_amount")
                if amount is not None and (not isinstance(amount, (int, float)) or amount < 0):
                    amount = None

                if dry_run:
                    summary["imported"] += 1
                    continue

                scheme = Scheme(
                    scheme_code=code,
                    scheme_name=name,
                    description=entry.get("description") or name,
                    department_id=dept.department_id if dept else None,
                    government_level=gov_level,
                    state=entry.get("state"),
                    scheme_category=entry.get("scheme_category"),
                    benefit_type=entry.get("benefit_type"),
                    benefit_amount=amount,
                    benefit_frequency=freq,
                    application_url=portal_url if _is_valid_http_url(portal_url) else None,
                    scheme_status="under_verification",
                )
                db.add(scheme)
                db.flush()

                # Official Information URL source
                primary_source: Optional[SchemeSource] = None
                if _is_valid_http_url(info_url):
                    primary_source = SchemeSource(
                        scheme_id=scheme.scheme_id,
                        source_title=entry.get("data_source") or f"Official Portal: {name}",
                        source_url=info_url,
                        source_type="government_portal",
                        verification_status="pending",
                        last_checked_at=now if info_probe else None,
                    )
                    db.add(primary_source)
                    db.flush()

                # Direct Registration Form URL source (only if explicitly verified/present)
                if _is_valid_http_url(direct_url):
                    db.add(SchemeSource(
                        scheme_id=scheme.scheme_id,
                        source_title=f"{DIRECT_FORM_PREFIX} {name}",
                        source_url=direct_url,
                        source_type="other",
                        verification_status="pending",
                        last_checked_at=now if direct_probe else None,
                    ))
                    summary["direct_forms_added"] += 1

                # Eligibility rules
                for r in entry.get("rules", []):
                    rtype = r.get("rule_type") or "other"
                    if rtype not in ALLOWED_RULE_TYPES:
                        rtype = "other"
                    db.add(SchemeRule(
                        scheme_id=scheme.scheme_id,
                        source_id=primary_source.source_id if primary_source else None,
                        rule_name=r.get("rule_name") or "Eligibility",
                        rule_description=r.get("rule_description"),
                        rule_type=rtype,
                        conditions=r.get("conditions") if isinstance(r.get("conditions"), dict) else {},
                        rule_version=1,
                        verification_status="pending",
                    ))

                # Required documents
                for d in entry.get("documents", []):
                    db.add(SchemeDocumentRequirement(
                        scheme_id=scheme.scheme_id,
                        document_type=d.get("document_type") or "other",
                        document_name=d.get("document_name") or "Supporting Document",
                        description=d.get("description"),
                        is_mandatory=bool(d.get("is_mandatory", True)),
                        accepted_formats=["pdf", "jpg", "jpeg", "png"],
                        max_file_size_mb=10,
                        verification_required=True,
                        requirement_status="under_review",
                    ))

                # Application checklist & steps
                steps = entry.get("application_steps", [])
                if steps:
                    checklist = SchemeApplicationChecklist(
                        scheme_id=scheme.scheme_id,
                        checklist_title=f"{name} Application Checklist",
                        checklist_description=f"Official reference steps for {name} (verify latest process on portal).",
                        checklist_version="1.0",
                        checklist_status="active",
                    )
                    db.add(checklist)
                    db.flush()
                    for idx, st in enumerate(steps, start=1):
                        raw_item_type = st.get("item_type") or "other"
                        if raw_item_type == "document_preparation":
                            raw_item_type = "document"
                        if raw_item_type not in ALLOWED_CHECKLIST_ITEM_TYPES:
                            raw_item_type = "other"
                        db.add(SchemeApplicationChecklistItem(
                            checklist_id=checklist.checklist_id,
                            item_title=st.get("title") or f"Step {idx}",
                            item_description=st.get("description"),
                            item_type=raw_item_type,
                            is_mandatory=bool(st.get("is_mandatory", True)),
                            display_order=idx,
                        ))

                db.commit()
                if code:
                    existing_by_code[code] = scheme
                existing_by_name[_norm_name(name)] = scheme
                summary["imported"] += 1

            except Exception as exc:
                db.rollback()
                dept_cache.clear()
                summary["failed"] += 1
                summary["errors"].append({
                    "scheme_code": code,
                    "scheme_name": name,
                    "error": f"{type(exc).__name__}: {str(exc)[:240]}",
                })
    finally:
        db.close()
        if client is not None:
            client.close()

    if report_path:
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="GramSetu Idempotent Government Scheme Ingestion")
    parser.add_argument("--catalog", type=Path, default=DEFAULT_CATALOG)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    parser.add_argument("--validate-urls", action="store_true", help="Politely probe official URLs for reachability")
    parser.add_argument("--dry-run", action="store_true", help="Simulate import without committing changes")
    args = parser.parse_args()

    result = ingest_catalog(
        catalog_path=args.catalog,
        validate_urls=args.validate_urls,
        dry_run=args.dry_run,
        report_path=args.report,
    )
    print(json.dumps({
        "discovered": result["discovered"],
        "imported": result["imported"],
        "updated": result["updated"],
        "skipped": result["skipped"],
        "failed": result["failed"],
        "direct_forms_added": result["direct_forms_added"],
        "direct_forms_rejected": result["direct_forms_rejected"],
        "url_checks": {
            "checked": result["url_checks"]["checked"],
            "ok": result["url_checks"]["ok"],
            "unreachable": result["url_checks"]["unreachable"],
        },
        "errors_count": len(result["errors"]),
        "errors": result["errors"][:10],
        "categories": result["categories"],
        "states": result["states"],
        "report_path": str(args.report),
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

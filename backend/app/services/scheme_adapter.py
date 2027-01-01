"""
GramSetu Backend - Scheme & Profile Adapter Service

Bridges PostgreSQL SQLAlchemy models (Scheme, SchemeRule, SchemeSource,
SchemeDocumentRequirement, SchemeApplicationChecklist, BenefitRelationship,
CitizenProfile) with the dictionary shapes expected by ai-engine modules.
"""

from datetime import date
from decimal import Decimal
from typing import Any, Dict, List, Optional
from uuid import UUID

from sqlalchemy.orm import Session

from database.models.benefit_relationship import BenefitRelationship
from database.models.citizen_profile import CitizenProfile
from database.models.scheme import Scheme
from database.models.scheme_application_checklist import SchemeApplicationChecklist
from database.models.scheme_application_checklist_item import SchemeApplicationChecklistItem
from database.models.scheme_document_requirement import SchemeDocumentRequirement
from database.models.scheme_rule import SchemeRule
from database.models.scheme_source import SchemeSource


VISIBLE_SCHEME_STATUSES = ("active", "under_verification")


def _to_json_value(value: Any) -> Any:
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, UUID):
        return str(value)
    if isinstance(value, date):
        return value.isoformat()
    return value


def compute_age(dob: Optional[date]) -> Optional[int]:
    if not dob:
        return None
    today = date.today()
    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))


def citizen_profile_to_dict(
    profile: Optional[CitizenProfile],
    extra: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    data: Dict[str, Any] = {}
    if profile is not None:
        age = compute_age(profile.date_of_birth)
        data = {
            "full_name": profile.full_name,
            "age": age,
            "gender": profile.gender,
            "state": profile.state,
            "district": profile.district,
            "taluka": profile.taluka,
            "village": profile.village,
            "pincode": profile.pincode,
            "occupation": profile.occupation,
            "annual_income": float(profile.annual_income) if profile.annual_income is not None else None,
            "social_category": profile.social_category,
            "is_farmer": bool(profile.is_farmer),
        }
    if extra:
        for key, value in extra.items():
            if value is not None:
                data[key] = value
    return data


def _merge_rule_conditions(rules: List[SchemeRule]) -> Dict[str, Any]:
    """
    Merge SchemeRule JSONB conditions into the flat eligibility dictionary
    consumed by ai-engine/scheme_intelligence/eligibility_engine.py.
    """
    eligibility: Dict[str, Any] = {}
    for rule in rules:
        conditions = rule.conditions if isinstance(rule.conditions, dict) else {}
        for key, value in conditions.items():
            if key in ("verification_required", "review_required"):
                continue
            eligibility[key] = value
    return eligibility


def load_scheme_bundle(
    db: Session,
    scheme_ids: Optional[List[UUID]] = None,
    include_unverified: bool = True,
) -> List[Dict[str, Any]]:
    """
    Load schemes together with rules, sources, document requirements,
    checklists, and relationships in batched queries (no N+1).
    """
    query = db.query(Scheme)
    if scheme_ids:
        query = query.filter(Scheme.scheme_id.in_(scheme_ids))
    elif include_unverified:
        query = query.filter(Scheme.scheme_status.in_(VISIBLE_SCHEME_STATUSES))
    else:
        query = query.filter(Scheme.scheme_status == "active")

    schemes = query.order_by(Scheme.scheme_name.asc()).all()
    if not schemes:
        return []

    ids = [s.scheme_id for s in schemes]

    rules_by_scheme: Dict[UUID, List[SchemeRule]] = {}
    for r in db.query(SchemeRule).filter(SchemeRule.scheme_id.in_(ids)).all():
        rules_by_scheme.setdefault(r.scheme_id, []).append(r)

    sources_by_scheme: Dict[UUID, List[SchemeSource]] = {}
    for src in db.query(SchemeSource).filter(SchemeSource.scheme_id.in_(ids)).all():
        sources_by_scheme.setdefault(src.scheme_id, []).append(src)

    docs_by_scheme: Dict[UUID, List[SchemeDocumentRequirement]] = {}
    for doc in db.query(SchemeDocumentRequirement).filter(
        SchemeDocumentRequirement.scheme_id.in_(ids)
    ).all():
        docs_by_scheme.setdefault(doc.scheme_id, []).append(doc)

    checklists = db.query(SchemeApplicationChecklist).filter(
        SchemeApplicationChecklist.scheme_id.in_(ids)
    ).all()
    checklist_ids = [c.checklist_id for c in checklists]
    items_by_checklist: Dict[UUID, List[SchemeApplicationChecklistItem]] = {}
    if checklist_ids:
        for item in (
            db.query(SchemeApplicationChecklistItem)
            .filter(SchemeApplicationChecklistItem.checklist_id.in_(checklist_ids))
            .order_by(SchemeApplicationChecklistItem.display_order.asc())
            .all()
        ):
            items_by_checklist.setdefault(item.checklist_id, []).append(item)

    checklists_by_scheme: Dict[UUID, List[Dict[str, Any]]] = {}
    for c in checklists:
        checklists_by_scheme.setdefault(c.scheme_id, []).append({
            "checklist_id": str(c.checklist_id),
            "title": c.checklist_title,
            "description": c.checklist_description,
            "status": c.checklist_status,
            "items": [
                {
                    "checklist_item_id": str(item.checklist_item_id),
                    "title": item.item_title,
                    "description": item.item_description,
                    "item_type": item.item_type,
                    "is_mandatory": bool(item.is_mandatory),
                    "display_order": item.display_order,
                    "estimated_days": item.estimated_days,
                }
                for item in items_by_checklist.get(c.checklist_id, [])
            ],
        })

    rels_by_source: Dict[UUID, List[BenefitRelationship]] = {}
    for rel in db.query(BenefitRelationship).filter(
        BenefitRelationship.source_scheme_id.in_(ids)
    ).all():
        rels_by_source.setdefault(rel.source_scheme_id, []).append(rel)

    bundles: List[Dict[str, Any]] = []
    for scheme in schemes:
        rules = rules_by_scheme.get(scheme.scheme_id, [])
        sources = sources_by_scheme.get(scheme.scheme_id, [])
        doc_reqs = docs_by_scheme.get(scheme.scheme_id, [])
        scheme_checklists = checklists_by_scheme.get(scheme.scheme_id, [])
        rels = rels_by_source.get(scheme.scheme_id, [])

        flat_steps: List[Dict[str, Any]] = []
        for cl in scheme_checklists:
            for item in cl["items"]:
                flat_steps.append({
                    "title": item["title"],
                    "description": item["description"],
                    "source": [src.source_url for src in sources],
                })

        benefits_list: List[Dict[str, Any]] = []
        if scheme.benefit_type or scheme.benefit_amount is not None:
            benefits_list.append({
                "benefit_type": scheme.benefit_type or "financial_assistance",
                "amount": _to_json_value(scheme.benefit_amount),
                "frequency": scheme.benefit_frequency,
                "description": scheme.description,
            })

        categories = [scheme.scheme_category] if scheme.scheme_category else []
        states = [scheme.state] if scheme.state else []

        official_info_source = next(
            (src for src in sources if src.source_type == "government_portal"),
            None,
        )
        direct_form_source = next(
            (
                src for src in sources
                if src.source_type == "other"
                and (src.source_title or "").startswith("Direct Registration Form:")
            ),
            None,
        )
        official_info_url = (
            official_info_source.source_url
            if official_info_source
            else (sources[0].source_url if sources else scheme.application_url)
        )
        application_portal_url = scheme.application_url
        direct_form_url = direct_form_source.source_url if direct_form_source else None

        bundles.append({
            "scheme_id": str(scheme.scheme_id),
            "scheme_code": scheme.scheme_code,
            "name": scheme.scheme_name,
            "scheme_name": scheme.scheme_name,
            "description": scheme.description,
            "government_level": scheme.government_level,
            "state": scheme.state,
            "states": states,
            "scheme_category": scheme.scheme_category,
            "categories": categories,
            "benefit_type": scheme.benefit_type,
            "benefit_amount": _to_json_value(scheme.benefit_amount),
            "benefit_frequency": scheme.benefit_frequency,
            "benefits": benefits_list,
            "is_active": scheme.scheme_status in VISIBLE_SCHEME_STATUSES,
            "scheme_status": scheme.scheme_status,
            "is_verified": scheme.scheme_status == "active",
            "application_url": scheme.application_url,
            "official_source": official_info_url,
            "official_info_url": official_info_url,
            "application_portal_url": application_portal_url,
            "direct_form_url": direct_form_url,
            "sources": [
                {
                    "source_id": str(src.source_id),
                    "source_title": src.source_title,
                    "source_url": src.source_url,
                    "source_type": src.source_type,
                    "verification_status": src.verification_status,
                    "last_checked_at": src.last_checked_at.isoformat() if src.last_checked_at else None,
                }
                for src in sources
            ],
            "eligibility": _merge_rule_conditions(rules),
            "rules": [
                {
                    "rule_id": str(r.rule_id),
                    "rule_name": r.rule_name,
                    "rule_description": r.rule_description,
                    "rule_type": r.rule_type,
                    "conditions": r.conditions,
                    "rule_version": r.rule_version,
                    "verification_status": r.verification_status,
                }
                for r in rules
            ],
            "documents": [
                {
                    "document_id": str(d.requirement_id),
                    "document_type": d.document_type,
                    "name": d.document_name,
                    "description": d.description,
                    "mandatory": bool(d.is_mandatory),
                    "accepted_formats": d.accepted_formats,
                    "max_file_size_mb": d.max_file_size_mb,
                    "requirement_status": d.requirement_status,
                }
                for d in doc_reqs
            ],
            "checklists": scheme_checklists,
            "application_steps": flat_steps,
            "relationships": [
                {
                    "relationship_id": str(rel.relationship_id),
                    "target_scheme_id": str(rel.target_scheme_id),
                    "type": rel.relationship_type,
                    "explanation": rel.explanation,
                    "verification_status": rel.verification_status,
                    "conditions": rel.conditions,
                }
                for rel in rels
            ],
            "restrictions": {},
        })

    return bundles


def format_scheme_summary(scheme: Scheme) -> Dict[str, Any]:
    return {
        "scheme_id": str(scheme.scheme_id),
        "scheme_code": scheme.scheme_code,
        "scheme_name": scheme.scheme_name,
        "description": scheme.description,
        "department_id": str(scheme.department_id) if scheme.department_id else None,
        "government_level": scheme.government_level,
        "state": scheme.state,
        "scheme_category": scheme.scheme_category,
        "benefit_type": scheme.benefit_type,
        "benefit_amount": scheme.benefit_amount,
        "benefit_frequency": scheme.benefit_frequency,
        "application_url": scheme.application_url,
        "application_start_date": scheme.application_start_date,
        "application_end_date": scheme.application_end_date,
        "scheme_status": scheme.scheme_status,
        "created_at": scheme.created_at,
        "updated_at": scheme.updated_at,
    }

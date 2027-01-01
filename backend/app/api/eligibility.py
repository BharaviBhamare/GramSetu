"""
GramSetu Backend - Eligibility Check API

Evaluates citizen eligibility against real PostgreSQL Scheme + SchemeRule
records using ai-engine/scheme_intelligence/eligibility_engine.py.
Persists checks for authenticated users into eligibility_checks.
"""

from pathlib import Path
import sys
from typing import Any, Dict, List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

PROJECT_ROOT = Path(__file__).resolve().parents[3]
AI_ENGINE_ROOT = PROJECT_ROOT / "ai-engine"
if str(AI_ENGINE_ROOT) not in sys.path:
    sys.path.insert(0, str(AI_ENGINE_ROOT))

from app.api.auth import get_current_user
from app.core.database import get_db
from app.core.security import decode_access_token
from app.services.monitoring import monitor
from app.services.scheme_adapter import citizen_profile_to_dict, load_scheme_bundle
from database.models.citizen_profile import CitizenProfile
from database.models.eligibility_check import EligibilityCheck
from database.models.user import User
from scheme_intelligence.eligibility_engine import evaluate_eligibility
from scheme_intelligence.restriction_checker import check_restrictions


router = APIRouter()
optional_bearer = HTTPBearer(auto_error=False)


class EligibilityCheckRequest(BaseModel):
    scheme_id: Optional[UUID] = None
    include_unverified: bool = True
    age: Optional[int] = Field(default=None, ge=0, le=120)
    annual_income: Optional[float] = Field(default=None, ge=0)
    gender: Optional[str] = None
    state: Optional[str] = None
    occupation: Optional[str] = None
    social_category: Optional[str] = None
    marital_status: Optional[str] = None
    residence_type: Optional[str] = None
    education_level: Optional[str] = None
    employment_status: Optional[str] = None
    is_farmer: Optional[bool] = None
    is_student: Optional[bool] = None
    extra: Dict[str, Any] = Field(default_factory=dict)


def _get_optional_user(
    credentials: HTTPAuthorizationCredentials = Depends(optional_bearer),
    db: Session = Depends(get_db),
) -> Optional[User]:
    if not credentials:
        return None
    try:
        payload = decode_access_token(credentials.credentials)
        uid = UUID(payload["sub"])
        user = db.query(User).filter(User.user_id == uid).first()
        if user and user.account_status == "active":
            return user
    except (jwt.PyJWTError, ValueError, TypeError, KeyError):
        return None
    return None


@router.post("/check")
def check_scheme_eligibility(
    payload: EligibilityCheckRequest,
    optional_user: Optional[User] = Depends(_get_optional_user),
    db: Session = Depends(get_db),
):
    profile_obj = None
    if optional_user:
        profile_obj = (
            db.query(CitizenProfile)
            .filter(CitizenProfile.user_id == optional_user.user_id)
            .first()
        )

    overrides = {
        "age": payload.age,
        "annual_income": payload.annual_income,
        "gender": payload.gender,
        "state": payload.state,
        "occupation": payload.occupation,
        "social_category": payload.social_category,
        "marital_status": payload.marital_status,
        "residence_type": payload.residence_type,
        "education_level": payload.education_level,
        "employment_status": payload.employment_status,
        "is_farmer": payload.is_farmer,
        "is_student": payload.is_student,
        **(payload.extra or {}),
    }
    user_profile = citizen_profile_to_dict(profile_obj, extra=overrides)

    scheme_ids = [payload.scheme_id] if payload.scheme_id else None
    bundles = load_scheme_bundle(
        db,
        scheme_ids=scheme_ids,
        include_unverified=payload.include_unverified,
    )
    if payload.scheme_id and not bundles:
        raise HTTPException(status_code=404, detail="Scheme not found.")

    results: List[Dict[str, Any]] = []
    for bundle in bundles:
        eval_res = evaluate_eligibility(user_profile, bundle)
        restriction = check_restrictions(user_profile, bundle)

        rule_verification_statuses = [
            r.get("verification_status") for r in bundle.get("rules", [])
        ]
        has_unverified_rules = (
            not bundle.get("is_verified")
            or any(s != "verified" for s in rule_verification_statuses)
        )

        # Never claim confirmed eligibility if rules are unverified or empty
        status = eval_res["status"]
        if not restriction["allowed"]:
            status = "ineligible"
        elif status == "eligible" and not bundle.get("eligibility"):
            status = "needs_information"

        explanation_parts = []
        if has_unverified_rules:
            explanation_parts.append(
                "Scheme rules are still pending official verification. Treat this result as preliminary."
            )
        if eval_res["missing_fields"]:
            explanation_parts.append(
                f"Missing profile details: {', '.join(eval_res['missing_fields'])}."
            )
        if restriction["blocked_reasons"]:
            explanation_parts.extend(restriction["blocked_reasons"])

        item = {
            "scheme_id": bundle["scheme_id"],
            "scheme_code": bundle["scheme_code"],
            "scheme_name": bundle["scheme_name"],
            "scheme_status": bundle["scheme_status"],
            "is_verified": bundle["is_verified"],
            "status": status,
            "is_eligible": status == "eligible" and not has_unverified_rules,
            "preliminary": has_unverified_rules,
            "matched_rules": eval_res["matched_rules"],
            "failed_rules": eval_res["failed_rules"] + restriction["blocked_reasons"],
            "missing_fields": eval_res["missing_fields"],
            "documents": bundle["documents"],
            "official_source": bundle["official_source"],
            "application_url": bundle["application_url"],
            "explanation": " ".join(explanation_parts) or "Preliminary rule check completed.",
        }
        results.append(item)

        if optional_user:
            try:
                max_rule_ver = max(
                    (int(r.get("rule_version", 1)) for r in bundle.get("rules", [])),
                    default=1,
                )
                record = EligibilityCheck(
                    user_id=optional_user.user_id,
                    scheme_id=UUID(bundle["scheme_id"]),
                    result_status=status,
                    matched_rules=item["matched_rules"],
                    failed_rules=item["failed_rules"],
                    missing_information=item["missing_fields"],
                    explanation=item["explanation"],
                    engine_version="1.0",
                    rule_version=max_rule_ver,
                )
                db.add(record)
                db.commit()
            except Exception as exc:
                db.rollback()
                monitor.record_exception("eligibility_persist", exc)

    return {
        "total_checked": len(results),
        "results": results,
        "disclaimer": (
            "Preliminary eligibility guidance based on available GramSetu records. "
            "Final eligibility is determined by the official government authority."
        ),
    }


@router.get("/history")
def get_eligibility_history(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    uid = UUID(str(current_user.user_id))
    rows = (
        db.query(EligibilityCheck)
        .filter(EligibilityCheck.user_id == uid)
        .order_by(EligibilityCheck.checked_at.desc())
        .limit(50)
        .all()
    )
    return {
        "total": len(rows),
        "checks": [
            {
                "eligibility_check_id": str(r.eligibility_check_id),
                "scheme_id": str(r.scheme_id),
                "result_status": r.result_status,
                "matched_rules": r.matched_rules,
                "failed_rules": r.failed_rules,
                "missing_information": r.missing_information,
                "explanation": r.explanation,
                "checked_at": r.checked_at.isoformat() if r.checked_at else None,
            }
            for r in rows
        ],
    }


class AlternativePathRequest(EligibilityCheckRequest):
    language: str = Field(default="en", pattern="^(en|mr|hi)$")


_ALT_TEXT = {
    "en": {
        "no_failed": "No recorded rule blocked you from this scheme based on the details provided, though final verification by the authority is still required.",
        "blocked": "Some recorded rule(s) did not match the details you entered. Below are alternative schemes from the GramSetu database with fewer or zero rule conflicts.",
        "missing_tip": "Complete the missing details ({fields}) for a sharper match.",
        "alt_reason_clean": "Zero conflicts with the details you entered in the same or related category.",
        "alt_reason_partial": "Fewer recorded rule conflicts than the selected scheme; review criteria carefully.",
        "unlock_state": "This scheme is state-specific. Check Central schemes (All India) or schemes for your state.",
        "unlock_age": "Age criterion did not match. Look for schemes open to your age group or household.",
        "unlock_income": "Income criterion did not match. Consider non-income-capped or credit/skill schemes.",
        "unlock_occ": "Occupation criterion did not match. Explore general welfare, health, or worker schemes.",
        "unlock_gender": "Gender-specific scheme. Check general or household-level alternatives below.",
        "unlock_generic": "Review the official guidelines and verify whether you qualify under an alternate category.",
        "disclaimer": "Preliminary alternative-path guidance based on current GramSetu database records (under verification). Final eligibility is decided by the official government authority.",
    },
    "mr": {
        "no_failed": "दिलेल्या माहितीनुसार या योजनेच्या कोणत्याही नोंदवलेल्या अटीने तुम्हाला अडवलेले नाही; अंतिम पडताळणी संबंधित अधिकारी करतील.",
        "blocked": "तुम्ही दिलेल्या माहितीनुसार काही नोंदवलेल्या अटी जुळल्या नाहीत. खालील पर्यायी योजनांमध्ये कमी किंवा शून्य अडथळे आहेत.",
        "missing_tip": "अधिक अचूक परिणामासाठी अपूर्ण माहिती ({fields}) भरा.",
        "alt_reason_clean": "दिलेल्या माहितीनुसार कोणताही नियम-संघर्ष नाही.",
        "alt_reason_partial": "निवडलेल्या योजनेपेक्षा कमी अडथळे आहेत; कृपया अटी तपासा.",
        "unlock_state": "ही योजना विशिष्ट राज्यासाठी आहे. केंद्र सरकारच्या (संपूर्ण भारत) किंवा तुमच्या राज्यातील योजना पहा.",
        "unlock_age": "वयाची अट जुळली नाही. तुमच्या वयोगटासाठी किंवा कुटुंबासाठी असलेल्या योजना पहा.",
        "unlock_income": "उत्पन्नाची अट जुळली नाही. उत्पन्न-मर्यादा नसलेल्या किंवा कौशल्य/कर्ज योजना पहा.",
        "unlock_occ": "व्यवसायाची अट जुळली नाही. सामान्य कल्याण, आरोग्य किंवा कामगार योजना तपासा.",
        "unlock_gender": "ही विशिष्ट लिंगासाठीची योजना आहे. खालील सामान्य किंवा कौटुंबिक पर्याय पहा.",
        "unlock_generic": "अधिकृत मार्गदर्शक तत्त्वे तपासा आणि पर्यायी प्रवर्गासाठी पात्रता पहा.",
        "disclaimer": "हे प्राथमिक मार्गदर्शन सध्या उपलब्ध GramSetu नोंदींवर आधारित आहे. अंतिम पात्रता संबंधित शासकीय अधिकारी ठरवतात.",
    },
    "hi": {
        "no_failed": "दी गई जानकारी के अनुसार इस योजना के किसी दर्ज नियम से कोई बाधा नहीं मिली; अंतिम सत्यापन संबंधित अधिकारी करेंगे।",
        "blocked": "दी गई जानकारी के अनुसार कुछ दर्ज नियम मेल नहीं खाए। नीचे कम या शून्य बाधाओं वाली वैकल्पिक योजनाएँ दी गई हैं।",
        "missing_tip": "अधिक सटीक परिणाम के लिए अनुपलब्ध जानकारी ({fields}) भरें।",
        "alt_reason_clean": "दी गई जानकारी के अनुसार कोई नियम-टकराव नहीं है।",
        "alt_reason_partial": "चुनी गई योजना से कम बाधाएँ हैं; कृपया शर्तें ध्यान से पढ़ें।",
        "unlock_state": "यह योजना किसी विशेष राज्य के लिए है। केंद्रीय (संपूर्ण भारत) या अपने राज्य की योजनाएँ देखें।",
        "unlock_age": "आयु मानदंड मेल नहीं खाया। अपने आयु वर्ग या परिवार के लिए उपलब्ध योजनाएँ देखें।",
        "unlock_income": "आय सीमा मेल नहीं खाई। बिना आय सीमा या कौशल/ऋण योजनाएँ देखें।",
        "unlock_occ": "व्यवसाय मानदंड मेल नहीं खाया। सामान्य कल्याण, स्वास्थ्य या कामगार योजनाएँ देखें।",
        "unlock_gender": "यह विशेष लिंग-आधारित योजना है। नीचे सामान्य या पारिवारिक विकल्प देखें।",
        "unlock_generic": "आधिकारिक दिशानिर्देश देखें और वैकल्पिक श्रेणी में पात्रता सत्यापित करें।",
        "disclaimer": "यह प्रारंभिक मार्गदर्शन वर्तमान GramSetu डेटाबेस रिकॉर्ड पर आधारित है। अंतिम पात्रता संबंधित सरकारी अधिकारी तय करते हैं।",
    },
}


def _unlock_tips(failed_rules: List[str], txt: Dict[str, str]) -> List[str]:
    tips: List[str] = []
    joined = " ".join(failed_rules).casefold()
    if any(k in joined for k in ("state", "residence")):
        tips.append(txt["unlock_state"])
    if "age" in joined:
        tips.append(txt["unlock_age"])
    if "income" in joined:
        tips.append(txt["unlock_income"])
    if any(k in joined for k in ("occupation", "farmer", "student")):
        tips.append(txt["unlock_occ"])
    if "gender" in joined or "female" in joined:
        tips.append(txt["unlock_gender"])
    if failed_rules and not tips:
        tips.append(txt["unlock_generic"])
    return list(dict.fromkeys(tips))


@router.post("/alternatives")
def find_alternative_paths(
    payload: AlternativePathRequest,
    optional_user: Optional[User] = Depends(_get_optional_user),
    db: Session = Depends(get_db),
):
    """Why Not Eligible? – Alternative Path Finder using real PostgreSQL schemes."""
    txt = _ALT_TEXT.get(payload.language, _ALT_TEXT["en"])

    profile_obj = None
    if optional_user:
        profile_obj = (
            db.query(CitizenProfile)
            .filter(CitizenProfile.user_id == optional_user.user_id)
            .first()
        )
    overrides = {
        "age": payload.age,
        "annual_income": payload.annual_income,
        "gender": payload.gender,
        "state": payload.state,
        "occupation": payload.occupation,
        "social_category": payload.social_category,
        "marital_status": payload.marital_status,
        "residence_type": payload.residence_type,
        "education_level": payload.education_level,
        "employment_status": payload.employment_status,
        "is_farmer": payload.is_farmer,
        "is_student": payload.is_student,
        **(payload.extra or {}),
    }
    user_profile = citizen_profile_to_dict(profile_obj, extra=overrides)

    all_bundles = load_scheme_bundle(db, include_unverified=payload.include_unverified)
    if not all_bundles:
        return {"target": None, "alternatives": [], "disclaimer": txt["disclaimer"]}

    target_bundle = None
    if payload.scheme_id:
        target_id = str(payload.scheme_id)
        target_bundle = next((b for b in all_bundles if b["scheme_id"] == target_id), None)
        if not target_bundle:
            raise HTTPException(status_code=404, detail="Scheme not found.")

    evaluated = []
    for b in all_bundles:
        ev = evaluate_eligibility(user_profile, b)
        rest = check_restrictions(user_profile, b)
        failed = list(ev.get("failed_rules", [])) + list(rest.get("blocked_reasons", []))
        evaluated.append({
            "bundle": b,
            "status": "ineligible" if not rest["allowed"] else ev.get("status", "needs_information"),
            "matched_rules": ev.get("matched_rules", []),
            "failed_rules": failed,
            "missing_fields": ev.get("missing_fields", []),
        })

    target_result = None
    target_category = None
    target_failed_count = 1
    if target_bundle:
        t_row = next(e for e in evaluated if e["bundle"]["scheme_id"] == target_bundle["scheme_id"])
        target_category = target_bundle.get("scheme_category")
        target_failed_count = len(t_row["failed_rules"])
        tips = _unlock_tips(t_row["failed_rules"], txt)
        if t_row["missing_fields"]:
            tips.append(txt["missing_tip"].format(fields=", ".join(t_row["missing_fields"])))
        target_result = {
            "scheme_id": target_bundle["scheme_id"],
            "scheme_code": target_bundle.get("scheme_code"),
            "scheme_name": target_bundle["scheme_name"],
            "scheme_category": target_category,
            "state": target_bundle.get("state") or "All India",
            "status": t_row["status"],
            "matched_rules": t_row["matched_rules"],
            "failed_rules": t_row["failed_rules"],
            "missing_fields": t_row["missing_fields"],
            "summary": txt["blocked"] if t_row["failed_rules"] else txt["no_failed"],
            "how_to_unlock": tips,
            "official_info_url": target_bundle.get("official_info_url") or target_bundle.get("official_source"),
            "application_portal_url": target_bundle.get("application_portal_url") or target_bundle.get("application_url"),
            "direct_form_url": target_bundle.get("direct_form_url"),
        }

    # Rank genuine alternative schemes (0 failed rules preferred, same category boosted, All-India boosted)
    candidates = []
    for e in evaluated:
        b = e["bundle"]
        if target_bundle and b["scheme_id"] == target_bundle["scheme_id"]:
            continue
        fail_cnt = len(e["failed_rules"])
        if target_bundle and target_failed_count > 0 and fail_cnt > target_failed_count:
            continue
        if not target_bundle and fail_cnt > 0:
            continue

        score = 0
        if fail_cnt == 0:
            score += 50
        if target_category and b.get("scheme_category") == target_category:
            score += 30
        if e["matched_rules"]:
            score += len(e["matched_rules"]) * 12
        if not b.get("state"):
            score += 10
        elif user_profile.get("state") and str(b["state"]).casefold() == str(user_profile["state"]).casefold():
            score += 12
        if b.get("direct_form_url"):
            score += 5

        candidates.append((score, fail_cnt, e))

    candidates.sort(key=lambda x: (x[1], -x[0]))
    alternatives = []
    for score, fail_cnt, e in candidates[:6]:
        b = e["bundle"]
        alternatives.append({
            "scheme_id": b["scheme_id"],
            "scheme_code": b.get("scheme_code"),
            "scheme_name": b["scheme_name"],
            "scheme_category": b.get("scheme_category"),
            "government_level": b.get("government_level"),
            "state": b.get("state") or "All India",
            "status": e["status"],
            "scheme_status": b.get("scheme_status"),
            "matched_rules": e["matched_rules"],
            "failed_rules": e["failed_rules"],
            "missing_fields": e["missing_fields"],
            "why_alternative": txt["alt_reason_clean"] if fail_cnt == 0 else txt["alt_reason_partial"],
            "official_info_url": b.get("official_info_url") or b.get("official_source"),
            "application_portal_url": b.get("application_portal_url") or b.get("application_url"),
            "direct_form_url": b.get("direct_form_url"),
        })

    return {
        "target": target_result,
        "profile_used": {k: v for k, v in user_profile.items() if v not in (None, "")},
        "blocked_schemes_count": sum(1 for e in evaluated if e["failed_rules"]),
        "alternatives": alternatives,
        "disclaimer": txt["disclaimer"],
    }

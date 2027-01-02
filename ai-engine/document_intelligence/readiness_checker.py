"""
GramSetu AI - Document Readiness Checker

Checks a citizen's uploaded documents against a scheme's required documents
without claiming official government verification.
"""

from typing import Any, Dict, List


_DOC_TYPE_ALIASES = {
    "bank": "bank",
    "bank_details": "bank",
    "bank_account": "bank",
    "bank_proof": "bank",
    "passbook": "bank",
    "birth": "birth",
    "birth_certificate": "birth",
    "income": "income",
    "income_certificate": "income",
    "land": "land",
    "land_record": "land",
    "land_ownership": "land",
    "7_12": "land",
    "satbara": "land",
    "domicile": "residence",
    "residence": "residence",
    "identity": "identity",
    "identity_proof": "identity",
    "aadhaar": "identity",
    "aadhar": "identity",
    "id_proof": "identity",
    "caste": "caste",
    "caste_certificate": "caste",
    "education": "education",
    "marksheet": "education",
    "medical": "medical",
    "disability": "medical",
}


def _normalize_doc_type(raw: Any) -> str:
    val = str(raw or "").strip().casefold().replace("-", "_").replace(" ", "_")
    return _DOC_TYPE_ALIASES.get(val, val)


def check_document_readiness(
    user_documents: List[Dict[str, Any]],
    required_documents: List[Dict[str, Any]],
) -> Dict[str, Any]:
    if not required_documents:
        return {
            "ready": False,
            "total_required": 0,
            "available_count": 0,
            "missing_count": 0,
            "readiness_percentage": 0.0,
            "items": [],
            "message": "No verified document requirements are currently available for this scheme.",
            "official_verification": False,
        }

    uploaded_types = {
        _normalize_doc_type(doc.get("document_type"))
        for doc in (user_documents or [])
        if doc.get("document_type") and _normalize_doc_type(doc.get("document_type")) != "unknown"
    }

    items: List[Dict[str, Any]] = []
    available_count = 0

    for req in required_documents:
        raw_req_type = str(req.get("document_type") or "").strip().casefold()
        req_type = _normalize_doc_type(raw_req_type)
        req_name = req.get("name") or req.get("document_name") or raw_req_type
        is_present = bool(req_type and req_type in uploaded_types)
        if is_present:
            available_count += 1
        items.append({
            "document_type": raw_req_type,
            "document_name": req_name,
            "is_mandatory": bool(req.get("mandatory", req.get("is_mandatory", True))),
            "uploaded": is_present,
            "status": "uploaded_not_verified" if is_present else "missing",
        })

    total = len(required_documents)
    percentage = round((available_count / total) * 100.0, 2) if total else 0.0
    missing_count = total - available_count

    return {
        "ready": missing_count == 0,
        "total_required": total,
        "available_count": available_count,
        "missing_count": missing_count,
        "readiness_percentage": percentage,
        "items": items,
        "message": (
            "All listed document types are uploaded (official verification still required by the authority)."
            if missing_count == 0
            else f"{missing_count} required document type(s) still missing."
        ),
        "official_verification": False,
    }

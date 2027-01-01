"""
GramSetu AI - Document Readiness Checker

Checks a citizen's uploaded documents against a scheme's required documents
without claiming official government verification.
"""

from typing import Any, Dict, List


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
        str(doc.get("document_type", "")).strip().casefold()
        for doc in (user_documents or [])
        if doc.get("document_type")
    }

    items: List[Dict[str, Any]] = []
    available_count = 0

    for req in required_documents:
        req_type = str(req.get("document_type") or "").strip().casefold()
        req_name = req.get("name") or req.get("document_name") or req_type
        is_present = bool(req_type and req_type in uploaded_types)
        if is_present:
            available_count += 1
        items.append({
            "document_type": req_type,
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

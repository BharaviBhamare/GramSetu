"""
GramSetu AI - Document Comparison

Compares OCR-extracted fields against the user's citizen profile to flag
potential mismatches before submitting an application.
"""

from typing import Any, Dict, List


def compare_with_profile(
    extracted_fields: Dict[str, Any],
    user_profile: Dict[str, Any],
) -> Dict[str, Any]:
    fields = extracted_fields or {}
    profile = user_profile or {}

    matches: List[Dict[str, Any]] = []
    mismatches: List[Dict[str, Any]] = []

    if fields.get("name") and profile.get("full_name"):
        doc_name = str(fields["name"]).strip().casefold()
        prof_name = str(profile["full_name"]).strip().casefold()
        if doc_name == prof_name or doc_name in prof_name or prof_name in doc_name:
            matches.append({"field": "name", "status": "consistent"})
        else:
            mismatches.append({
                "field": "name",
                "document_value": fields["name"],
                "profile_value": profile["full_name"],
                "note": "Extracted name differs from profile name. Please double-check.",
            })

    if fields.get("pincode") and profile.get("pincode"):
        if str(fields["pincode"]).strip() == str(profile["pincode"]).strip():
            matches.append({"field": "pincode", "status": "consistent"})
        else:
            mismatches.append({
                "field": "pincode",
                "document_value": fields["pincode"],
                "profile_value": profile["pincode"],
                "note": "PIN code in document differs from profile PIN code.",
            })

    if fields.get("annual_income") is not None and profile.get("annual_income") is not None:
        try:
            doc_inc = float(fields["annual_income"])
            prof_inc = float(profile["annual_income"])
            if abs(doc_inc - prof_inc) <= 1000:
                matches.append({"field": "annual_income", "status": "consistent"})
            else:
                mismatches.append({
                    "field": "annual_income",
                    "document_value": doc_inc,
                    "profile_value": prof_inc,
                    "note": "Income amount differs from profile value.",
                })
        except (TypeError, ValueError):
            pass

    return {
        "matches": matches,
        "mismatches": mismatches,
        "has_mismatch": bool(mismatches),
        "official_verification": False,
    }

"""
GramSetu AI - Document Quality & Error Detection

Detects basic document issues (empty text, low OCR confidence, low image
resolution, missing expected fields) without claiming official authenticity.
"""

from typing import Any, Dict, List, Optional


EXPECTED_FIELDS_BY_TYPE = {
    "income": ["name", "annual_income", "dates_found"],
    "bank": ["ifsc_code"],
    "residence": ["name", "pincode"],
    "birth": ["dates_found"],
}


def detect_document_errors(
    ocr_result: Dict[str, Any],
    extracted_fields: Dict[str, Any],
    document_type: str = "unknown",
) -> Dict[str, Any]:
    issues: List[Dict[str, str]] = []
    warnings: List[str] = []

    text = str((ocr_result or {}).get("text") or "").strip()
    if not text:
        issues.append({
            "code": "NO_READABLE_TEXT",
            "severity": "error",
            "message": "No readable text could be extracted. Please upload a clearer scan or digital PDF.",
        })
    elif len(text) < 25:
        warnings.append("Very little text was extracted; image clarity may be low.")

    confidence = (ocr_result or {}).get("confidence")
    if confidence is not None:
        try:
            if float(confidence) < 0.55:
                warnings.append(
                    f"Low OCR confidence ({round(float(confidence) * 100)}%). "
                    "Review extracted text carefully."
                )
        except (TypeError, ValueError):
            pass

    image_size = (ocr_result or {}).get("image_size")
    if isinstance(image_size, dict):
        w = image_size.get("width", 0)
        h = image_size.get("height", 0)
        if w and h and (w < 400 or h < 300):
            warnings.append("Low image resolution detected; retake photo in good lighting if unclear.")

    expected = EXPECTED_FIELDS_BY_TYPE.get(document_type, [])
    fields = extracted_fields or {}
    missing_fields = [f for f in expected if f not in fields or fields[f] in (None, "", [])]
    if missing_fields:
        warnings.append(
            f"Some expected fields were not detected: {', '.join(missing_fields)}."
        )

    return {
        "has_errors": bool(issues),
        "issues": issues,
        "warnings": warnings,
        "missing_fields": missing_fields,
        "quality_status": "needs_reupload" if issues else ("review_recommended" if warnings else "readable"),
    }

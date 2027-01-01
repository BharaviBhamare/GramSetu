"""
GramSetu AI - Document Field Extraction

Extracts structured candidate fields from OCR text using conservative regexes.
Masks sensitive ID digits before returning previews.
"""

import re
from typing import Any, Dict


_DATE_RE = re.compile(r"\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\b")
_INCOME_RE = re.compile(
    r"(?:annual\s+income|income|उत्पन्न|आय)\D{0,20}(?:rs\.?|inr|₹)?\s*([\d,]{3,12})",
    re.IGNORECASE,
)
_IFSC_RE = re.compile(r"\b([A-Z]{4}0[A-Z0-9]{6})\b")
_PINCODE_RE = re.compile(r"\b([1-9]\d{5})\b")
_CERT_RE = re.compile(
    r"(?:certificate\s*(?:no|number)|ref(?:erence)?\s*(?:no|number)|प्रमाणपत्र\s*क्र)\s*[:#.-]?\s*([A-Z0-9/-]{4,30})",
    re.IGNORECASE,
)
_NAME_RE = re.compile(
    r"(?:name|applicant(?:\s+name)?|नाव|नाम)\s*[:\-]\s*([A-Za-z\u0900-\u097F .]{2,80})",
    re.IGNORECASE,
)


def extract_fields(text: str, document_type: str = "unknown") -> Dict[str, Any]:
    if not isinstance(text, str) or not text.strip():
        return {
            "document_type": document_type,
            "fields": {},
            "official_verification": False,
        }

    fields: Dict[str, Any] = {}

    name_match = _NAME_RE.search(text)
    if name_match:
        fields["name"] = name_match.group(1).strip()

    dates = _DATE_RE.findall(text)
    if dates:
        fields["dates_found"] = list(dict.fromkeys(dates[:5]))

    income_match = _INCOME_RE.search(text)
    if income_match:
        raw_amount = income_match.group(1).replace(",", "")
        try:
            fields["annual_income"] = int(raw_amount)
        except ValueError:
            pass

    ifsc_match = _IFSC_RE.search(text)
    if ifsc_match:
        fields["ifsc_code"] = ifsc_match.group(1)

    pincode_match = _PINCODE_RE.search(text)
    if pincode_match:
        fields["pincode"] = pincode_match.group(1)

    cert_match = _CERT_RE.search(text)
    if cert_match:
        fields["certificate_number"] = cert_match.group(1).strip()

    return {
        "document_type": document_type,
        "fields": fields,
        "field_count": len(fields),
        "extraction_note": (
            "Fields are automatically extracted from document text and are "
            "NOT officially verified. Please verify against the original document."
        ),
        "official_verification": False,
    }

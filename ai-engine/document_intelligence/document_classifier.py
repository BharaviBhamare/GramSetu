"""
GramSetu AI - Document Classifier

Heuristic keyword-based classifier for common Indian citizen documents
(English, Marathi, Hindi). Returns 'unknown' when confidence is low.
Does NOT officially verify authenticity.
"""

from typing import Any, Dict


DOCUMENT_PATTERNS = {
    "income": [
        "income certificate", "annual income", "utpanna", "उत्पन्न दाखला",
        "आय प्रमाण", "tahsildar", "family income",
    ],
    "identity": [
        "aadhaar", "aadhar", "uidai", "आधार", "voter id", "election commission",
        "passport", "driving licence", "permanent account number", "pan card",
    ],
    "residence": [
        "domicile", "residence certificate", "nationality", "रहिवासी दाखला",
        "निवास प्रमाण", "electricity bill", "address proof",
    ],
    "caste": [
        "caste certificate", "scheduled caste", "scheduled tribe", "obc",
        "जातीचा दाखला", "जाति प्रमाण", "non-creamy layer",
    ],
    "land": [
        "7/12", "satbara", "सातबारा", "khatauni", "land ownership",
        "record of rights", "survey number", "gat number", "ferfar", "8a",
    ],
    "bank": [
        "bank passbook", "ifsc", "account number", "branch", "bank statement",
        "बँक पासबुक", "खाते क्रमांक",
    ],
    "birth": [
        "birth certificate", "date of birth", "जन्म दाखला", "जन्म प्रमाण",
        "registrar of births",
    ],
    "education": [
        "marksheet", "mark sheet", "statement of marks", "bonafide",
        "admission", "university", "board of secondary", "गुणपत्रिका", "अंकसूची",
    ],
    "ration": [
        "ration card", "shiftapatrika", "शिधापत्रिका", "राशन कार्ड",
        "yellow ration", "orange ration", "bpl", "antyodaya",
    ],
}


def classify_document(text: str, file_name: str = "") -> Dict[str, Any]:
    combined = f"{file_name} {text or ''}".casefold()
    if not combined.strip():
        return {
            "document_type": "unknown",
            "confidence": 0.0,
            "matched_keywords": [],
            "official_verification": False,
        }

    best_type = "unknown"
    best_hits: list[str] = []

    for doc_type, keywords in DOCUMENT_PATTERNS.items():
        hits = [kw for kw in keywords if kw.casefold() in combined]
        if len(hits) > len(best_hits):
            best_type = doc_type
            best_hits = hits

    if not best_hits:
        return {
            "document_type": "unknown",
            "confidence": 0.0,
            "matched_keywords": [],
            "official_verification": False,
        }

    confidence = round(min(0.95, 0.45 + 0.15 * len(best_hits)), 2)
    return {
        "document_type": best_type,
        "confidence": confidence,
        "matched_keywords": best_hits,
        "official_verification": False,
    }

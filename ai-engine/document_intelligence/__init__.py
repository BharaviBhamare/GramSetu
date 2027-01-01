"""GramSetu AI - Document Intelligence Pipeline Public Interface."""

from pathlib import Path
from typing import Any, Dict, Optional

from .document_classifier import classify_document
from .document_comparison import compare_with_profile
from .error_detection import detect_document_errors
from .field_extraction import extract_fields
from .ocr import (
    IMAGE_EXTENSIONS,
    SUPPORTED_DOCUMENT_EXTENSIONS,
    extract_document_text,
)
from .readiness_checker import check_document_readiness


def process_document(
    file_path: str | Path,
    file_name: Optional[str] = None,
    declared_type: Optional[str] = None,
    user_profile: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Run full Document Intelligence pipeline on a file."""
    path = Path(file_path)
    display_name = file_name or path.name

    ocr_result = extract_document_text(path)
    text = ocr_result.get("text", "")

    classification = classify_document(text=text, file_name=display_name)
    doc_type = (
        declared_type.strip().casefold()
        if declared_type and declared_type.strip() and declared_type.strip().casefold() != "auto"
        else classification["document_type"]
    )

    extraction = extract_fields(text=text, document_type=doc_type)
    errors = detect_document_errors(
        ocr_result=ocr_result,
        extracted_fields=extraction["fields"],
        document_type=doc_type,
    )
    comparison = (
        compare_with_profile(extraction["fields"], user_profile)
        if user_profile
        else None
    )

    return {
        "success": bool(ocr_result.get("success")),
        "file_name": display_name,
        "ocr": {
            "engine": ocr_result.get("engine"),
            "confidence": ocr_result.get("confidence"),
            "page_count": ocr_result.get("page_count"),
            "character_count": len(text),
            "error": ocr_result.get("error"),
        },
        "text": text,
        "classification": classification,
        "document_type": doc_type,
        "extracted_fields": extraction["fields"],
        "quality": errors,
        "profile_comparison": comparison,
        "official_verification": False,
    }


__all__ = [
    "IMAGE_EXTENSIONS",
    "SUPPORTED_DOCUMENT_EXTENSIONS",
    "extract_document_text",
    "classify_document",
    "extract_fields",
    "compare_with_profile",
    "detect_document_errors",
    "check_document_readiness",
    "process_document",
]

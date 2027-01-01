"""
GramSetu AI - RAG Text Extractor & Cleaner

Extracts readable text from PDF, DOCX, TXT, or raw text/image inputs
while preserving source metadata and handling corrupted/empty files gracefully.
"""

from pathlib import Path
import re
from typing import Any, Dict

from .document_loader import SUPPORTED_FORMATS, load_document


def clean_text(text: str) -> str:
    """Normalize whitespace and strip null bytes without damaging Devanagari scripts."""
    if not isinstance(text, str):
        return ""
    text = text.replace("\x00", " ").replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def extract_text_from_file(file_path: str | Path) -> Dict[str, Any]:
    """Extract and clean text from a supported document file."""
    path = Path(file_path)
    extension = path.suffix.lower()

    if extension not in SUPPORTED_FORMATS:
        return {
            "success": False,
            "file_name": path.name,
            "file_type": extension.lstrip("."),
            "text": "",
            "error": (
                f"Unsupported format: {extension}. "
                f"Supported formats: {', '.join(sorted(SUPPORTED_FORMATS))}."
            ),
        }

    try:
        loaded = load_document(path)
        cleaned = clean_text(loaded.get("text", ""))
        if not cleaned:
            return {
                "success": False,
                "file_name": path.name,
                "file_type": loaded.get("file_type"),
                "text": "",
                "error": "Document contains no readable text after cleaning.",
            }
        return {
            "success": True,
            "file_name": loaded["file_name"],
            "file_type": loaded["file_type"],
            "text": cleaned,
            "page_count": loaded.get("page_count"),
            "character_count": len(cleaned),
            "source_path": str(path),
        }
    except ImportError as exc:
        return {
            "success": False,
            "file_name": path.name,
            "file_type": extension.lstrip("."),
            "text": "",
            "error": f"Required document parser library is missing: {exc}",
        }
    except Exception as exc:
        return {
            "success": False,
            "file_name": path.name,
            "file_type": extension.lstrip("."),
            "text": "",
            "error": f"Failed to extract text: {exc}",
        }

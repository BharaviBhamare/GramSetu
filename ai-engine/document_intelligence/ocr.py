"""
GramSetu AI - Document Intelligence OCR Module

Extracts text from PDF, DOCX, TXT, and image files (PNG/JPG/JPEG/TIFF/BMP).
Uses PyMuPDF/python-docx for digital documents and pytesseract (Tesseract OCR)
for images and scanned PDF pages when available.
"""

import os
from pathlib import Path
import shutil
from typing import Any, Dict


IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".tiff", ".bmp", ".webp"}
SUPPORTED_DOCUMENT_EXTENSIONS = {".pdf", ".docx", ".txt"} | IMAGE_EXTENSIONS


def _configure_tesseract() -> str | None:
    """Locate tesseract binary cleanly on Windows and Linux."""
    env_cmd = os.getenv("TESSERACT_CMD")
    if env_cmd and Path(env_cmd).exists():
        return env_cmd
    found = shutil.which("tesseract")
    if found:
        return found
    for candidate in (
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
    ):
        if Path(candidate).exists():
            return candidate
    return None


def _run_tesseract_on_image(image_obj, lang: str = "eng+hin+mar") -> Dict[str, Any]:
    import pytesseract  # type: ignore

    binary = _configure_tesseract()
    if binary:
        pytesseract.pytesseract.tesseract_cmd = binary

    available_langs: set[str] = set()
    try:
        available_langs = set(pytesseract.get_languages(config=""))
    except Exception:
        pass

    requested = [code for code in lang.split("+") if code]
    selected = [code for code in requested if code in available_langs] if available_langs else ["eng"]
    ocr_lang = "+".join(selected) if selected else "eng"

    text = pytesseract.image_to_string(image_obj, lang=ocr_lang)

    confidence = None
    try:
        data = pytesseract.image_to_data(
            image_obj, lang=ocr_lang, output_type=pytesseract.Output.DICT
        )
        scores = [
            float(conf) for conf in data.get("conf", [])
            if str(conf).strip() not in ("", "-1") and float(conf) >= 0
        ]
        if scores:
            confidence = round(sum(scores) / len(scores) / 100.0, 4)
    except Exception:
        confidence = None

    return {
        "text": (text or "").strip(),
        "ocr_lang": ocr_lang,
        "confidence": confidence,
    }


def extract_document_text(file_path: str | Path, ocr_lang: str = "eng+hin+mar") -> Dict[str, Any]:
    """Extract text from supported document or image files without crashing on errors."""
    path = Path(file_path)
    if not path.exists() or not path.is_file():
        return {
            "success": False,
            "file_name": path.name,
            "text": "",
            "engine": "none",
            "error": "Document file not found.",
        }

    ext = path.suffix.lower()
    if ext not in SUPPORTED_DOCUMENT_EXTENSIONS:
        return {
            "success": False,
            "file_name": path.name,
            "text": "",
            "engine": "none",
            "error": f"Unsupported file format: {ext}",
        }

    # Plain text files
    if ext == ".txt":
        try:
            text = path.read_text(encoding="utf-8-sig").strip()
            return {
                "success": bool(text),
                "file_name": path.name,
                "file_type": "txt",
                "text": text,
                "engine": "direct_text",
                "confidence": 1.0 if text else 0.0,
                "error": None if text else "The text document is empty.",
            }
        except Exception as exc:
            return {
                "success": False,
                "file_name": path.name,
                "file_type": "txt",
                "text": "",
                "engine": "direct_text",
                "error": f"Could not read text file: {exc}",
            }

    # DOCX files
    if ext == ".docx":
        try:
            from docx import Document  # type: ignore

            doc = Document(path)
            parts = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
            for table in doc.tables:
                for row in table.rows:
                    row_text = " | ".join(cell.text.strip() for cell in row.cells).strip()
                    if row_text:
                        parts.append(row_text)
            text = "\n".join(parts).strip()
            return {
                "success": bool(text),
                "file_name": path.name,
                "file_type": "docx",
                "text": text,
                "engine": "python-docx",
                "confidence": 1.0 if text else 0.0,
                "error": None if text else "No readable text found in DOCX document.",
            }
        except ImportError as exc:
            return {
                "success": False,
                "file_name": path.name,
                "file_type": "docx",
                "text": "",
                "engine": "python-docx",
                "error": f"python-docx is not installed: {exc}",
            }
        except Exception as exc:
            return {
                "success": False,
                "file_name": path.name,
                "file_type": "docx",
                "text": "",
                "engine": "python-docx",
                "error": f"Failed to read DOCX document: {exc}",
            }

    # PDF files (digital text layer first, OCR fallback for scanned pages)
    if ext == ".pdf":
        try:
            import pymupdf  # type: ignore

            text_parts = []
            ocr_confidences = []
            used_ocr = False
            with pymupdf.open(path) as pdf:
                page_count = len(pdf)
                for idx, page in enumerate(pdf, start=1):
                    page_text = (page.get_text() or "").strip()
                    if page_text:
                        text_parts.append(f"Page {idx}:\n{page_text}")
                    else:
                        # Attempt OCR fallback for scanned PDF page
                        try:
                            from PIL import Image  # type: ignore
                            import io

                            pix = page.get_pixmap(dpi=200)
                            img = Image.open(io.BytesIO(pix.tobytes("png")))
                            ocr_res = _run_tesseract_on_image(img, lang=ocr_lang)
                            if ocr_res["text"]:
                                used_ocr = True
                                text_parts.append(f"Page {idx}:\n{ocr_res['text']}")
                                if ocr_res["confidence"] is not None:
                                    ocr_confidences.append(ocr_res["confidence"])
                        except Exception:
                            continue

            combined = "\n\n".join(text_parts).strip()
            confidence = (
                round(sum(ocr_confidences) / len(ocr_confidences), 4)
                if ocr_confidences
                else (0.98 if combined else 0.0)
            )
            return {
                "success": bool(combined),
                "file_name": path.name,
                "file_type": "pdf",
                "page_count": page_count,
                "text": combined,
                "engine": "pymupdf+tesseract" if used_ocr else "pymupdf",
                "confidence": confidence,
                "error": None if combined else "No readable text found in PDF (may be empty or unreadable scan).",
            }
        except ImportError as exc:
            return {
                "success": False,
                "file_name": path.name,
                "file_type": "pdf",
                "text": "",
                "engine": "pymupdf",
                "error": f"PyMuPDF is not installed: {exc}",
            }
        except Exception as exc:
            return {
                "success": False,
                "file_name": path.name,
                "file_type": "pdf",
                "text": "",
                "engine": "pymupdf",
                "error": f"Failed to read PDF document: {exc}",
            }

    # Image files via Tesseract OCR
    try:
        from PIL import Image  # type: ignore

        with Image.open(path) as img:
            width, height = img.size
            ocr_res = _run_tesseract_on_image(img, lang=ocr_lang)
        return {
            "success": bool(ocr_res["text"]),
            "file_name": path.name,
            "file_type": ext.lstrip("."),
            "image_size": {"width": width, "height": height},
            "text": ocr_res["text"],
            "engine": "tesseract",
            "ocr_language": ocr_res["ocr_lang"],
            "confidence": ocr_res["confidence"],
            "error": None if ocr_res["text"] else "No readable text detected in the image.",
        }
    except ImportError as exc:
        return {
            "success": False,
            "file_name": path.name,
            "file_type": ext.lstrip("."),
            "text": "",
            "engine": "tesseract",
            "error": f"OCR dependency missing: {exc}",
        }
    except Exception as exc:
        return {
            "success": False,
            "file_name": path.name,
            "file_type": ext.lstrip("."),
            "text": "",
            "engine": "tesseract",
            "error": f"OCR failed: {exc}",
        }

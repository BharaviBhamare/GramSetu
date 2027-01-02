"""
GramSetu Backend - Document Intelligence & Private Upload API

Handles authenticated document uploads (PDF, DOCX, TXT, PNG, JPG, JPEG),
SHA-256 deduplication, private storage per user, Document Intelligence
OCR/classification/field extraction/quality checks, optional RAG indexing
inside the user's isolated namespace, and readiness checks.
"""

from datetime import datetime, timezone
import hashlib
import os
from pathlib import Path
import sys
from typing import Optional
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

PROJECT_ROOT = Path(__file__).resolve().parents[3]
AI_ENGINE_ROOT = PROJECT_ROOT / "ai-engine"
if str(AI_ENGINE_ROOT) not in sys.path:
    sys.path.insert(0, str(AI_ENGINE_ROOT))

from app.api.auth import get_current_user
from app.core.database import get_db
from app.services.monitoring import monitor, safe_audit_log
from app.services.scheme_adapter import citizen_profile_to_dict, load_scheme_bundle
from database.models.citizen_profile import CitizenProfile
from database.models.document_ocr_result import DocumentOCRResult
from database.models.user_document import UserDocument
from document_intelligence import (
    SUPPORTED_DOCUMENT_EXTENSIONS,
    check_document_readiness,
    process_document,
)
from rag import index_raw_text, vector_store


router = APIRouter()

UPLOAD_ROOT = Path(
    os.getenv("PRIVATE_UPLOAD_DIR", str(PROJECT_ROOT / "data" / "private_uploads"))
)
MAX_UPLOAD_BYTES = int(os.getenv("MAX_UPLOAD_MB", "10")) * 1024 * 1024


def _safe_filename(name: str) -> str:
    base = Path(name or "document").name
    cleaned = "".join(ch if ch.isalnum() or ch in ("-", "_", ".") else "_" for ch in base)
    return cleaned[:120] or "document"


def _resolve_private_path(storage_key: str) -> Optional[Path]:
    candidate = (UPLOAD_ROOT / storage_key).resolve()
    try:
        candidate.relative_to(UPLOAD_ROOT.resolve())
    except ValueError:
        return None
    return candidate


def _format_document(doc: UserDocument, ocr: Optional[DocumentOCRResult] = None) -> dict:
    return {
        "document_id": str(doc.document_id),
        "document_type": doc.document_type,
        "document_name": doc.document_name,
        "mime_type": doc.mime_type,
        "file_size_bytes": doc.file_size_bytes,
        "document_status": doc.document_status,
        "uploaded_at": doc.uploaded_at.isoformat() if doc.uploaded_at else None,
        "updated_at": doc.updated_at.isoformat() if doc.updated_at else None,
        "official_verification": False,
        "ocr_result": (
            {
                "ocr_result_id": str(ocr.ocr_result_id),
                "ocr_engine": ocr.ocr_engine,
                "confidence_score": float(ocr.confidence_score) if ocr.confidence_score is not None else None,
                "processing_status": ocr.processing_status,
                "extracted_data": ocr.extracted_data,
                "processed_at": ocr.processed_at.isoformat() if ocr.processed_at else None,
            }
            if ocr
            else None
        ),
    }


@router.get("/")
def list_documents(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    uid = UUID(str(current_user.user_id))
    docs = (
        db.query(UserDocument)
        .filter(UserDocument.user_id == uid)
        .order_by(UserDocument.uploaded_at.desc())
        .all()
    )
    doc_ids = [d.document_id for d in docs]
    ocr_map = {}
    if doc_ids:
        for ocr in (
            db.query(DocumentOCRResult)
            .filter(DocumentOCRResult.document_id.in_(doc_ids))
            .order_by(DocumentOCRResult.created_at.desc())
            .all()
        ):
            ocr_map.setdefault(ocr.document_id, ocr)

    return {
        "total": len(docs),
        "documents": [_format_document(d, ocr_map.get(d.document_id)) for d in docs],
    }


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    document_type: str = Form(default="auto"),
    index_for_assistant: bool = Form(default=True),
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    uid = UUID(str(current_user.user_id))
    safe_name = _safe_filename(file.filename or "document")
    ext = Path(safe_name).suffix.lower()

    if ext not in SUPPORTED_DOCUMENT_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Unsupported file type '{ext}'. "
                f"Allowed: {', '.join(sorted(SUPPORTED_DOCUMENT_EXTENSIONS))}."
            ),
        )

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"File exceeds maximum allowed size of {MAX_UPLOAD_BYTES // (1024 * 1024)} MB.",
        )

    checksum = hashlib.sha256(content).hexdigest()

    # Prevent duplicate uploads of the exact same file for the same user
    duplicate = (
        db.query(UserDocument)
        .filter(
            UserDocument.user_id == uid,
            UserDocument.file_checksum == checksum,
        )
        .first()
    )
    if duplicate:
        latest_ocr = (
            db.query(DocumentOCRResult)
            .filter(DocumentOCRResult.document_id == duplicate.document_id)
            .order_by(DocumentOCRResult.created_at.desc())
            .first()
        )
        data = _format_document(duplicate, latest_ocr)
        data["duplicate"] = True
        return data

    # Store privately inside user-scoped directory
    user_dir = UPLOAD_ROOT / str(uid)
    user_dir.mkdir(parents=True, exist_ok=True)
    storage_name = f"{uuid4().hex}{ext}"
    storage_key = f"{uid}/{storage_name}"
    file_path = user_dir / storage_name
    file_path.write_bytes(content)

    # Run Document Intelligence pipeline
    profile_obj = db.query(CitizenProfile).filter(CitizenProfile.user_id == uid).first()
    profile_dict = citizen_profile_to_dict(profile_obj) if profile_obj else None

    try:
        intel = process_document(
            file_path=file_path,
            file_name=safe_name,
            declared_type=document_type,
            user_profile=profile_dict,
        )
    except Exception as exc:
        monitor.record_exception("document_intelligence", exc, {"file_type": ext})
        intel = {
            "success": False,
            "document_type": "unknown",
            "ocr": {"engine": "error", "confidence": None, "error": str(exc)},
            "text": "",
            "extracted_fields": {},
            "quality": {"quality_status": "error", "issues": [{"code": "PROCESSING_FAILED", "message": str(exc)}], "warnings": []},
            "classification": {"document_type": "unknown", "confidence": 0.0},
            "profile_comparison": None,
        }

    final_doc_type = (
        document_type.strip().casefold()
        if document_type and document_type.strip() and document_type.strip().casefold() != "auto"
        else intel.get("document_type", "unknown")
    )

    # Valid CHECK values: uploaded | processing | processed | verified | rejected | expired
    doc_status = "processed" if intel.get("success") else "uploaded"

    doc = UserDocument(
        user_id=uid,
        document_type=final_doc_type,
        document_name=safe_name,
        storage_key=storage_key,
        mime_type=file.content_type or "application/octet-stream",
        file_size_bytes=len(content),
        file_checksum=checksum,
        document_status=doc_status,
    )
    db.add(doc)
    db.flush()

    raw_conf = intel.get("ocr", {}).get("confidence")
    safe_conf = None
    if isinstance(raw_conf, (int, float)):
        safe_conf = max(0.0, min(1.0, float(raw_conf)))

    extracted_payload = {
        "fields": intel.get("extracted_fields", {}),
        "classification": intel.get("classification", {}),
        "quality": intel.get("quality", {}),
        "profile_comparison": intel.get("profile_comparison"),
        "character_count": len(intel.get("text") or ""),
        "official_verification": False,
    }
    if intel.get("ocr", {}).get("error"):
        extracted_payload["ocr_error"] = intel["ocr"]["error"]

    ocr_row = DocumentOCRResult(
        document_id=doc.document_id,
        extracted_data=extracted_payload,
        ocr_engine=intel.get("ocr", {}).get("engine") or "unknown",
        confidence_score=safe_conf,
        processing_status="completed" if intel.get("success") else "requires_review",
        processed_at=datetime.now(timezone.utc),
    )
    db.add(ocr_row)
    db.commit()
    db.refresh(doc)
    db.refresh(ocr_row)

    rag_indexed = False
    if index_for_assistant and intel.get("success") and intel.get("text"):
        try:
            rag_res = index_raw_text(
                doc_id=f"user_doc:{doc.document_id}",
                text=intel["text"],
                source_title=safe_name,
                namespace=f"user:{uid}",
                source_type="user_document",
                extra_metadata={"document_type": final_doc_type},
            )
            rag_indexed = bool(rag_res.get("success"))
        except Exception as exc:
            monitor.record_exception("rag_index_user_doc", exc)

    safe_audit_log(
        db,
        action="document_uploaded",
        entity_type="user_document",
        actor_user_id=uid,
        entity_id=doc.document_id,
        description="User uploaded document for processing",
        metadata={"document_type": final_doc_type, "status": doc_status, "rag_indexed": rag_indexed},
    )

    result = _format_document(doc, ocr_row)
    result["duplicate"] = False
    result["rag_indexed"] = rag_indexed
    return result


@router.get("/readiness/{scheme_id}")
def check_scheme_document_readiness(
    scheme_id: UUID,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    uid = UUID(str(current_user.user_id))
    bundles = load_scheme_bundle(db, scheme_ids=[scheme_id], include_unverified=True)
    if not bundles:
        raise HTTPException(status_code=404, detail="Scheme not found.")

    user_docs = db.query(UserDocument).filter(UserDocument.user_id == uid).all()
    readiness = check_document_readiness(
        user_documents=[{"document_type": d.document_type} for d in user_docs],
        required_documents=bundles[0].get("documents", []),
    )
    readiness["scheme_id"] = str(scheme_id)
    readiness["scheme_name"] = bundles[0]["scheme_name"]
    return readiness


class RejectionAnalysisRequest(BaseModel):
    rejection_text: str = Field(min_length=3, max_length=3000)
    reason_category: Optional[str] = Field(default=None, max_length=60)
    scheme_id: Optional[UUID] = None
    language: str = Field(default="en", pattern="^(en|mr|hi)$")


_REJECTION_PATTERNS = [
    (
        "aadhaar_ekyc",
        ("aadhaar", "aadhar", "ekyc", "e-kyc", "uidai", "otp", "demographic", "आधार", "ई-केवायसी", "केवाईसी"),
        {
            "en": ("Aadhaar / e-KYC mismatch or pending", "Verify name, date of birth, and mobile number linked to Aadhaar, then redo e-KYC on the official portal or CSC."),
            "mr": ("आधार / ई-केवायसी त्रुटी किंवा प्रलंबित", "आधारवरील नाव, जन्मतारीख आणि लिंक मोबाइल क्रमांक तपासा व अधिकृत पोर्टल किंवा CSC वर पुन्हा ई-केवायसी करा."),
            "hi": ("आधार / ई-केवाईसी त्रुटि या लंबित", "आधार में नाम, जन्मतिथि और लिंक मोबाइल नंबर जाँचें तथा आधिकारिक पोर्टल या CSC पर फिर से ई-केवाईसी करें।"),
        },
    ),
    (
        "bank_dbt",
        ("bank", "ifsc", "npci", "dbt", "account", "seeded", "seeding", "passbook", "बँक", "खाते", "बैंक", "खाता", "पासबुक"),
        {
            "en": ("Bank Account / NPCI-DBT seeding issue", "Confirm your account number and IFSC code, ensure Aadhaar-NPCI DBT seeding is active with your bank branch, and keep a fresh passbook copy."),
            "mr": ("बँक खाते / NPCI-DBT लिंक त्रुटी", "खाते क्रमांक व IFSC तपासा, बँकेत जाऊन आधार-NPCI DBT लिंकिंग सक्रिय करा आणि पासबुकची स्पष्ट प्रत जोडा."),
            "hi": ("बैंक खाता / NPCI-DBT सीडिंग समस्या", "खाता संख्या और IFSC जाँचें, बैंक शाखा में आधार-NPCI DBT सीडिंग सक्रिय कराएँ और पासबुक की साफ़ प्रति रखें।"),
        },
    ),
    (
        "income_domicile_caste",
        ("income", "domicile", "residence", "caste", "certificate", "expired", "validity", "उत्पन्न", "रहिवासी", "जात", "मुदत", "आय", "निवास", "जाति", "प्रमाणपत्र", "वैधता"),
        {
            "en": ("Certificate missing, outdated, or invalid", "Check certificate validity dates and issuing authority seal. Obtain an updated certificate via Tehsil / Aaple Sarkar / state portal."),
            "mr": ("प्रमाणपत्र गहाळ, जुने किंवा अवैध", "प्रमाणपत्राची वैधता तारीख व शिक्का तपासा. तहसील / आपले सरकार पोर्टलवरून अद्ययावत प्रमाणपत्र मिळवा."),
            "hi": ("प्रमाणपत्र अनुपलब्ध, पुराना या अमान्य", "प्रमाणपत्र की वैधता तिथि और अधिकारी की मुहर जाँचें। तहसील / राज्य सेवा पोर्टल से नया प्रमाणपत्र बनवाएँ।"),
        },
    ),
    (
        "land_record",
        ("land", "7/12", "satbara", "khasra", "khatauni", "mutation", "ownership", "जमीन", "७/१२", "सातबारा", "भूमि", "खसरा", "खतौनी"),
        {
            "en": ("Land record discrepancy", "Verify that your name and plot area match the latest 7/12 / RoR extract and confirm mutation entries with your Talathi / Patwari."),
            "mr": ("जमीन नोंदीतील तफावत", "अद्ययावत ७/१२ उताऱ्यावरील नाव व क्षेत्रफळ तपासा आणि तलाठी कार्यालयातून फेरफार नोंद निश्चित करा."),
            "hi": ("भूमि रिकॉर्ड में विसंगति", "नवीनतम खसरा / 7/12 में अपना नाम और क्षेत्रफल जाँचें तथा पटवारी / तलाठी कार्यालय से पुष्टि करें।"),
        },
    ),
    (
        "incomplete_quality",
        ("blur", "blurred", "unclear", "illegible", "missing", "incomplete", "upload", "wrong document", "अस्पष्ट", "अपूर्ण", "चुकीचे", "धुंधला", "अधूरा", "गलत"),
        {
            "en": ("Document quality or incomplete upload", "Rescan originals clearly in good light (PDF/JPG within size limit), check all corners are visible, and attach every mandatory document."),
            "mr": ("कागदपत्राची गुणवत्ता किंवा अपूर्ण अपलोड", "मूळ कागदपत्रे स्पष्ट प्रकाशात स्कॅन करा (सर्व कोपरे दिसतील असे) आणि सर्व आवश्यक कागदपत्रे जोडा."),
            "hi": ("दस्तावेज़ की गुणवत्ता या अधूरा अपलोड", "मूल दस्तावेज़ साफ़ रोशनी में स्कैन करें (सभी कोने दिखें) और सभी अनिवार्य दस्तावेज़ अपलोड करें।"),
        },
    ),
    (
        "eligibility_or_duplicate",
        ("ineligible", "not eligible", "duplicate", "already", "limit", "age", "tax", "अपात्र", "दुबार", "आधीच", "वय", "अयोज्य", "पहले से", "आयु"),
        {
            "en": ("Eligibility rule or duplicate-application flag", "Check if an earlier application is already active on the portal. If blocked by an eligibility rule, try 'Why Not Eligible?' in Benefit Network to discover alternatives."),
            "mr": ("पात्रता अट किंवा दुबार अर्ज नोंद", "पोर्टलवर आधीचा अर्ज सुरू आहे का ते तपासा. पात्रता अटीमुळे नाकारल्यास 'योजना संबंध' मधील पर्यायी योजना शोधा."),
            "hi": ("पात्रता नियम या डुप्लिकेट आवेदन", "जाँचें कि पहले से कोई आवेदन सक्रिय तो नहीं है। नियम के कारण अस्वीकृत होने पर 'लाभ नेटवर्क' में वैकल्पिक योजनाएँ खोजें।"),
        },
    ),
]


@router.post("/analyze-rejection")
def analyze_application_rejection(
    payload: RejectionAnalysisRequest,
    db: Session = Depends(get_db),
):
    """Application Rejection Analyzer (works in Guest Mode; never stores sensitive text)."""
    text_low = payload.rejection_text.casefold()
    lang = payload.language

    detected_causes = []
    for code, keywords, labels in _REJECTION_PATTERNS:
        if payload.reason_category == code or any(kw.casefold() in text_low for kw in keywords):
            title, action = labels.get(lang, labels["en"])
            detected_causes.append({
                "code": code,
                "cause": title,
                "fix_step": action,
            })

    fallback_msg = {
        "en": "No single standard keyword was matched. Review the exact remark on the official portal, verify spelling across Aadhaar/bank/certificates, and contact the nearest CSC or issuing office.",
        "mr": "एकच ठराविक कारण ओळखता आले नाही. अधिकृत पोर्टलवरील अचूक शेरा वाचा, आधार/बँक/प्रमाणपत्रांवरील नावांची पडताळणी करा व जवळच्या CSC किंवा कार्यालयाशी संपर्क साधा.",
        "hi": "कोई एक मानक कारण नहीं मिला। आधिकारिक पोर्टल पर दर्ज टिप्पणी ध्यान से पढ़ें, आधार/बैंक/प्रमाणपत्र में नाम मिलान करें और नज़दीकी CSC या कार्यालय से संपर्क करें।",
    }

    scheme_docs = []
    scheme_name = None
    official_portal = None
    if payload.scheme_id:
        bundles = load_scheme_bundle(db, scheme_ids=[payload.scheme_id], include_unverified=True)
        if bundles:
            b = bundles[0]
            scheme_name = b["scheme_name"]
            official_portal = b.get("application_portal_url") or b.get("application_url") or b.get("official_source")
            scheme_docs = [
                {"name": d["name"], "mandatory": d["mandatory"]}
                for d in b.get("documents", [])
                if d.get("name")
            ]

    disclaimer = {
        "en": "Preliminary troubleshooting guidance only — not legal advice or official verification. Confirm exact resubmission or appeal deadlines on the official portal.",
        "mr": "हे फक्त प्राथमिक मार्गदर्शन आहे — कायदेशीर सल्ला किंवा अधिकृत पडताळणी नाही. पुन्हा अर्ज किंवा अपिलाची अंतिम मुदत अधिकृत पोर्टलवर तपासा.",
        "hi": "यह केवल प्रारंभिक मार्गदर्शन है — कानूनी सलाह या आधिकारिक सत्यापन नहीं। पुनः आवेदन या अपील की समय-सीमा आधिकारिक पोर्टल पर जाँचें।",
    }

    return {
        "scheme_name": scheme_name,
        "official_portal_url": official_portal,
        "detected_count": len(detected_causes),
        "detected_causes": detected_causes,
        "general_guidance": fallback_msg.get(lang, fallback_msg["en"]) if not detected_causes else None,
        "scheme_document_checklist": scheme_docs,
        "disclaimer": disclaimer.get(lang, disclaimer["en"]),
    }


@router.get("/{document_id}")
def get_document(
    document_id: UUID,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    uid = UUID(str(current_user.user_id))
    doc = (
        db.query(UserDocument)
        .filter(UserDocument.document_id == document_id, UserDocument.user_id == uid)
        .first()
    )
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")

    latest_ocr = (
        db.query(DocumentOCRResult)
        .filter(DocumentOCRResult.document_id == doc.document_id)
        .order_by(DocumentOCRResult.created_at.desc())
        .first()
    )
    return _format_document(doc, latest_ocr)


@router.delete("/{document_id}")
def delete_document(
    document_id: UUID,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    uid = UUID(str(current_user.user_id))
    doc = (
        db.query(UserDocument)
        .filter(UserDocument.document_id == document_id, UserDocument.user_id == uid)
        .first()
    )
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")

    private_path = _resolve_private_path(doc.storage_key)
    if private_path and private_path.exists():
        try:
            private_path.unlink()
        except OSError:
            pass

    try:
        vector_store.delete_document(doc_id=f"user_doc:{doc.document_id}", namespace=f"user:{uid}")
    except Exception:
        pass

    db.query(DocumentOCRResult).filter(
        DocumentOCRResult.document_id == doc.document_id
    ).delete()
    db.delete(doc)
    db.commit()

    return {"deleted": True, "document_id": str(document_id)}

from sqlalchemy import (
    Column, String, DateTime, ForeignKey, Numeric, text
)
from sqlalchemy.dialects.postgresql import UUID, JSONB

from .base import Base


class DocumentOCRResult(Base):
    __tablename__ = "document_ocr_results"

    ocr_result_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    document_id = Column(
        UUID(as_uuid=True),
        ForeignKey("user_documents.document_id"),
        nullable=False
    )

    extracted_data = Column(
        JSONB,
        nullable=False,
        server_default=text("'{}'::jsonb")
    )

    detected_language = Column(String, nullable=True)

    ocr_engine = Column(String, nullable=False)

    ocr_engine_version = Column(String, nullable=True)

    confidence_score = Column(Numeric, nullable=True)

    processing_status = Column(
        String,
        nullable=False,
        server_default=text("'pending'")
    )

    processed_at = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP")
    )
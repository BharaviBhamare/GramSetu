from sqlalchemy import (
    Column, String, Text, DateTime, ForeignKey, text
)
from sqlalchemy.dialects.postgresql import UUID

from .base import Base


class UserDocumentSubmission(Base):
    __tablename__ = "user_document_submissions"

    submission_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.user_id"),
        nullable=False
    )

    requirement_id = Column(
        UUID(as_uuid=True),
        ForeignKey("scheme_document_requirements.requirement_id"),
        nullable=False
    )

    document_id = Column(
        UUID(as_uuid=True),
        ForeignKey("user_documents.document_id"),
        nullable=False
    )

    submission_status = Column(
        String,
        nullable=False,
        server_default=text("'submitted'")
    )

    submitted_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP")
    )

    reviewed_by = Column(
        UUID(as_uuid=True),
        ForeignKey("users.user_id"),
        nullable=True
    )

    reviewed_at = Column(DateTime(timezone=True), nullable=True)
    rejection_reason = Column(Text, nullable=True)
    review_notes = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP")
    )

    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP")
    )
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, text
from sqlalchemy.dialects.postgresql import UUID

from .base import Base


class DocumentVerificationHistory(Base):
    __tablename__ = "document_verification_history"

    verification_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    document_id = Column(
        UUID(as_uuid=True),
        ForeignKey("user_documents.document_id"),
        nullable=False
    )

    reviewed_by = Column(
        UUID(as_uuid=True),
        ForeignKey("users.user_id"),
        nullable=True
    )

    verification_status = Column(String, nullable=False)

    verification_notes = Column(Text, nullable=True)

    reviewed_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP")
    )
from sqlalchemy import (
    Column, String, Text, BigInteger, Date,
    DateTime, ForeignKey, text
)
from sqlalchemy.dialects.postgresql import UUID

from .base import Base


class UserDocument(Base):
    __tablename__ = "user_documents"

    document_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.user_id"),
        nullable=False
    )

    document_type = Column(String, nullable=False)
    document_name = Column(String, nullable=False)
    storage_key = Column(Text, nullable=False)
    mime_type = Column(String, nullable=False)
    file_size_bytes = Column(BigInteger, nullable=False)
    file_checksum = Column(String, nullable=True)

    document_status = Column(
        String,
        nullable=False,
        server_default=text("'uploaded'")
    )

    issued_date = Column(Date, nullable=True)
    expiry_date = Column(Date, nullable=True)

    uploaded_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP")
    )

    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP")
    )
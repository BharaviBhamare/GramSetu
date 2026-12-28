
from sqlalchemy import (
    Column,
    String,
    Text,
    Boolean,
    Integer,
    Date,
    DateTime,
    ForeignKey,
    text
)
from sqlalchemy.dialects.postgresql import UUID, JSONB

from .base import Base


class SchemeDocumentRequirement(Base):
    __tablename__ = "scheme_document_requirements"

    requirement_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    scheme_id = Column(
        UUID(as_uuid=True),
        ForeignKey("schemes.scheme_id"),
        nullable=False
    )

    document_type = Column(String, nullable=False)
    document_name = Column(String, nullable=False)
    description = Column(Text, nullable=True)

    is_mandatory = Column(
        Boolean,
        nullable=False,
        server_default=text("true")
    )

    accepted_formats = Column(
        JSONB,
        nullable=False,
        server_default=text(
            """'["pdf", "jpg", "jpeg", "png"]'::jsonb"""
        )
    )

    max_file_size_mb = Column(
        Integer,
        nullable=False,
        server_default=text("10")
    )

    verification_required = Column(
        Boolean,
        nullable=False,
        server_default=text("true")
    )

    requirement_status = Column(
        String,
        nullable=False,
        server_default=text("'active'")
    )

    effective_from = Column(Date, nullable=True)
    effective_until = Column(Date, nullable=True)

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

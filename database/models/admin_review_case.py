from sqlalchemy import (
    Column, String, Text, DateTime,
    ForeignKey, text
)
from sqlalchemy.dialects.postgresql import UUID, JSONB

from .base import Base


class AdminReviewCase(Base):
    __tablename__ = "admin_review_cases"

    review_case_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    entity_type = Column(String, nullable=False)
    entity_id = Column(UUID(as_uuid=True), nullable=False)

    review_category = Column(String, nullable=False)
    case_title = Column(String, nullable=False)
    case_description = Column(Text, nullable=True)

    priority = Column(
        String,
        nullable=False,
        server_default=text("'normal'")
    )

    review_status = Column(
        String,
        nullable=False,
        server_default=text("'pending'")
    )

    assigned_to = Column(
        UUID(as_uuid=True),
        ForeignKey("users.user_id"),
        nullable=True
    )

    submitted_by = Column(
        UUID(as_uuid=True),
        ForeignKey("users.user_id"),
        nullable=True
    )

    assigned_at = Column(DateTime(timezone=True), nullable=True)
    due_at = Column(DateTime(timezone=True), nullable=True)
    resolved_at = Column(DateTime(timezone=True), nullable=True)

    resolution_notes = Column(Text, nullable=True)

    metadata_ = Column(
        "metadata",
        JSONB,
        nullable=False,
        server_default=text("'{}'::jsonb")
    )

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
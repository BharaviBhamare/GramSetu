from sqlalchemy import Column, String, Text, DateTime, ForeignKey, text
from sqlalchemy.dialects.postgresql import UUID

from .base import Base


class ApplicationChecklistProgress(Base):
    __tablename__ = "application_checklist_progress"

    progress_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    application_id = Column(
        UUID(as_uuid=True),
        ForeignKey("application_records.id"),
        nullable=False
    )

    checklist_item_id = Column(
        UUID(as_uuid=True),
        ForeignKey("scheme_application_checklist_items.checklist_item_id"),
        nullable=False
    )

    item_status = Column(
        String,
        nullable=False,
        server_default=text("'pending'")
    )

    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    completed_by = Column(
        UUID(as_uuid=True),
        ForeignKey("users.user_id"),
        nullable=True
    )

    completion_notes = Column(Text, nullable=True)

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
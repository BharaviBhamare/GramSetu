from sqlalchemy import (
    Column, String, Text, Date, DateTime, Integer,
    Boolean, ForeignKey, text
)
from sqlalchemy.dialects.postgresql import UUID, JSONB

from .base import Base


class JourneyTask(Base):
    __tablename__ = "journey_tasks"

    task_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    journey_id = Column(
        UUID(as_uuid=True),
        ForeignKey("benefit_journeys.journey_id"),
        nullable=False
    )

    task_title = Column(String, nullable=False)
    task_description = Column(Text, nullable=True)

    task_type = Column(
        String, nullable=False,
        server_default=text("'other'")
    )

    task_status = Column(
        String, nullable=False,
        server_default=text("'pending'")
    )

    priority = Column(
        String, nullable=False,
        server_default=text("'medium'")
    )

    assigned_to = Column(
        UUID(as_uuid=True),
        ForeignKey("users.user_id"),
        nullable=True
    )

    due_date = Column(Date, nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    sort_order = Column(
        Integer, nullable=False,
        server_default=text("1")
    )

    created_at = Column(
        DateTime(timezone=True), nullable=False,
        server_default=text("CURRENT_TIMESTAMP")
    )

    updated_at = Column(
        DateTime(timezone=True), nullable=False,
        server_default=text("CURRENT_TIMESTAMP")
    )

    task_source = Column(
        String, nullable=False,
        server_default=text("'manual'")
    )

    is_mandatory = Column(
        Boolean, nullable=False,
        server_default=text("true")
    )

    task_instructions = Column(Text, nullable=True)
    required_document_type = Column(String, nullable=True)
    completion_notes = Column(Text, nullable=True)

    completed_by = Column(
        UUID(as_uuid=True),
        ForeignKey("users.user_id"),
        nullable=True
    )

    task_metadata = Column(
        JSONB, nullable=False,
        server_default=text("'{}'::jsonb")
    )
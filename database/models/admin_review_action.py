from sqlalchemy import (
    Column, String, Text, DateTime,
    ForeignKey, text
)
from sqlalchemy.dialects.postgresql import UUID, JSONB

from .base import Base


class AdminReviewAction(Base):
    __tablename__ = "admin_review_actions"

    review_action_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    review_case_id = Column(
        UUID(as_uuid=True),
        ForeignKey("admin_review_cases.review_case_id"),
        nullable=False
    )

    performed_by = Column(
        UUID(as_uuid=True),
        ForeignKey("users.user_id"),
        nullable=True
    )

    action_type = Column(String, nullable=False)
    previous_status = Column(String, nullable=True)
    new_status = Column(String, nullable=True)
    action_notes = Column(Text, nullable=True)

    action_metadata = Column(
        JSONB,
        nullable=False,
        server_default=text("'{}'::jsonb")
    )

    performed_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP")
    )
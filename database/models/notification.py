from sqlalchemy import (
    Column, String, Text, Boolean, DateTime,
    ForeignKey, text
)
from sqlalchemy.dialects.postgresql import UUID, JSONB

from .base import Base


class Notification(Base):
    __tablename__ = "notifications"

    notification_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.user_id"),
        nullable=False
    )

    notification_type = Column(String, nullable=False)
    title = Column(String, nullable=False)
    message = Column(Text, nullable=False)

    language_code = Column(
        String,
        nullable=False,
        server_default=text("'mr'")
    )

    related_entity_type = Column(String, nullable=True)
    related_entity_id = Column(UUID(as_uuid=True), nullable=True)

    priority = Column(
        String,
        nullable=False,
        server_default=text("'normal'")
    )

    is_read = Column(
        Boolean,
        nullable=False,
        server_default=text("false")
    )

    read_at = Column(DateTime(timezone=True), nullable=True)

    delivery_status = Column(
        String,
        nullable=False,
        server_default=text("'pending'")
    )

    delivery_channel = Column(
        String,
        nullable=False,
        server_default=text("'in_app'")
    )

    delivered_at = Column(DateTime(timezone=True), nullable=True)
    scheduled_at = Column(DateTime(timezone=True), nullable=True)
    expires_at = Column(DateTime(timezone=True), nullable=True)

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
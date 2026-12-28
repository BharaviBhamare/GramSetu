from sqlalchemy import (
    Column, String, Text, Integer, DateTime,
    ForeignKey, text
)
from sqlalchemy.dialects.postgresql import UUID, JSONB

from .base import Base


class OfflineSyncQueue(Base):
    __tablename__ = "offline_sync_queue"

    sync_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.user_id"),
        nullable=False
    )

    device_id = Column(
        UUID(as_uuid=True),
        ForeignKey("user_devices.device_id"),
        nullable=False
    )

    client_action_id = Column(UUID(as_uuid=True), nullable=False)

    entity_type = Column(String, nullable=False)
    entity_id = Column(UUID(as_uuid=True), nullable=True)
    operation_type = Column(String, nullable=False)

    payload = Column(JSONB, nullable=False)

    sync_status = Column(
        String,
        nullable=False,
        server_default=text("'pending'")
    )

    retry_count = Column(
        Integer,
        nullable=False,
        server_default=text("0")
    )

    max_retries = Column(
        Integer,
        nullable=False,
        server_default=text("5")
    )

    priority = Column(
        String,
        nullable=False,
        server_default=text("'normal'")
    )

    queued_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()")
    )

    last_attempt_at = Column(DateTime(timezone=True), nullable=True)
    next_retry_at = Column(DateTime(timezone=True), nullable=True)
    synced_at = Column(DateTime(timezone=True), nullable=True)

    error_message = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()")
    )

    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()")
    )
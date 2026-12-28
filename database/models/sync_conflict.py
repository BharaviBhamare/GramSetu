from sqlalchemy import (
    Column, String, Text, DateTime,
    ForeignKey, text
)
from sqlalchemy.dialects.postgresql import UUID, JSONB

from .base import Base


class SyncConflict(Base):
    __tablename__ = "sync_conflicts"

    conflict_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    sync_id = Column(
        UUID(as_uuid=True),
        ForeignKey("offline_sync_queue.sync_id"),
        nullable=False
    )

    conflict_type = Column(String, nullable=False)

    local_data = Column(JSONB, nullable=False)
    server_data = Column(JSONB, nullable=False)

    resolution_status = Column(
        String,
        nullable=False,
        server_default=text("'pending'")
    )

    resolution_strategy = Column(String, nullable=True)

    resolved_by = Column(
        UUID(as_uuid=True),
        ForeignKey("users.user_id"),
        nullable=True
    )

    resolved_at = Column(DateTime(timezone=True), nullable=True)
    resolution_notes = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()")
    )
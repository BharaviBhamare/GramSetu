from sqlalchemy import (
    Column, String, Text, Boolean, DateTime,
    ForeignKey, text
)
from sqlalchemy.dialects.postgresql import UUID

from .base import Base


class UserDevice(Base):
    __tablename__ = "user_devices"

    device_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.user_id"),
        nullable=False
    )

    device_identifier = Column(String, nullable=False)
    device_name = Column(String, nullable=True)

    device_type = Column(
        String,
        nullable=False,
        server_default=text("'mobile'")
    )

    operating_system = Column(String, nullable=True)
    app_version = Column(String, nullable=True)
    push_token = Column(Text, nullable=True)

    is_active = Column(
        Boolean,
        nullable=False,
        server_default=text("true")
    )

    last_seen_at = Column(DateTime(timezone=True), nullable=True)
    last_sync_at = Column(DateTime(timezone=True), nullable=True)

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
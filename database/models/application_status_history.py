from sqlalchemy import Column, String, Text, DateTime, ForeignKey, text
from sqlalchemy.dialects.postgresql import UUID

from .base import Base


class ApplicationStatusHistory(Base):
    __tablename__ = "application_status_history"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    application_id = Column(
        UUID(as_uuid=True),
        ForeignKey("application_records.id"),
        nullable=False
    )

    previous_status = Column(String, nullable=True)

    new_status = Column(String, nullable=False)

    change_reason = Column(Text, nullable=True)

    changed_by = Column(
        UUID(as_uuid=True),
        ForeignKey("users.user_id"),
        nullable=True
    )

    changed_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP")
    )
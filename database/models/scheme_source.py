
from sqlalchemy import (
    Column,
    String,
    Text,
    DateTime,
    ForeignKey,
    text
)
from sqlalchemy.dialects.postgresql import UUID

from .base import Base


class SchemeSource(Base):
    __tablename__ = "scheme_sources"

    source_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    scheme_id = Column(
        UUID(as_uuid=True),
        ForeignKey("schemes.scheme_id"),
        nullable=False
    )

    source_title = Column(String, nullable=False)
    source_url = Column(Text, nullable=False)
    source_type = Column(String, nullable=False)

    verification_status = Column(
        String,
        nullable=False,
        server_default=text("'pending'")
    )

    verified_by = Column(
        UUID(as_uuid=True),
        ForeignKey("users.user_id"),
        nullable=True
    )

    verified_at = Column(DateTime(timezone=True), nullable=True)
    last_checked_at = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP")
    )

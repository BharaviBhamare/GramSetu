
from sqlalchemy import (
    Column,
    String,
    Text,
    Integer,
    Date,
    DateTime,
    ForeignKey,
    text
)
from sqlalchemy.dialects.postgresql import UUID, JSONB

from .base import Base


class SchemeRule(Base):
    __tablename__ = "scheme_rules"

    rule_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    scheme_id = Column(
        UUID(as_uuid=True),
        ForeignKey("schemes.scheme_id"),
        nullable=False
    )

    source_id = Column(
        UUID(as_uuid=True),
        ForeignKey("scheme_sources.source_id"),
        nullable=True
    )

    rule_name = Column(String, nullable=False)
    rule_description = Column(Text, nullable=True)
    rule_type = Column(String, nullable=False)

    conditions = Column(
        JSONB,
        nullable=False,
        server_default=text("'{}'::jsonb")
    )

    rule_version = Column(
        Integer,
        nullable=False,
        server_default=text("1")
    )

    verification_status = Column(
        String,
        nullable=False,
        server_default=text("'pending'")
    )

    effective_from = Column(Date, nullable=True)
    effective_until = Column(Date, nullable=True)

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

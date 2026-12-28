
from sqlalchemy import (
    Column,
    String,
    Text,
    Date,
    DateTime,
    ForeignKey,
    text
)
from sqlalchemy.dialects.postgresql import UUID, JSONB

from .base import Base


class BenefitRelationship(Base):
    __tablename__ = "benefit_relationships"

    relationship_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    source_scheme_id = Column(
        UUID(as_uuid=True),
        ForeignKey("schemes.scheme_id"),
        nullable=False
    )

    target_scheme_id = Column(
        UUID(as_uuid=True),
        ForeignKey("schemes.scheme_id"),
        nullable=False
    )

    relationship_type = Column(String, nullable=False)
    explanation = Column(Text, nullable=True)

    conditions = Column(
        JSONB,
        nullable=False,
        server_default=text("'{}'::jsonb")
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

from sqlalchemy import Column, Text, DateTime, ForeignKey, text
from sqlalchemy.dialects.postgresql import UUID

from .base import Base


class BenefitRelationshipSource(Base):
    __tablename__ = "benefit_relationship_sources"

    relationship_source_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    relationship_id = Column(
        UUID(as_uuid=True),
        ForeignKey("benefit_relationships.relationship_id"),
        nullable=False
    )

    source_id = Column(
        UUID(as_uuid=True),
        ForeignKey("scheme_sources.source_id"),
        nullable=False
    )

    evidence_notes = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP")
    )
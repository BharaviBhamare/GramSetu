from sqlalchemy import (
    Column, String, DateTime, ForeignKey, text
)
from sqlalchemy.dialects.postgresql import UUID, JSONB

from .base import Base


class BenefitJourney(Base):
    __tablename__ = "benefit_journeys"

    journey_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.user_id"),
        nullable=False
    )

    scheme_id = Column(
        UUID(as_uuid=True),
        ForeignKey("schemes.scheme_id"),
        nullable=False
    )

    application_id = Column(
        UUID(as_uuid=True),
        ForeignKey("application_records.id"),
        nullable=True
    )

    journey_title = Column(String, nullable=False)

    journey_status = Column(
        String,
        nullable=False,
        server_default=text("'active'")
    )

    started_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP")
    )

    completed_at = Column(DateTime(timezone=True), nullable=True)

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

    eligibility_check_id = Column(
        UUID(as_uuid=True),
        ForeignKey("eligibility_checks.eligibility_check_id"),
        nullable=True
    )

    personalization_context = Column(
        JSONB,
        nullable=False,
        server_default=text("'{}'::jsonb")
    )

    last_activity_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP")
    )

    generation_version = Column(String, nullable=True)
from sqlalchemy import (
    Column, String, Text, Numeric, DateTime,
    ForeignKey, text
)
from sqlalchemy.dialects.postgresql import UUID, JSONB

from .base import Base


class SchemeRecommendation(Base):
    __tablename__ = "scheme_recommendations"

    recommendation_id = Column(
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

    eligibility_check_id = Column(
        UUID(as_uuid=True),
        ForeignKey("eligibility_checks.eligibility_check_id"),
        nullable=True
    )

    recommendation_score = Column(Numeric, nullable=False)

    recommendation_reason = Column(Text, nullable=False)

    recommendation_source = Column(
        String,
        nullable=False,
        server_default=text("'hybrid'")
    )

    recommendation_status = Column(
        String,
        nullable=False,
        server_default=text("'recommended'")
    )

    model_version = Column(String, nullable=True)

    rules_version = Column(String, nullable=True)

    generated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP")
    )

    viewed_at = Column(DateTime(timezone=True), nullable=True)

    responded_at = Column(DateTime(timezone=True), nullable=True)

    expires_at = Column(DateTime(timezone=True), nullable=True)

    metadata_ = Column(
        "metadata",
        JSONB,
        nullable=False,
        server_default=text("'{}'::jsonb")
    )
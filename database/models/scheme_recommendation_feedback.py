from sqlalchemy import Column, String, Text, DateTime, ForeignKey, text
from sqlalchemy.dialects.postgresql import UUID

from .base import Base


class SchemeRecommendationFeedback(Base):
    __tablename__ = "scheme_recommendation_feedback"

    feedback_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    recommendation_id = Column(
        UUID(as_uuid=True),
        ForeignKey("scheme_recommendations.recommendation_id"),
        nullable=False
    )

    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.user_id"),
        nullable=False
    )

    feedback_type = Column(String, nullable=False)

    feedback_comment = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP")
    )
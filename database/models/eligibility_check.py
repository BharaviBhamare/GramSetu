from sqlalchemy import Column, String, Text, Integer, DateTime, ForeignKey, text
from sqlalchemy.dialects.postgresql import UUID, JSONB

from .base import Base


class EligibilityCheck(Base):
    __tablename__ = "eligibility_checks"

    eligibility_check_id = Column(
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

    result_status = Column(String, nullable=False)

    matched_rules = Column(
        JSONB,
        nullable=False,
        server_default=text("'[]'::jsonb")
    )

    failed_rules = Column(
        JSONB,
        nullable=False,
        server_default=text("'[]'::jsonb")
    )

    missing_information = Column(
        JSONB,
        nullable=False,
        server_default=text("'[]'::jsonb")
    )

    explanation = Column(Text, nullable=True)

    engine_version = Column(String, nullable=False)

    rule_version = Column(Integer, nullable=False)

    checked_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP")
    )

from sqlalchemy import (
    Column,
    String,
    Date,
    Numeric,
    DateTime,
    ForeignKey,
    text
)
from sqlalchemy.dialects.postgresql import UUID

from .base import Base


class FamilyMember(Base):
    __tablename__ = "family_members"

    family_member_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    profile_id = Column(
        UUID(as_uuid=True),
        ForeignKey("citizen_profiles.profile_id"),
        nullable=False
    )

    full_name = Column(String, nullable=False)
    relationship = Column(String, nullable=False)

    date_of_birth = Column(Date, nullable=True)
    gender = Column(String, nullable=True)
    occupation = Column(String, nullable=True)
    annual_income = Column(Numeric, nullable=True)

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

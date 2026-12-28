
from sqlalchemy import (
    Column,
    String,
    Date,
    Numeric,
    Boolean,
    DateTime,
    ForeignKey,
    text
)
from sqlalchemy.dialects.postgresql import UUID

from .base import Base


class CitizenProfile(Base):
    __tablename__ = "citizen_profiles"

    profile_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.user_id"),
        nullable=False
    )

    full_name = Column(String, nullable=False)
    date_of_birth = Column(Date, nullable=True)
    gender = Column(String, nullable=True)

    state = Column(String, nullable=True)
    district = Column(String, nullable=True)
    taluka = Column(String, nullable=True)
    village = Column(String, nullable=True)
    pincode = Column(String, nullable=True)

    occupation = Column(String, nullable=True)
    annual_income = Column(Numeric, nullable=True)
    social_category = Column(String, nullable=True)

    is_farmer = Column(
        Boolean,
        nullable=False,
        server_default=text("false")
    )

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

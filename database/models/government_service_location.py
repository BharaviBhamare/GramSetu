from sqlalchemy import (
    Column, String, Text, Boolean, DateTime,
    ForeignKey, Numeric, text
)
from sqlalchemy.dialects.postgresql import UUID, JSONB

from .base import Base


class GovernmentServiceLocation(Base):
    __tablename__ = "government_service_locations"

    location_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    department_id = Column(
        UUID(as_uuid=True),
        ForeignKey("government_departments.department_id"),
        nullable=True
    )

    location_name = Column(String, nullable=False)
    location_type = Column(String, nullable=False)

    state = Column(String, nullable=False)
    district = Column(String, nullable=False)
    taluka = Column(String, nullable=True)
    village = Column(String, nullable=True)

    address = Column(Text, nullable=False)
    pincode = Column(String, nullable=True)

    latitude = Column(Numeric, nullable=False)
    longitude = Column(Numeric, nullable=False)

    contact_number = Column(String, nullable=True)
    email = Column(String, nullable=True)

    opening_hours = Column(
        JSONB,
        nullable=False,
        server_default=text("'{}'::jsonb")
    )

    accessibility_information = Column(Text, nullable=True)

    is_active = Column(
        Boolean,
        nullable=False,
        server_default=text("true")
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
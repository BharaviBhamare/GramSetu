from sqlalchemy import (
    Column, String, Text, DateTime,
    ForeignKey, Numeric, Integer, Boolean, text
)
from sqlalchemy.dialects.postgresql import UUID, JSONB

from .base import Base


class GovernmentLocationService(Base):
    __tablename__ = "government_location_services"

    location_service_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    location_id = Column(
        UUID(as_uuid=True),
        ForeignKey("government_service_locations.location_id"),
        nullable=False
    )

    service_name = Column(String, nullable=False)
    service_description = Column(Text, nullable=True)
    service_category = Column(String, nullable=True)
    application_url = Column(Text, nullable=True)

    required_documents = Column(
        JSONB,
        nullable=False,
        server_default=text("'[]'::jsonb")
    )

    service_fee = Column(
        Numeric,
        nullable=False,
        server_default=text("0")
    )

    estimated_processing_days = Column(Integer, nullable=True)

    is_available = Column(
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
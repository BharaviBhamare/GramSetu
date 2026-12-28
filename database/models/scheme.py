
from sqlalchemy import (
    Column,
    String,
    Text,
    Numeric,
    Date,
    DateTime,
    ForeignKey,
    text
)
from sqlalchemy.dialects.postgresql import UUID

from .base import Base


class Scheme(Base):
    __tablename__ = "schemes"

    scheme_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    scheme_code = Column(String, nullable=True, unique=True)
    scheme_name = Column(String, nullable=False)
    description = Column(Text, nullable=False)

    department_id = Column(
        UUID(as_uuid=True),
        ForeignKey("government_departments.department_id"),
        nullable=True
    )

    government_level = Column(String, nullable=False)
    state = Column(String, nullable=True)
    scheme_category = Column(String, nullable=True)
    benefit_type = Column(String, nullable=True)
    benefit_amount = Column(Numeric, nullable=True)
    benefit_frequency = Column(String, nullable=True)

    application_url = Column(Text, nullable=True)

    application_start_date = Column(Date, nullable=True)
    application_end_date = Column(Date, nullable=True)

    scheme_status = Column(
        String,
        nullable=False,
        server_default=text("'under_verification'")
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

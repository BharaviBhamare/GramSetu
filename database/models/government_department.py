
from sqlalchemy import (
    Column,
    String,
    Text,
    Boolean,
    DateTime,
    text
)
from sqlalchemy.dialects.postgresql import UUID

from .base import Base


class GovernmentDepartment(Base):
    __tablename__ = "government_departments"

    department_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    department_name = Column(String, nullable=False)
    department_level = Column(String, nullable=False)

    state = Column(String, nullable=True)
    description = Column(Text, nullable=True)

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


from sqlalchemy import Column, String, DateTime, Text, text
from sqlalchemy.dialects.postgresql import UUID

from .base import Base


class User(Base):
    __tablename__ = "users"

    user_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    full_name = Column(String(150), nullable=True)

    email = Column(String, unique=True, nullable=True)

    mobile_number = Column(String, unique=True, nullable=True)

    password_hash = Column(Text, nullable=True)

    role = Column(
        String,
        nullable=False,
        server_default=text("'citizen'")
    )

    preferred_language = Column(
        String,
        nullable=False,
        server_default=text("'mr'")
    )

    account_status = Column(
        String,
        nullable=False,
        server_default=text("'active'")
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

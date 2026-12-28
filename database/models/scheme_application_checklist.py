
from sqlalchemy import (
    Column,
    String,
    Text,
    Date,
    DateTime,
    ForeignKey,
    text
)
from sqlalchemy.dialects.postgresql import UUID

from .base import Base


class SchemeApplicationChecklist(Base):
    __tablename__ = "scheme_application_checklists"

    checklist_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    scheme_id = Column(
        UUID(as_uuid=True),
        ForeignKey("schemes.scheme_id"),
        nullable=False
    )

    checklist_title = Column(String, nullable=False)
    checklist_description = Column(Text, nullable=True)

    checklist_version = Column(
        String,
        nullable=False,
        server_default=text("'1.0'")
    )

    checklist_status = Column(
        String,
        nullable=False,
        server_default=text("'active'")
    )

    effective_from = Column(Date, nullable=True)
    effective_until = Column(Date, nullable=True)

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

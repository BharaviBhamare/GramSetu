
from sqlalchemy import (
    Column,
    String,
    Text,
    Boolean,
    Integer,
    DateTime,
    ForeignKey,
    text
)
from sqlalchemy.dialects.postgresql import UUID

from .base import Base


class SchemeApplicationChecklistItem(Base):
    __tablename__ = "scheme_application_checklist_items"

    checklist_item_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    checklist_id = Column(
        UUID(as_uuid=True),
        ForeignKey("scheme_application_checklists.checklist_id"),
        nullable=False
    )

    item_title = Column(String, nullable=False)
    item_description = Column(Text, nullable=True)

    item_type = Column(
        String,
        nullable=False,
        server_default=text("'other'")
    )

    is_mandatory = Column(
        Boolean,
        nullable=False,
        server_default=text("true")
    )

    display_order = Column(Integer, nullable=False)
    estimated_days = Column(Integer, nullable=True)

    related_document_requirement_id = Column(
        UUID(as_uuid=True),
        ForeignKey("scheme_document_requirements.requirement_id"),
        nullable=True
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

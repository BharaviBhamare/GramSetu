from sqlalchemy import (
    Column, String, Text, Integer,
    DateTime, ForeignKey, text
)
from sqlalchemy.dialects.postgresql import UUID, JSONB

from .base import Base


class AIMessage(Base):
    __tablename__ = "ai_messages"

    message_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    conversation_id = Column(
        UUID(as_uuid=True),
        ForeignKey("ai_conversations.conversation_id"),
        nullable=False
    )

    sender_role = Column(String, nullable=False)

    message_type = Column(
        String,
        nullable=False,
        server_default=text("'text'")
    )

    message_content = Column(Text, nullable=False)

    language_code = Column(String, nullable=True)
    ai_provider = Column(String, nullable=True)
    ai_model = Column(String, nullable=True)
    model_version = Column(String, nullable=True)

    input_tokens = Column(Integer, nullable=True)
    output_tokens = Column(Integer, nullable=True)

    moderation_status = Column(
        String,
        nullable=False,
        server_default=text("'not_checked'")
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP")
    )

    metadata_ = Column(
        "metadata",
        JSONB,
        nullable=False,
        server_default=text("'{}'::jsonb")
    )
from sqlalchemy import Column, String, DateTime, ForeignKey, text
from sqlalchemy.dialects.postgresql import UUID, JSONB

from .base import Base


class AIConversation(Base):
    __tablename__ = "ai_conversations"

    conversation_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.user_id"),
        nullable=False
    )

    conversation_title = Column(String, nullable=True)

    language_code = Column(
        String,
        nullable=False,
        server_default=text("'mr'")
    )

    conversation_channel = Column(
        String,
        nullable=False,
        server_default=text("'text'")
    )

    conversation_status = Column(
        String,
        nullable=False,
        server_default=text("'active'")
    )

    started_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP")
    )

    last_message_at = Column(DateTime(timezone=True), nullable=True)
    ended_at = Column(DateTime(timezone=True), nullable=True)

    metadata_ = Column(
        "metadata",
        JSONB,
        nullable=False,
        server_default=text("'{}'::jsonb")
    )
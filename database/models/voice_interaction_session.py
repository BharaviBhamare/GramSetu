from sqlalchemy import (
    Column, String, Integer, DateTime, ForeignKey, text
)
from sqlalchemy.dialects.postgresql import UUID, JSONB

from .base import Base


class VoiceInteractionSession(Base):
    __tablename__ = "voice_interaction_sessions"

    voice_session_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.user_id"),
        nullable=False
    )

    conversation_id = Column(
        UUID(as_uuid=True),
        ForeignKey("ai_conversations.conversation_id"),
        nullable=True
    )

    language_code = Column(
        String,
        nullable=False,
        server_default=text("'mr'")
    )

    voice_session_status = Column(
        String,
        nullable=False,
        server_default=text("'started'")
    )

    started_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP")
    )

    ended_at = Column(DateTime(timezone=True), nullable=True)

    total_events = Column(
        Integer,
        nullable=False,
        server_default=text("0")
    )

    metadata_ = Column(
        "metadata",
        JSONB,
        nullable=False,
        server_default=text("'{}'::jsonb")
    )
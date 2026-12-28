from sqlalchemy import (
    Column, String, Text, Integer, DateTime,
    ForeignKey, Numeric, text
)
from sqlalchemy.dialects.postgresql import UUID, JSONB

from .base import Base


class VoiceInteractionEvent(Base):
    __tablename__ = "voice_interaction_events"

    voice_event_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    voice_session_id = Column(
        UUID(as_uuid=True),
        ForeignKey("voice_interaction_sessions.voice_session_id"),
        nullable=False
    )

    message_id = Column(
        UUID(as_uuid=True),
        ForeignKey("ai_messages.message_id"),
        nullable=True
    )

    event_type = Column(String, nullable=False)

    processing_status = Column(
        String,
        nullable=False,
        server_default=text("'pending'")
    )

    input_language = Column(String, nullable=True)
    output_language = Column(String, nullable=True)

    transcription_text = Column(Text, nullable=True)
    response_text = Column(Text, nullable=True)

    speech_provider = Column(String, nullable=True)
    speech_model = Column(String, nullable=True)

    processing_duration_ms = Column(Integer, nullable=True)
    confidence_score = Column(Numeric, nullable=True)

    error_code = Column(String, nullable=True)
    error_message = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP")
    )

    completed_at = Column(DateTime(timezone=True), nullable=True)

    metadata_ = Column(
        "metadata",
        JSONB,
        nullable=False,
        server_default=text("'{}'::jsonb")
    )
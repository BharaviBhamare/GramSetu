
BEGIN;

-- ==========================================
-- MIGRATION 013: VOICE INTERACTION HISTORY
-- ==========================================

-- TABLE 1: VOICE INTERACTION SESSIONS

CREATE TABLE voice_interaction_sessions (
    voice_session_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    user_id UUID NOT NULL,
    conversation_id UUID,

    language_code VARCHAR(10) NOT NULL DEFAULT 'mr',

    voice_session_status VARCHAR(20) NOT NULL DEFAULT 'started',

    started_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ended_at TIMESTAMPTZ,

    total_events INTEGER NOT NULL DEFAULT 0,

    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,

    CONSTRAINT fk_voice_session_user
        FOREIGN KEY (user_id)
        REFERENCES users(user_id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_voice_session_conversation
        FOREIGN KEY (conversation_id)
        REFERENCES ai_conversations(conversation_id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_voice_session_status
        CHECK (
            voice_session_status IN (
                'started',
                'active',
                'completed',
                'failed',
                'cancelled'
            )
        ),

    CONSTRAINT chk_voice_session_dates
        CHECK (
            ended_at IS NULL
            OR ended_at >= started_at
        ),

    CONSTRAINT chk_voice_session_events
        CHECK (total_events >= 0),

    CONSTRAINT chk_voice_session_metadata
        CHECK (jsonb_typeof(metadata) = 'object')
);

-- ==========================================
-- TABLE 2: VOICE INTERACTION EVENTS
-- ==========================================

CREATE TABLE voice_interaction_events (
    voice_event_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    voice_session_id UUID NOT NULL,
    message_id UUID,

    event_type VARCHAR(30) NOT NULL,

    processing_status VARCHAR(20) NOT NULL DEFAULT 'pending',

    input_language VARCHAR(10),
    output_language VARCHAR(10),

    transcription_text TEXT,
    response_text TEXT,

    speech_provider VARCHAR(50),
    speech_model VARCHAR(100),

    processing_duration_ms INTEGER,

    confidence_score NUMERIC(5,4),

    error_code VARCHAR(100),
    error_message TEXT,

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMPTZ,

    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,

    CONSTRAINT fk_voice_event_session
        FOREIGN KEY (voice_session_id)
        REFERENCES voice_interaction_sessions(voice_session_id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_voice_event_message
        FOREIGN KEY (message_id)
        REFERENCES ai_messages(message_id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_voice_event_type
        CHECK (
            event_type IN (
                'speech_to_text',
                'text_to_speech',
                'voice_command',
                'voice_response'
            )
        ),

    CONSTRAINT chk_voice_event_status
        CHECK (
            processing_status IN (
                'pending',
                'processing',
                'completed',
                'failed'
            )
        ),

    CONSTRAINT chk_voice_event_duration
        CHECK (
            processing_duration_ms IS NULL
            OR processing_duration_ms >= 0
        ),

    CONSTRAINT chk_voice_event_confidence
        CHECK (
            confidence_score IS NULL
            OR confidence_score BETWEEN 0 AND 1
        ),

    CONSTRAINT chk_voice_event_dates
        CHECK (
            completed_at IS NULL
            OR completed_at >= created_at
        ),

    CONSTRAINT chk_voice_event_metadata
        CHECK (jsonb_typeof(metadata) = 'object')
);

-- ==========================================
-- INDEXES
-- ==========================================

CREATE INDEX idx_voice_sessions_user
ON voice_interaction_sessions(user_id);

CREATE INDEX idx_voice_sessions_conversation
ON voice_interaction_sessions(conversation_id);

CREATE INDEX idx_voice_sessions_started
ON voice_interaction_sessions(started_at DESC);

CREATE INDEX idx_voice_sessions_status
ON voice_interaction_sessions(voice_session_status);

CREATE INDEX idx_voice_events_session
ON voice_interaction_events(voice_session_id);

CREATE INDEX idx_voice_events_message
ON voice_interaction_events(message_id);

CREATE INDEX idx_voice_events_type
ON voice_interaction_events(event_type);

CREATE INDEX idx_voice_events_status
ON voice_interaction_events(processing_status);

CREATE INDEX idx_voice_events_created
ON voice_interaction_events(created_at DESC);

-- ==========================================
-- COMMENTS
-- ==========================================

COMMENT ON TABLE voice_interaction_sessions IS
'Stores voice assistant interaction sessions for GramSetu users.';

COMMENT ON TABLE voice_interaction_events IS
'Stores speech-to-text and text-to-speech processing events.';

COMMENT ON COLUMN voice_interaction_events.transcription_text IS
'Stores recognized speech text. Apply privacy and retention policies.';

COMMENT ON COLUMN voice_interaction_events.confidence_score IS
'Speech recognition confidence score between 0 and 1.';

COMMENT ON COLUMN voice_interaction_events.metadata IS
'Stores non-sensitive voice processing metadata. Do not store raw audio, OTPs, passwords or biometric data here.';

COMMIT;

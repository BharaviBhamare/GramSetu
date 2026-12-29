
BEGIN;

-- ==========================================
-- MIGRATION 012: AI CONVERSATIONS
-- ==========================================

-- TABLE 1: AI CONVERSATIONS

CREATE TABLE ai_conversations (
    conversation_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    user_id UUID NOT NULL,

    conversation_title VARCHAR(255),

    language_code VARCHAR(10) NOT NULL DEFAULT 'mr',

    conversation_channel VARCHAR(30) NOT NULL DEFAULT 'text',

    conversation_status VARCHAR(30) NOT NULL DEFAULT 'active',

    started_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    last_message_at TIMESTAMPTZ,
    ended_at TIMESTAMPTZ,

    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,

    CONSTRAINT fk_ai_conversation_user
        FOREIGN KEY (user_id)
        REFERENCES users(user_id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_ai_conversation_channel
        CHECK (
            conversation_channel IN ('text', 'voice', 'mixed')
        ),

    CONSTRAINT chk_ai_conversation_status
        CHECK (
            conversation_status IN (
                'active',
                'completed',
                'archived',
                'failed'
            )
        ),

    CONSTRAINT chk_ai_conversation_dates
        CHECK (
            (last_message_at IS NULL OR last_message_at >= started_at)
            AND
            (ended_at IS NULL OR ended_at >= started_at)
        ),

    CONSTRAINT chk_ai_conversation_metadata
        CHECK (jsonb_typeof(metadata) = 'object')
);

-- TABLE 2: AI MESSAGES

CREATE TABLE ai_messages (
    message_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    conversation_id UUID NOT NULL,

    sender_role VARCHAR(30) NOT NULL,

    message_type VARCHAR(30) NOT NULL DEFAULT 'text',

    message_content TEXT NOT NULL,

    language_code VARCHAR(10),

    ai_provider VARCHAR(100),
    ai_model VARCHAR(100),
    model_version VARCHAR(100),

    input_tokens INTEGER,
    output_tokens INTEGER,

    moderation_status VARCHAR(30) NOT NULL DEFAULT 'not_checked',

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,

    CONSTRAINT fk_ai_message_conversation
        FOREIGN KEY (conversation_id)
        REFERENCES ai_conversations(conversation_id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_ai_message_sender
        CHECK (
            sender_role IN ('user', 'assistant', 'system')
        ),

    CONSTRAINT chk_ai_message_type
        CHECK (
            message_type IN ('text', 'voice', 'image', 'document', 'system')
        ),

    CONSTRAINT chk_ai_message_moderation
        CHECK (
            moderation_status IN (
                'not_checked',
                'approved',
                'flagged',
                'blocked',
                'review_required'
            )
        ),

    CONSTRAINT chk_ai_message_tokens
        CHECK (
            (input_tokens IS NULL OR input_tokens >= 0)
            AND
            (output_tokens IS NULL OR output_tokens >= 0)
        ),

    CONSTRAINT chk_ai_message_metadata
        CHECK (jsonb_typeof(metadata) = 'object')
);

-- INDEXES

CREATE INDEX idx_ai_conversations_user
ON ai_conversations(user_id);

CREATE INDEX idx_ai_conversations_status
ON ai_conversations(conversation_status);

CREATE INDEX idx_ai_conversations_started
ON ai_conversations(started_at DESC);

CREATE INDEX idx_ai_messages_conversation
ON ai_messages(conversation_id);

CREATE INDEX idx_ai_messages_created
ON ai_messages(created_at DESC);

CREATE INDEX idx_ai_messages_sender
ON ai_messages(sender_role);

-- COMMENTS

COMMENT ON TABLE ai_conversations IS
'Stores citizen conversations with the GramSetu AI assistant.';

COMMENT ON TABLE ai_messages IS
'Stores messages exchanged between citizens and the GramSetu AI assistant.';

COMMENT ON COLUMN ai_messages.message_content IS
'Stores message text. Apply privacy and retention controls to personal information.';

COMMENT ON COLUMN ai_messages.metadata IS
'Stores non-sensitive message metadata.';

COMMIT;

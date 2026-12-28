
-- ============================================================
-- GramSetu
-- Migration 008: Create Audit Logs
-- Purpose: Track important user and administrative activities
-- Database: PostgreSQL
-- ============================================================

BEGIN;

-- ------------------------------------------------------------
-- 1. Create audit_logs table
-- ------------------------------------------------------------

CREATE TABLE IF NOT EXISTS audit_logs (

    audit_log_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    -- User who performed the action
    actor_user_id UUID,

    -- Action performed
    action VARCHAR(100) NOT NULL,

    -- Entity affected by the action
    entity_type VARCHAR(100) NOT NULL,
    entity_id UUID,

    -- Previous and new values
    old_values JSONB,
    new_values JSONB,

    -- Additional action information
    description TEXT,
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,

    -- Request tracking
    request_id UUID,
    ip_address INET,
    user_agent TEXT,

    -- Action result
    action_status VARCHAR(20) NOT NULL DEFAULT 'success',

    -- Timestamp
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    -- Foreign key
    CONSTRAINT fk_audit_logs_actor
        FOREIGN KEY (actor_user_id)
        REFERENCES users(user_id)
        ON DELETE SET NULL,

    -- Validate action status
    CONSTRAINT chk_audit_logs_action_status
        CHECK (
            action_status IN (
                'success',
                'failed',
                'denied'
            )
        ),

    -- Metadata must be a JSON object
    CONSTRAINT chk_audit_logs_metadata
        CHECK (
            jsonb_typeof(metadata) = 'object'
        ),

    -- Old values must be JSON object or null
    CONSTRAINT chk_audit_logs_old_values
        CHECK (
            old_values IS NULL
            OR jsonb_typeof(old_values) = 'object'
        ),

    -- New values must be JSON object or null
    CONSTRAINT chk_audit_logs_new_values
        CHECK (
            new_values IS NULL
            OR jsonb_typeof(new_values) = 'object'
        )

);


-- ------------------------------------------------------------
-- 2. Indexes for audit log searching
-- ------------------------------------------------------------

CREATE INDEX IF NOT EXISTS
idx_audit_logs_actor_user_id
ON audit_logs(actor_user_id);

CREATE INDEX IF NOT EXISTS
idx_audit_logs_action
ON audit_logs(action);

CREATE INDEX IF NOT EXISTS
idx_audit_logs_entity
ON audit_logs(entity_type, entity_id);

CREATE INDEX IF NOT EXISTS
idx_audit_logs_created_at
ON audit_logs(created_at DESC);

CREATE INDEX IF NOT EXISTS
idx_audit_logs_action_status
ON audit_logs(action_status);

CREATE INDEX IF NOT EXISTS
idx_audit_logs_request_id
ON audit_logs(request_id);


-- ------------------------------------------------------------
-- 3. Comments for documentation
-- ------------------------------------------------------------

COMMENT ON TABLE audit_logs IS
'Stores audit records for important GramSetu application activities.';

COMMENT ON COLUMN audit_logs.actor_user_id IS
'User who performed the action. NULL may represent a deleted user or system action.';

COMMENT ON COLUMN audit_logs.old_values IS
'Previous entity values. Sensitive personal information must not be stored here.';

COMMENT ON COLUMN audit_logs.new_values IS
'Updated entity values. Sensitive personal information must not be stored here.';

COMMENT ON COLUMN audit_logs.metadata IS
'Additional non-sensitive structured audit information.';

COMMENT ON COLUMN audit_logs.created_at IS
'Timestamp when the audit event was recorded.';


COMMIT;

-- ============================================================
-- END OF MIGRATION 008
-- ============================================================

-- ============================================================
-- GramSetu
-- Migration 008: Create Audit Logs
-- Purpose: Track important user and administrative activities
-- Database: PostgreSQL
-- ============================================================

BEGIN;

-- ------------------------------------------------------------
-- 1. Create audit_logs table
-- ------------------------------------------------------------

CREATE TABLE IF NOT EXISTS audit_logs (

    audit_log_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    -- User who performed the action
    actor_user_id UUID,

    -- Action performed
    action VARCHAR(100) NOT NULL,

    -- Entity affected by the action
    entity_type VARCHAR(100) NOT NULL,
    entity_id UUID,

    -- Previous and new values
    old_values JSONB,
    new_values JSONB,

    -- Additional action information
    description TEXT,
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,

    -- Request tracking
    request_id UUID,
    ip_address INET,
    user_agent TEXT,

    -- Action result
    action_status VARCHAR(20) NOT NULL DEFAULT 'success',

    -- Timestamp
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    -- Foreign key
    CONSTRAINT fk_audit_logs_actor
        FOREIGN KEY (actor_user_id)
        REFERENCES users(user_id)
        ON DELETE SET NULL,

    -- Validate action status
    CONSTRAINT chk_audit_logs_action_status
        CHECK (
            action_status IN (
                'success',
                'failed',
                'denied'
            )
        ),

    -- Metadata must be a JSON object
    CONSTRAINT chk_audit_logs_metadata
        CHECK (
            jsonb_typeof(metadata) = 'object'
        ),

    -- Old values must be JSON object or null
    CONSTRAINT chk_audit_logs_old_values
        CHECK (
            old_values IS NULL
            OR jsonb_typeof(old_values) = 'object'
        ),

    -- New values must be JSON object or null
    CONSTRAINT chk_audit_logs_new_values
        CHECK (
            new_values IS NULL
            OR jsonb_typeof(new_values) = 'object'
        )

);


-- ------------------------------------------------------------
-- 2. Indexes for audit log searching
-- ------------------------------------------------------------

CREATE INDEX IF NOT EXISTS
idx_audit_logs_actor_user_id
ON audit_logs(actor_user_id);

CREATE INDEX IF NOT EXISTS
idx_audit_logs_action
ON audit_logs(action);

CREATE INDEX IF NOT EXISTS
idx_audit_logs_entity
ON audit_logs(entity_type, entity_id);

CREATE INDEX IF NOT EXISTS
idx_audit_logs_created_at
ON audit_logs(created_at DESC);

CREATE INDEX IF NOT EXISTS
idx_audit_logs_action_status
ON audit_logs(action_status);

CREATE INDEX IF NOT EXISTS
idx_audit_logs_request_id
ON audit_logs(request_id);


-- ------------------------------------------------------------
-- 3. Comments for documentation
-- ------------------------------------------------------------

COMMENT ON TABLE audit_logs IS
'Stores audit records for important GramSetu application activities.';

COMMENT ON COLUMN audit_logs.actor_user_id IS
'User who performed the action. NULL may represent a deleted user or system action.';

COMMENT ON COLUMN audit_logs.old_values IS
'Previous entity values. Sensitive personal information must not be stored here.';

COMMENT ON COLUMN audit_logs.new_values IS
'Updated entity values. Sensitive personal information must not be stored here.';

COMMENT ON COLUMN audit_logs.metadata IS
'Additional non-sensitive structured audit information.';

COMMENT ON COLUMN audit_logs.created_at IS
'Timestamp when the audit event was recorded.';


COMMIT;

-- ============================================================
-- END OF MIGRATION 008
-- ============================================================


-- ============================================================
-- GramSetu
-- Migration 009: Create Notifications
-- Purpose: User notifications and reminders
-- Database: PostgreSQL
-- ============================================================

BEGIN;

-- ------------------------------------------------------------
-- 1. Create notifications table
-- ------------------------------------------------------------

CREATE TABLE IF NOT EXISTS notifications (

    notification_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    -- Notification receiver
    user_id UUID NOT NULL,

    -- Notification details
    notification_type VARCHAR(50) NOT NULL,
    title VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,

    -- Regional language support
    language_code VARCHAR(10) NOT NULL DEFAULT 'mr',

    -- Related application or scheme
    related_entity_type VARCHAR(50),
    related_entity_id UUID,

    -- Notification priority
    priority VARCHAR(20) NOT NULL DEFAULT 'normal',

    -- Read / unread tracking
    is_read BOOLEAN NOT NULL DEFAULT FALSE,
    read_at TIMESTAMPTZ,

    -- Delivery tracking
    delivery_status VARCHAR(20) NOT NULL DEFAULT 'pending',
    delivery_channel VARCHAR(20) NOT NULL DEFAULT 'in_app',
    delivered_at TIMESTAMPTZ,

    -- Scheduling
    scheduled_at TIMESTAMPTZ,
    expires_at TIMESTAMPTZ,

    -- Additional information
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    -- Foreign key
    CONSTRAINT fk_notifications_user
        FOREIGN KEY (user_id)
        REFERENCES users(user_id)
        ON DELETE RESTRICT,

    -- Notification type validation
    CONSTRAINT chk_notifications_type
        CHECK (
            notification_type IN (
                'application_update',
                'scheme_update',
                'document_verification',
                'journey_reminder',
                'eligibility_result',
                'general',
                'system'
            )
        ),

    -- Priority validation
    CONSTRAINT chk_notifications_priority
        CHECK (
            priority IN (
                'low',
                'normal',
                'high',
                'urgent'
            )
        ),

    -- Delivery status validation
    CONSTRAINT chk_notifications_delivery_status
        CHECK (
            delivery_status IN (
                'pending',
                'sent',
                'delivered',
                'failed',
                'cancelled'
            )
        ),

    -- Delivery channel validation
    CONSTRAINT chk_notifications_delivery_channel
        CHECK (
            delivery_channel IN (
                'in_app',
                'sms',
                'email',
                'push'
            )
        ),

    -- Read timestamp consistency
    CONSTRAINT chk_notifications_read_at
        CHECK (
            (is_read = FALSE AND read_at IS NULL)
            OR
            (is_read = TRUE AND read_at IS NOT NULL)
        ),

    -- Expiry must be after creation
    CONSTRAINT chk_notifications_expiry
        CHECK (
            expires_at IS NULL
            OR expires_at > created_at
        ),

    -- Metadata must be JSON object
    CONSTRAINT chk_notifications_metadata
        CHECK (
            jsonb_typeof(metadata) = 'object'
        ),

    -- Language code validation
    CONSTRAINT chk_notifications_language
        CHECK (
            language_code ~ '^[a-z]{2}(-[A-Z]{2})?$'
        )

);


-- ------------------------------------------------------------
-- 2. Indexes
-- ------------------------------------------------------------

CREATE INDEX IF NOT EXISTS
idx_notifications_user_id
ON notifications(user_id);

CREATE INDEX IF NOT EXISTS
idx_notifications_user_unread
ON notifications(user_id, created_at DESC)
WHERE is_read = FALSE;

CREATE INDEX IF NOT EXISTS
idx_notifications_type
ON notifications(notification_type);

CREATE INDEX IF NOT EXISTS
idx_notifications_delivery_status
ON notifications(delivery_status);

CREATE INDEX IF NOT EXISTS
idx_notifications_scheduled_at
ON notifications(scheduled_at)
WHERE delivery_status = 'pending';

CREATE INDEX IF NOT EXISTS
idx_notifications_created_at
ON notifications(created_at DESC);

CREATE INDEX IF NOT EXISTS
idx_notifications_related_entity
ON notifications(related_entity_type, related_entity_id);


-- ------------------------------------------------------------
-- 3. Documentation
-- ------------------------------------------------------------

COMMENT ON TABLE notifications IS
'Stores user notifications, reminders, and delivery tracking for GramSetu.';

COMMENT ON COLUMN notifications.language_code IS
'Language used for notification content, such as mr or en.';

COMMENT ON COLUMN notifications.related_entity_id IS
'Identifier of related application, scheme, document, or journey.';

COMMENT ON COLUMN notifications.metadata IS
'Additional non-sensitive notification metadata.';

COMMENT ON COLUMN notifications.delivery_status IS
'Tracks notification delivery progress.';

COMMIT;

-- ============================================================
-- END OF MIGRATION 009
-- ============================================================


BEGIN;

-- ==========================================
-- MIGRATION 017: ADMIN REVIEW & MODERATION
-- ==========================================

-- TABLE 1: ADMIN REVIEW CASES

CREATE TABLE admin_review_cases (
    review_case_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    entity_type VARCHAR(40) NOT NULL,
    entity_id UUID NOT NULL,

    review_category VARCHAR(40) NOT NULL,

    case_title VARCHAR(200) NOT NULL,
    case_description TEXT,

    priority VARCHAR(20) NOT NULL DEFAULT 'normal',

    review_status VARCHAR(30) NOT NULL DEFAULT 'pending',

    assigned_to UUID,

    submitted_by UUID,

    assigned_at TIMESTAMPTZ,
    due_at TIMESTAMPTZ,
    resolved_at TIMESTAMPTZ,

    resolution_notes TEXT,

    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_admin_review_assigned_to
        FOREIGN KEY (assigned_to)
        REFERENCES users(user_id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_admin_review_submitted_by
        FOREIGN KEY (submitted_by)
        REFERENCES users(user_id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_admin_review_entity_type
        CHECK (
            entity_type IN (
                'application',
                'document',
                'scheme',
                'scheme_rule',
                'benefit_relationship',
                'ocr_result',
                'recommendation',
                'other'
            )
        ),

    CONSTRAINT chk_admin_review_category
        CHECK (
            review_category IN (
                'application_verification',
                'document_verification',
                'scheme_verification',
                'eligibility_review',
                'benefit_compatibility',
                'ocr_verification',
                'content_moderation',
                'other'
            )
        ),

    CONSTRAINT chk_admin_review_priority
        CHECK (
            priority IN (
                'low',
                'normal',
                'high',
                'urgent'
            )
        ),

    CONSTRAINT chk_admin_review_status
        CHECK (
            review_status IN (
                'pending',
                'assigned',
                'in_review',
                'approved',
                'rejected',
                'requires_correction',
                'escalated',
                'closed'
            )
        ),

    CONSTRAINT chk_admin_review_dates
        CHECK (
            (assigned_at IS NULL OR assigned_at >= created_at)
            AND
            (resolved_at IS NULL OR resolved_at >= created_at)
        ),

    CONSTRAINT chk_admin_review_metadata
        CHECK (jsonb_typeof(metadata) = 'object')
);

-- ==========================================
-- TABLE 2: ADMIN REVIEW ACTION HISTORY
-- ==========================================

CREATE TABLE admin_review_actions (
    review_action_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    review_case_id UUID NOT NULL,

    performed_by UUID,

    action_type VARCHAR(40) NOT NULL,

    previous_status VARCHAR(30),
    new_status VARCHAR(30),

    action_notes TEXT,

    action_metadata JSONB NOT NULL DEFAULT '{}'::jsonb,

    performed_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_admin_review_action_case
        FOREIGN KEY (review_case_id)
        REFERENCES admin_review_cases(review_case_id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_admin_review_action_user
        FOREIGN KEY (performed_by)
        REFERENCES users(user_id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_admin_review_action_type
        CHECK (
            action_type IN (
                'created',
                'assigned',
                'reassigned',
                'started_review',
                'approved',
                'rejected',
                'correction_requested',
                'escalated',
                'commented',
                'closed',
                'reopened'
            )
        ),

    CONSTRAINT chk_admin_review_action_metadata
        CHECK (jsonb_typeof(action_metadata) = 'object')
);

-- ==========================================
-- INDEXES: ADMIN REVIEW CASES
-- ==========================================

CREATE INDEX idx_admin_review_entity
ON admin_review_cases(entity_type, entity_id);

CREATE INDEX idx_admin_review_category
ON admin_review_cases(review_category);

CREATE INDEX idx_admin_review_status
ON admin_review_cases(review_status);

CREATE INDEX idx_admin_review_priority
ON admin_review_cases(priority);

CREATE INDEX idx_admin_review_assigned
ON admin_review_cases(assigned_to);

CREATE INDEX idx_admin_review_submitted_by
ON admin_review_cases(submitted_by);

CREATE INDEX idx_admin_review_created
ON admin_review_cases(created_at DESC);

CREATE INDEX idx_admin_review_pending
ON admin_review_cases(priority, created_at)
WHERE review_status IN ('pending', 'assigned', 'in_review');

CREATE INDEX idx_admin_review_due
ON admin_review_cases(due_at)
WHERE due_at IS NOT NULL
AND review_status NOT IN ('approved', 'rejected', 'closed');

-- ==========================================
-- INDEXES: ADMIN REVIEW ACTIONS
-- ==========================================

CREATE INDEX idx_admin_review_actions_case
ON admin_review_actions(review_case_id);

CREATE INDEX idx_admin_review_actions_user
ON admin_review_actions(performed_by);

CREATE INDEX idx_admin_review_actions_type
ON admin_review_actions(action_type);

CREATE INDEX idx_admin_review_actions_date
ON admin_review_actions(performed_at DESC);

-- ==========================================
-- COMMENTS
-- ==========================================

COMMENT ON TABLE admin_review_cases IS
'Stores review cases assigned to authorized government administrators and officers.';

COMMENT ON TABLE admin_review_actions IS
'Stores the history of actions performed during administrative review.';

COMMENT ON COLUMN admin_review_cases.entity_id IS
'References the UUID of the entity under review. Entity type identifies the target table.';

COMMENT ON COLUMN admin_review_cases.metadata IS
'Stores non-sensitive review context and additional metadata.';

COMMENT ON COLUMN admin_review_actions.action_metadata IS
'Stores additional non-sensitive information about each review action.';

COMMIT;

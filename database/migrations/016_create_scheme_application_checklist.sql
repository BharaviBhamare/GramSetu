
BEGIN;

-- ==========================================
-- MIGRATION 016: SCHEME APPLICATION CHECKLIST
-- ==========================================

-- TABLE 1: CHECKLIST TEMPLATES

CREATE TABLE scheme_application_checklists (
    checklist_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    scheme_id UUID NOT NULL,

    checklist_title VARCHAR(200) NOT NULL,
    checklist_description TEXT,

    checklist_version VARCHAR(30) NOT NULL DEFAULT '1.0',

    checklist_status VARCHAR(20) NOT NULL DEFAULT 'active',

    effective_from DATE,
    effective_until DATE,

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_application_checklist_scheme
        FOREIGN KEY (scheme_id)
        REFERENCES schemes(scheme_id)
        ON DELETE RESTRICT,

    CONSTRAINT uq_scheme_checklist_version
        UNIQUE (scheme_id, checklist_version),

    CONSTRAINT chk_application_checklist_status
        CHECK (
            checklist_status IN (
                'active',
                'inactive',
                'under_review'
            )
        ),

    CONSTRAINT chk_application_checklist_dates
        CHECK (
            effective_until IS NULL
            OR effective_from IS NULL
            OR effective_until >= effective_from
        )
);

-- ==========================================
-- TABLE 2: CHECKLIST ITEMS
-- ==========================================

CREATE TABLE scheme_application_checklist_items (
    checklist_item_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    checklist_id UUID NOT NULL,

    item_title VARCHAR(200) NOT NULL,
    item_description TEXT,

    item_type VARCHAR(30) NOT NULL DEFAULT 'other',

    is_mandatory BOOLEAN NOT NULL DEFAULT TRUE,

    display_order INTEGER NOT NULL,

    estimated_days INTEGER,

    related_document_requirement_id UUID,

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_checklist_item_checklist
        FOREIGN KEY (checklist_id)
        REFERENCES scheme_application_checklists(checklist_id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_checklist_item_document_requirement
        FOREIGN KEY (related_document_requirement_id)
        REFERENCES scheme_document_requirements(requirement_id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_checklist_item_type
        CHECK (
            item_type IN (
                'registration',
                'document',
                'verification',
                'application',
                'payment',
                'follow_up',
                'other'
            )
        ),

    CONSTRAINT chk_checklist_item_order
        CHECK (display_order > 0),

    CONSTRAINT chk_checklist_item_estimated_days
        CHECK (
            estimated_days IS NULL
            OR estimated_days >= 0
        ),

    CONSTRAINT uq_checklist_item_order
        UNIQUE (checklist_id, display_order)
);

-- ==========================================
-- TABLE 3: APPLICATION CHECKLIST PROGRESS
-- ==========================================

CREATE TABLE application_checklist_progress (
    progress_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    application_id UUID NOT NULL,
    checklist_item_id UUID NOT NULL,

    item_status VARCHAR(25) NOT NULL DEFAULT 'pending',

    started_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,

    completed_by UUID,

    completion_notes TEXT,

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_checklist_progress_application
        FOREIGN KEY (application_id)
        REFERENCES application_records(id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_checklist_progress_item
        FOREIGN KEY (checklist_item_id)
        REFERENCES scheme_application_checklist_items(checklist_item_id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_checklist_progress_completed_by
        FOREIGN KEY (completed_by)
        REFERENCES users(user_id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_checklist_progress_status
        CHECK (
            item_status IN (
                'pending',
                'in_progress',
                'completed',
                'skipped',
                'blocked'
            )
        ),

    CONSTRAINT chk_checklist_progress_dates
        CHECK (
            (started_at IS NULL OR started_at >= created_at)
            AND
            (completed_at IS NULL OR completed_at >= created_at)
            AND
            (
                completed_at IS NULL
                OR started_at IS NULL
                OR completed_at >= started_at
            )
        ),

    CONSTRAINT chk_checklist_progress_completion
        CHECK (
            item_status <> 'completed'
            OR completed_at IS NOT NULL
        ),

    CONSTRAINT uq_application_checklist_item
        UNIQUE (application_id, checklist_item_id)
);

-- ==========================================
-- INDEXES: CHECKLIST TEMPLATES
-- ==========================================

CREATE INDEX idx_application_checklists_scheme
ON scheme_application_checklists(scheme_id);

CREATE INDEX idx_application_checklists_status
ON scheme_application_checklists(checklist_status);

-- ==========================================
-- INDEXES: CHECKLIST ITEMS
-- ==========================================

CREATE INDEX idx_checklist_items_checklist
ON scheme_application_checklist_items(checklist_id);

CREATE INDEX idx_checklist_items_type
ON scheme_application_checklist_items(item_type);

CREATE INDEX idx_checklist_items_document_requirement
ON scheme_application_checklist_items(related_document_requirement_id);

-- ==========================================
-- INDEXES: APPLICATION PROGRESS
-- ==========================================

CREATE INDEX idx_checklist_progress_application
ON application_checklist_progress(application_id);

CREATE INDEX idx_checklist_progress_item
ON application_checklist_progress(checklist_item_id);

CREATE INDEX idx_checklist_progress_status
ON application_checklist_progress(item_status);

CREATE INDEX idx_checklist_progress_completed_by
ON application_checklist_progress(completed_by);

-- ==========================================
-- COMMENTS
-- ==========================================

COMMENT ON TABLE scheme_application_checklists IS
'Stores versioned application checklist templates for government schemes.';

COMMENT ON TABLE scheme_application_checklist_items IS
'Stores individual steps required to complete a scheme application.';

COMMENT ON TABLE application_checklist_progress IS
'Tracks citizen progress against individual application checklist items.';

COMMENT ON COLUMN application_checklist_progress.item_status IS
'Tracks whether an application checklist step is pending, in progress, completed, skipped or blocked.';

COMMIT;

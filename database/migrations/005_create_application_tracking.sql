
BEGIN;

-- TABLE 14: Application Records
CREATE TABLE IF NOT EXISTS application_records (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    application_reference VARCHAR(50) NOT NULL UNIQUE,

    user_id UUID NOT NULL,
    scheme_id UUID NOT NULL,

    application_status VARCHAR(40) NOT NULL DEFAULT 'draft',

    submitted_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_application_user
        FOREIGN KEY (user_id)
        REFERENCES users(user_id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_application_scheme
        FOREIGN KEY (scheme_id)
        REFERENCES schemes(scheme_id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_application_status
        CHECK (application_status IN (
            'draft',
            'submitted',
            'under_review',
            'documents_required',
            'approved',
            'rejected',
            'withdrawn',
            'completed'
        )),

    CONSTRAINT chk_application_submission
        CHECK (
            (application_status = 'draft' AND submitted_at IS NULL)
            OR
            (application_status <> 'draft' AND submitted_at IS NOT NULL)
        )
);


-- TABLE 15: Application Status History
CREATE TABLE IF NOT EXISTS application_status_history (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    application_id UUID NOT NULL,

    previous_status VARCHAR(40),
    new_status VARCHAR(40) NOT NULL,

    change_reason TEXT,

    changed_by UUID,

    changed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_history_application
        FOREIGN KEY (application_id)
        REFERENCES application_records(id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_history_user
        FOREIGN KEY (changed_by)
        REFERENCES users(user_id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_history_new_status
        CHECK (new_status IN (
            'draft',
            'submitted',
            'under_review',
            'documents_required',
            'approved',
            'rejected',
            'withdrawn',
            'completed'
        )),

    CONSTRAINT chk_history_previous_status
        CHECK (
            previous_status IS NULL
            OR previous_status IN (
                'draft',
                'submitted',
                'under_review',
                'documents_required',
                'approved',
                'rejected',
                'withdrawn',
                'completed'
            )
        ),

    CONSTRAINT chk_history_status_change
        CHECK (
            previous_status IS NULL
            OR previous_status <> new_status
        )
);


-- Performance indexes
CREATE INDEX IF NOT EXISTS idx_application_user
    ON application_records(user_id);

CREATE INDEX IF NOT EXISTS idx_application_scheme
    ON application_records(scheme_id);

CREATE INDEX IF NOT EXISTS idx_application_status
    ON application_records(application_status);

CREATE INDEX IF NOT EXISTS idx_application_history
    ON application_status_history(application_id);

CREATE INDEX IF NOT EXISTS idx_application_history_date
    ON application_status_history(changed_at DESC);

COMMIT;

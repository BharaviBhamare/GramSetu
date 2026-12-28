
BEGIN;

-- ==========================================
-- MIGRATION 015: DOCUMENT REQUIREMENTS
-- ==========================================

-- TABLE 1: SCHEME DOCUMENT REQUIREMENTS

CREATE TABLE scheme_document_requirements (
    requirement_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    scheme_id UUID NOT NULL,

    document_type VARCHAR(100) NOT NULL,
    document_name VARCHAR(200) NOT NULL,
    description TEXT,

    is_mandatory BOOLEAN NOT NULL DEFAULT TRUE,

    accepted_formats JSONB NOT NULL DEFAULT '["pdf","jpg","jpeg","png"]'::jsonb,

    max_file_size_mb INTEGER NOT NULL DEFAULT 10,

    verification_required BOOLEAN NOT NULL DEFAULT TRUE,

    requirement_status VARCHAR(20) NOT NULL DEFAULT 'active',

    effective_from DATE,
    effective_until DATE,

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_document_requirement_scheme
        FOREIGN KEY (scheme_id)
        REFERENCES schemes(scheme_id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_document_requirement_size
        CHECK (max_file_size_mb > 0),

    CONSTRAINT chk_document_requirement_status
        CHECK (
            requirement_status IN (
                'active',
                'inactive',
                'under_review'
            )
        ),

    CONSTRAINT chk_document_requirement_dates
        CHECK (
            effective_until IS NULL
            OR effective_from IS NULL
            OR effective_until >= effective_from
        ),

    CONSTRAINT chk_document_requirement_formats
        CHECK (
            jsonb_typeof(accepted_formats) = 'array'
            AND jsonb_array_length(accepted_formats) > 0
        )
);

-- ==========================================
-- TABLE 2: USER DOCUMENT SUBMISSIONS
-- ==========================================

CREATE TABLE user_document_submissions (
    submission_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    user_id UUID NOT NULL,
    requirement_id UUID NOT NULL,
    document_id UUID NOT NULL,

    submission_status VARCHAR(30) NOT NULL DEFAULT 'submitted',

    submitted_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    reviewed_by UUID,
    reviewed_at TIMESTAMPTZ,

    rejection_reason TEXT,
    review_notes TEXT,

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_document_submission_user
        FOREIGN KEY (user_id)
        REFERENCES users(user_id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_document_submission_requirement
        FOREIGN KEY (requirement_id)
        REFERENCES scheme_document_requirements(requirement_id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_document_submission_document
        FOREIGN KEY (document_id)
        REFERENCES user_documents(document_id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_document_submission_reviewer
        FOREIGN KEY (reviewed_by)
        REFERENCES users(user_id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_document_submission_status
        CHECK (
            submission_status IN (
                'submitted',
                'under_review',
                'verified',
                'rejected',
                'resubmission_required'
            )
        ),

    CONSTRAINT chk_document_submission_review
        CHECK (
            reviewed_at IS NULL
            OR reviewed_at >= submitted_at
        ),

    CONSTRAINT chk_document_submission_reviewer
        CHECK (
            reviewed_at IS NULL
            OR reviewed_by IS NOT NULL
        )
);

-- ==========================================
-- INDEXES: REQUIREMENTS
-- ==========================================

CREATE INDEX idx_scheme_document_requirements_scheme
ON scheme_document_requirements(scheme_id);

CREATE INDEX idx_scheme_document_requirements_type
ON scheme_document_requirements(document_type);

CREATE INDEX idx_scheme_document_requirements_status
ON scheme_document_requirements(requirement_status);

-- ==========================================
-- INDEXES: SUBMISSIONS
-- ==========================================

CREATE INDEX idx_user_document_submissions_user
ON user_document_submissions(user_id);

CREATE INDEX idx_user_document_submissions_requirement
ON user_document_submissions(requirement_id);

CREATE INDEX idx_user_document_submissions_document
ON user_document_submissions(document_id);

CREATE INDEX idx_user_document_submissions_status
ON user_document_submissions(submission_status);

CREATE INDEX idx_user_document_submissions_reviewer
ON user_document_submissions(reviewed_by);

CREATE INDEX idx_user_document_submissions_date
ON user_document_submissions(submitted_at DESC);

-- ==========================================
-- COMMENTS
-- ==========================================

COMMENT ON TABLE scheme_document_requirements IS
'Stores scheme-wise mandatory and optional document requirements.';

COMMENT ON TABLE user_document_submissions IS
'Tracks documents submitted by citizens against scheme requirements.';

COMMENT ON COLUMN user_document_submissions.document_id IS
'References the private document record. Actual files remain in private storage.';

COMMENT ON COLUMN scheme_document_requirements.accepted_formats IS
'Stores the allowed document file formats as a JSON array.';

COMMIT;

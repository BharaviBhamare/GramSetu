
BEGIN;

-- ==========================================
-- MIGRATION 011: SCHEME RECOMMENDATIONS
-- ==========================================

-- TABLE 1: SCHEME RECOMMENDATIONS

CREATE TABLE scheme_recommendations (
    recommendation_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    user_id UUID NOT NULL,
    scheme_id UUID NOT NULL,
    eligibility_check_id UUID,

    recommendation_score NUMERIC NOT NULL,
    recommendation_reason TEXT NOT NULL,

    recommendation_source VARCHAR(50) NOT NULL DEFAULT 'hybrid',

    recommendation_status VARCHAR(50) NOT NULL DEFAULT 'recommended',

    model_version VARCHAR(100),
    rules_version VARCHAR(100),

    generated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    viewed_at TIMESTAMPTZ,
    responded_at TIMESTAMPTZ,
    expires_at TIMESTAMPTZ,

    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,

    CONSTRAINT fk_recommendation_user
        FOREIGN KEY (user_id)
        REFERENCES users(user_id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_recommendation_scheme
        FOREIGN KEY (scheme_id)
        REFERENCES schemes(scheme_id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_recommendation_eligibility
        FOREIGN KEY (eligibility_check_id)
        REFERENCES eligibility_checks(eligibility_check_id)
        ON DELETE RESTRICT,



    CONSTRAINT chk_recommendation_dates
        CHECK (
            (viewed_at IS NULL OR viewed_at >= generated_at)
            AND
            (responded_at IS NULL OR responded_at >= generated_at)
            AND
            (expires_at IS NULL OR expires_at >= generated_at)
        ),

    CONSTRAINT chk_recommendation_metadata
        CHECK (jsonb_typeof(metadata) = 'object')
);

-- TABLE 2: RECOMMENDATION FEEDBACK

CREATE TABLE scheme_recommendation_feedback (
    feedback_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    recommendation_id UUID NOT NULL,
    user_id UUID NOT NULL,

    feedback_type VARCHAR(50) NOT NULL,
    feedback_comment TEXT,

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_recommendation_feedback_recommendation
        FOREIGN KEY (recommendation_id)
        REFERENCES scheme_recommendations(recommendation_id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_recommendation_feedback_user
        FOREIGN KEY (user_id)
        REFERENCES users(user_id)
        ON DELETE RESTRICT
);

-- INDEXES

CREATE INDEX idx_recommendations_user
ON scheme_recommendations(user_id);

CREATE INDEX idx_recommendations_scheme
ON scheme_recommendations(scheme_id);

CREATE INDEX idx_recommendations_eligibility
ON scheme_recommendations(eligibility_check_id);

CREATE INDEX idx_recommendations_status
ON scheme_recommendations(recommendation_status);

CREATE INDEX idx_recommendations_generated
ON scheme_recommendations(generated_at DESC);

CREATE INDEX idx_recommendation_feedback_recommendation
ON scheme_recommendation_feedback(recommendation_id);

CREATE INDEX idx_recommendation_feedback_user
ON scheme_recommendation_feedback(user_id);

CREATE INDEX idx_recommendation_feedback_date
ON scheme_recommendation_feedback(created_at DESC);

-- COMMENTS

COMMENT ON TABLE scheme_recommendations IS
'Stores personalized government scheme recommendations for citizens.';

COMMENT ON TABLE scheme_recommendation_feedback IS
'Stores citizen feedback on generated scheme recommendations.';

COMMIT;

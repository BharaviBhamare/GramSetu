
-- ============================================
-- GRAMSETU DATABASE
-- Migration 003: Eligibility & Benefit Convergence
-- PostgreSQL
-- ============================================

-- 1. ELIGIBILITY CHECKS
CREATE TABLE eligibility_checks (
    eligibility_check_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    user_id UUID NOT NULL
        REFERENCES users(user_id) ON DELETE RESTRICT,

    scheme_id UUID NOT NULL
        REFERENCES schemes(scheme_id) ON DELETE RESTRICT,

    result_status VARCHAR(40) NOT NULL
        CHECK (result_status IN (
            'potentially_eligible',
            'not_eligible',
            'more_information_required',
            'manual_verification_required'
        )),

    matched_rules JSONB NOT NULL DEFAULT '[]'::jsonb,
    failed_rules JSONB NOT NULL DEFAULT '[]'::jsonb,
    missing_information JSONB NOT NULL DEFAULT '[]'::jsonb,

    explanation TEXT,

    engine_version VARCHAR(50) NOT NULL,
    rule_version INTEGER NOT NULL CHECK (rule_version > 0),

    checked_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT eligibility_matched_rules_array
        CHECK (jsonb_typeof(matched_rules) = 'array'),

    CONSTRAINT eligibility_failed_rules_array
        CHECK (jsonb_typeof(failed_rules) = 'array'),

    CONSTRAINT eligibility_missing_info_array
        CHECK (jsonb_typeof(missing_information) = 'array')
);


-- 2. BENEFIT RELATIONSHIPS
CREATE TABLE benefit_relationships (
    relationship_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    source_scheme_id UUID NOT NULL
        REFERENCES schemes(scheme_id) ON DELETE RESTRICT,

    target_scheme_id UUID NOT NULL
        REFERENCES schemes(scheme_id) ON DELETE RESTRICT,

    relationship_type VARCHAR(30) NOT NULL
        CHECK (relationship_type IN (
            'compatible',
            'conditional',
            'overlapping',
            'prohibited',
            'unknown'
        )),

    explanation TEXT,

    conditions JSONB NOT NULL DEFAULT '{}'::jsonb,

    verification_status VARCHAR(30) NOT NULL DEFAULT 'pending'
        CHECK (verification_status IN (
            'pending',
            'verified',
            'rejected',
            'expired'
        )),

    effective_from DATE,
    effective_until DATE,

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT different_schemes_required
        CHECK (source_scheme_id <> target_scheme_id),

    CONSTRAINT unique_scheme_relationship
        UNIQUE (source_scheme_id, target_scheme_id),

    CONSTRAINT valid_relationship_dates CHECK (
        effective_until IS NULL
        OR effective_from IS NULL
        OR effective_until >= effective_from
    ),

    CONSTRAINT conditions_must_be_object
        CHECK (jsonb_typeof(conditions) = 'object')
);


-- 3. BENEFIT RELATIONSHIP SOURCES
CREATE TABLE benefit_relationship_sources (
    relationship_source_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    relationship_id UUID NOT NULL
        REFERENCES benefit_relationships(relationship_id)
        ON DELETE CASCADE,

    source_id UUID NOT NULL
        REFERENCES scheme_sources(source_id)
        ON DELETE RESTRICT,

    evidence_notes TEXT,

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT unique_relationship_source
        UNIQUE (relationship_id, source_id)
);


-- 4. PERFORMANCE INDEXES

CREATE INDEX idx_eligibility_user
ON eligibility_checks(user_id);

CREATE INDEX idx_eligibility_scheme
ON eligibility_checks(scheme_id);

CREATE INDEX idx_eligibility_status
ON eligibility_checks(result_status);

CREATE INDEX idx_eligibility_checked_at
ON eligibility_checks(checked_at DESC);

CREATE INDEX idx_benefit_source_scheme
ON benefit_relationships(source_scheme_id);

CREATE INDEX idx_benefit_target_scheme
ON benefit_relationships(target_scheme_id);

CREATE INDEX idx_benefit_relationship_type
ON benefit_relationships(relationship_type);

CREATE INDEX idx_benefit_verification
ON benefit_relationships(verification_status);

CREATE INDEX idx_benefit_sources_relationship
ON benefit_relationship_sources(relationship_id);


-- ============================================
-- GRAMSETU DATABASE
-- Migration 002: Government Scheme Management
-- PostgreSQL
-- ============================================

-- 1. GOVERNMENT DEPARTMENTS
CREATE TABLE government_departments (
    department_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    department_name VARCHAR(200) NOT NULL,
    department_level VARCHAR(30) NOT NULL
        CHECK (department_level IN ('central', 'state', 'district', 'local')),

    state VARCHAR(100),
    description TEXT,

    is_active BOOLEAN NOT NULL DEFAULT TRUE,

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT uq_department_name_level
        UNIQUE (department_name, department_level, state)
);


-- 2. GOVERNMENT SCHEMES
CREATE TABLE schemes (
    scheme_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    scheme_code VARCHAR(100) UNIQUE,
    scheme_name VARCHAR(250) NOT NULL,
    description TEXT NOT NULL,

    department_id UUID
        REFERENCES government_departments(department_id)
        ON DELETE RESTRICT,

    government_level VARCHAR(30) NOT NULL
        CHECK (government_level IN ('central', 'state', 'district', 'local')),

    state VARCHAR(100),

    scheme_category VARCHAR(100),
    benefit_type VARCHAR(100),
    benefit_amount NUMERIC(14,2)
        CHECK (benefit_amount IS NULL OR benefit_amount >= 0),

    benefit_frequency VARCHAR(30)
        CHECK (benefit_frequency IN
        ('one_time', 'monthly', 'quarterly', 'yearly', 'other')),

    application_url TEXT,

    application_start_date DATE,
    application_end_date DATE,

    scheme_status VARCHAR(30) NOT NULL DEFAULT 'under_verification'
        CHECK (scheme_status IN
        ('active', 'inactive', 'closed', 'under_verification')),

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT valid_application_dates CHECK (
        application_end_date IS NULL
        OR application_start_date IS NULL
        OR application_end_date >= application_start_date
    )
);


-- 3. OFFICIAL SCHEME SOURCES
CREATE TABLE scheme_sources (
    source_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    scheme_id UUID NOT NULL
        REFERENCES schemes(scheme_id)
        ON DELETE CASCADE,

    source_title VARCHAR(250) NOT NULL,
    source_url TEXT NOT NULL,

    source_type VARCHAR(30) NOT NULL
        CHECK (source_type IN
        ('government_portal', 'official_document',
         'government_notification', 'other')),

    verification_status VARCHAR(30) NOT NULL DEFAULT 'pending'
        CHECK (verification_status IN
        ('pending', 'verified', 'rejected', 'expired')),

    verified_by UUID REFERENCES users(user_id) ON DELETE SET NULL,
    verified_at TIMESTAMPTZ,
    last_checked_at TIMESTAMPTZ,

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT verified_source_requires_reviewer CHECK (
        verification_status <> 'verified'
        OR (verified_by IS NOT NULL AND verified_at IS NOT NULL)
    )
);


-- 4. SCHEME ELIGIBILITY RULES
CREATE TABLE scheme_rules (
    rule_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    scheme_id UUID NOT NULL
        REFERENCES schemes(scheme_id)
        ON DELETE CASCADE,

    source_id UUID
        REFERENCES scheme_sources(source_id)
        ON DELETE RESTRICT,

    rule_name VARCHAR(200) NOT NULL,
    rule_description TEXT,

    rule_type VARCHAR(50) NOT NULL
        CHECK (rule_type IN
        ('age', 'income', 'occupation', 'land_ownership',
         'residence', 'category', 'family', 'other')),

    conditions JSONB NOT NULL DEFAULT '{}'::jsonb,

    rule_version INTEGER NOT NULL DEFAULT 1
        CHECK (rule_version > 0),

    verification_status VARCHAR(30) NOT NULL DEFAULT 'pending'
        CHECK (verification_status IN
        ('pending', 'verified', 'rejected')),

    effective_from DATE,
    effective_until DATE,

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT valid_rule_dates CHECK (
        effective_until IS NULL
        OR effective_from IS NULL
        OR effective_until >= effective_from
    )
);


-- 5. INDEXES FOR PERFORMANCE

CREATE INDEX idx_schemes_department
ON schemes(department_id);

CREATE INDEX idx_schemes_status
ON schemes(scheme_status);

CREATE INDEX idx_schemes_category
ON schemes(scheme_category);

CREATE INDEX idx_schemes_level_state
ON schemes(government_level, state);

CREATE INDEX idx_scheme_sources_scheme
ON scheme_sources(scheme_id);

CREATE INDEX idx_scheme_sources_verification
ON scheme_sources(verification_status);

CREATE INDEX idx_scheme_rules_scheme
ON scheme_rules(scheme_id);

CREATE INDEX idx_scheme_rules_conditions
ON scheme_rules USING GIN(conditions);

CREATE INDEX idx_scheme_rules_verification
ON scheme_rules(verification_status);

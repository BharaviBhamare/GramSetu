
-- ============================================
-- GRAMSETU DATABASE
-- Migration 001: Core User and Family Tables
-- PostgreSQL
-- ============================================

-- 1. USERS TABLE
CREATE TABLE users (
    user_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    email VARCHAR(255) UNIQUE,
    mobile_number VARCHAR(20) UNIQUE,

    role VARCHAR(30) NOT NULL DEFAULT 'citizen'
        CHECK (role IN ('citizen', 'admin', 'officer')),

    preferred_language VARCHAR(10) NOT NULL DEFAULT 'mr',

    account_status VARCHAR(20) NOT NULL DEFAULT 'active'
        CHECK (account_status IN ('active', 'inactive', 'suspended')),

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT users_contact_required
        CHECK (email IS NOT NULL OR mobile_number IS NOT NULL)
);


-- 2. CITIZEN PROFILES TABLE
CREATE TABLE citizen_profiles (
    profile_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    user_id UUID NOT NULL UNIQUE
        REFERENCES users(user_id) ON DELETE CASCADE,

    full_name VARCHAR(150) NOT NULL,
    date_of_birth DATE,

    gender VARCHAR(20)
        CHECK (gender IN ('male', 'female', 'other', 'prefer_not_to_say')),

    state VARCHAR(100),
    district VARCHAR(100),
    taluka VARCHAR(100),
    village VARCHAR(100),
    pincode VARCHAR(10),

    occupation VARCHAR(100),
    annual_income NUMERIC(12,2)
        CHECK (annual_income IS NULL OR annual_income >= 0),

    social_category VARCHAR(30),
    is_farmer BOOLEAN NOT NULL DEFAULT FALSE,

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);


-- 3. FAMILY MEMBERS TABLE
CREATE TABLE family_members (
    family_member_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    profile_id UUID NOT NULL
        REFERENCES citizen_profiles(profile_id) ON DELETE CASCADE,

    full_name VARCHAR(150) NOT NULL,

    relationship VARCHAR(50) NOT NULL,
    date_of_birth DATE,

    gender VARCHAR(20)
        CHECK (gender IN ('male', 'female', 'other', 'prefer_not_to_say')),

    occupation VARCHAR(100),

    annual_income NUMERIC(12,2)
        CHECK (annual_income IS NULL OR annual_income >= 0),

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);


-- 4. INDEXES
CREATE INDEX idx_users_role
ON users(role);

CREATE INDEX idx_users_account_status
ON users(account_status);

CREATE INDEX idx_profiles_location
ON citizen_profiles(state, district, taluka);

CREATE INDEX idx_family_members_profile
ON family_members(profile_id);

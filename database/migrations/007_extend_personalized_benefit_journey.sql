
-- ============================================================
-- GramSetu
-- Migration 007: Extend Personalized Benefit Journey
-- Purpose: AI-powered personalized benefit action planner
-- Database: PostgreSQL
-- ============================================================

BEGIN;

-- ------------------------------------------------------------
-- 1. Extend benefit_journeys
-- ------------------------------------------------------------

ALTER TABLE benefit_journeys
ADD COLUMN IF NOT EXISTS eligibility_check_id UUID,
ADD COLUMN IF NOT EXISTS personalization_context JSONB
    NOT NULL DEFAULT '{}'::jsonb,
ADD COLUMN IF NOT EXISTS last_activity_at TIMESTAMPTZ
    NOT NULL DEFAULT NOW(),
ADD COLUMN IF NOT EXISTS generation_version VARCHAR(50);

-- Link journey with its eligibility check
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM pg_constraint
        WHERE conname = 'fk_journey_eligibility_check'
          AND conrelid = 'benefit_journeys'::regclass
    ) THEN
        ALTER TABLE benefit_journeys
        ADD CONSTRAINT fk_journey_eligibility_check
        FOREIGN KEY (eligibility_check_id)
        REFERENCES eligibility_checks(eligibility_check_id)
        ON DELETE RESTRICT;
    END IF;
END $$;

-- Personalization context must be a JSON object
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM pg_constraint
        WHERE conname = 'chk_journey_personalization_context'
          AND conrelid = 'benefit_journeys'::regclass
    ) THEN
        ALTER TABLE benefit_journeys
        ADD CONSTRAINT chk_journey_personalization_context
        CHECK (
            jsonb_typeof(personalization_context) = 'object'
        );
    END IF;
END $$;


-- ------------------------------------------------------------
-- 2. Extend journey_tasks
-- ------------------------------------------------------------

ALTER TABLE journey_tasks
ADD COLUMN IF NOT EXISTS task_source VARCHAR(30)
    NOT NULL DEFAULT 'manual',
ADD COLUMN IF NOT EXISTS is_mandatory BOOLEAN
    NOT NULL DEFAULT TRUE,
ADD COLUMN IF NOT EXISTS task_instructions TEXT,
ADD COLUMN IF NOT EXISTS required_document_type VARCHAR(100),
ADD COLUMN IF NOT EXISTS completion_notes TEXT,
ADD COLUMN IF NOT EXISTS completed_by UUID,
ADD COLUMN IF NOT EXISTS task_metadata JSONB
    NOT NULL DEFAULT '{}'::jsonb;

-- Link completed task to the user who completed it
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM pg_constraint
        WHERE conname = 'fk_journey_task_completed_by'
          AND conrelid = 'journey_tasks'::regclass
    ) THEN
        ALTER TABLE journey_tasks
        ADD CONSTRAINT fk_journey_task_completed_by
        FOREIGN KEY (completed_by)
        REFERENCES users(user_id)
        ON DELETE RESTRICT;
    END IF;
END $$;

-- Validate how the task was generated
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM pg_constraint
        WHERE conname = 'chk_journey_task_source'
          AND conrelid = 'journey_tasks'::regclass
    ) THEN
        ALTER TABLE journey_tasks
        ADD CONSTRAINT chk_journey_task_source
        CHECK (
            task_source IN (
                'ai_generated',
                'rule_based',
                'manual'
            )
        );
    END IF;
END $$;

-- Task metadata must be a JSON object
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM pg_constraint
        WHERE conname = 'chk_journey_task_metadata'
          AND conrelid = 'journey_tasks'::regclass
    ) THEN
        ALTER TABLE journey_tasks
        ADD CONSTRAINT chk_journey_task_metadata
        CHECK (
            jsonb_typeof(task_metadata) = 'object'
        );
    END IF;
END $$;


-- ------------------------------------------------------------
-- 3. Add missing foreign-key indexes from database audit
-- ------------------------------------------------------------

CREATE INDEX IF NOT EXISTS
idx_application_status_history_changed_by
ON application_status_history(changed_by);

CREATE INDEX IF NOT EXISTS
idx_benefit_relationship_sources_source_id
ON benefit_relationship_sources(source_id);

CREATE INDEX IF NOT EXISTS
idx_scheme_rules_source_id
ON scheme_rules(source_id);

CREATE INDEX IF NOT EXISTS
idx_scheme_sources_verified_by
ON scheme_sources(verified_by);


-- ------------------------------------------------------------
-- 4. Add indexes for new journey features
-- ------------------------------------------------------------

CREATE INDEX IF NOT EXISTS
idx_benefit_journeys_eligibility_check_id
ON benefit_journeys(eligibility_check_id);

CREATE INDEX IF NOT EXISTS
idx_journey_tasks_completed_by
ON journey_tasks(completed_by);

CREATE INDEX IF NOT EXISTS
idx_journey_tasks_task_source
ON journey_tasks(task_source);


-- ------------------------------------------------------------
-- 5. Migration completed
-- ------------------------------------------------------------

COMMIT;

-- ============================================================
-- END OF MIGRATION 007
-- ============================================================


BEGIN;

-- ==========================================
-- TABLE 16: BENEFIT JOURNEYS
-- ==========================================

CREATE TABLE benefit_journeys (
    journey_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    user_id UUID NOT NULL,
    scheme_id UUID NOT NULL,
    application_id UUID,

    journey_title VARCHAR(200) NOT NULL,

    journey_status VARCHAR(30) NOT NULL DEFAULT 'active',

    started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    completed_at TIMESTAMPTZ,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_journey_user
        FOREIGN KEY (user_id)
        REFERENCES users(user_id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_journey_scheme
        FOREIGN KEY (scheme_id)
        REFERENCES schemes(scheme_id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_journey_application
        FOREIGN KEY (application_id)
        REFERENCES application_records(id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_journey_status
        CHECK (
            journey_status IN (
                'active',
                'on_hold',
                'completed',
                'cancelled'
            )
        ),

    CONSTRAINT chk_journey_completion
        CHECK (
            (journey_status = 'completed' AND completed_at IS NOT NULL)
            OR
            (journey_status <> 'completed' AND completed_at IS NULL)
        )
);


-- ==========================================
-- TABLE 17: JOURNEY TASKS
-- ==========================================

CREATE TABLE journey_tasks (
    task_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    journey_id UUID NOT NULL,

    task_title VARCHAR(200) NOT NULL,
    task_description TEXT,

    task_type VARCHAR(40) NOT NULL DEFAULT 'other',

    task_status VARCHAR(30) NOT NULL DEFAULT 'pending',

    priority VARCHAR(20) NOT NULL DEFAULT 'medium',

    assigned_to UUID,

    due_date DATE,
    completed_at TIMESTAMPTZ,

    sort_order INTEGER NOT NULL DEFAULT 1,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_task_journey
        FOREIGN KEY (journey_id)
        REFERENCES benefit_journeys(journey_id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_task_assigned_user
        FOREIGN KEY (assigned_to)
        REFERENCES users(user_id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_task_type
        CHECK (
            task_type IN (
                'document_preparation',
                'application',
                'verification',
                'follow_up',
                'other'
            )
        ),

    CONSTRAINT chk_task_status
        CHECK (
            task_status IN (
                'pending',
                'in_progress',
                'completed',
                'skipped',
                'blocked'
            )
        ),

    CONSTRAINT chk_task_priority
        CHECK (
            priority IN (
                'low',
                'medium',
                'high',
                'urgent'
            )
        ),

    CONSTRAINT chk_task_completion
        CHECK (
            (task_status = 'completed' AND completed_at IS NOT NULL)
            OR
            (task_status <> 'completed' AND completed_at IS NULL)
        ),

    CONSTRAINT chk_task_sort_order
        CHECK (sort_order > 0),

    CONSTRAINT uq_journey_task_order
        UNIQUE (journey_id, sort_order)
);


-- ==========================================
-- PERFORMANCE INDEXES
-- ==========================================

CREATE INDEX idx_journey_user
    ON benefit_journeys(user_id);

CREATE INDEX idx_journey_scheme
    ON benefit_journeys(scheme_id);

CREATE INDEX idx_journey_application
    ON benefit_journeys(application_id);

CREATE INDEX idx_journey_status
    ON benefit_journeys(journey_status);

CREATE INDEX idx_tasks_journey
    ON journey_tasks(journey_id);

CREATE INDEX idx_tasks_status
    ON journey_tasks(task_status);

CREATE INDEX idx_tasks_due_date
    ON journey_tasks(due_date);

CREATE INDEX idx_tasks_assigned_user
    ON journey_tasks(assigned_to);

COMMIT;

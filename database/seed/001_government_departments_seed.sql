
-- ==========================================
-- GRAMSETU: GOVERNMENT DEPARTMENTS SEED DATA
-- Migration: 001
-- Scope: Maharashtra State Departments
-- ==========================================

BEGIN;

INSERT INTO public.government_departments
(
    department_name,
    department_level,
    state,
    description,
    is_active
)
SELECT
    seed.department_name,
    'state',
    'Maharashtra',
    seed.description,
    TRUE
FROM (
    VALUES
    (
        'Agriculture Department',
        'Handles agriculture-related government programmes and farmer support.'
    ),
    (
        'Rural Development and Panchayat Raj Department',
        'Responsible for rural development and Panchayati Raj initiatives.'
    ),
    (
        'Women and Child Development Department',
        'Works on women empowerment and child development programmes.'
    ),
    (
        'Social Justice and Special Assistance Department',
        'Works on social justice and welfare initiatives for disadvantaged communities.'
    ),
    (
        'Tribal Development Department',
        'Responsible for tribal development and welfare initiatives.'
    ),
    (
        'Revenue and Forest Department',
        'Handles revenue administration and forest-related government matters.'
    )
) AS seed(department_name, description)
WHERE NOT EXISTS (
    SELECT 1
    FROM public.government_departments existing
    WHERE existing.department_name = seed.department_name
      AND existing.department_level = 'state'
      AND existing.state IS NOT DISTINCT FROM 'Maharashtra'
);

COMMIT;

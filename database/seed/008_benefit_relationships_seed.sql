
BEGIN;

-- ==========================================
-- 008: BENEFIT RELATIONSHIPS SEED
-- ==========================================

-- 1. PM-KISAN <-> LADKI BAHIN

INSERT INTO public.benefit_relationships
(
    source_scheme_id,
    target_scheme_id,
    relationship_type,
    explanation,
    conditions,
    verification_status
)
SELECT
    a.scheme_id,
    b.scheme_id,
    'unknown',
    'Benefit compatibility has not yet been verified using official government evidence.',
    '{"verification_required": true, "review_required": true}'::jsonb,
    'pending'
FROM public.schemes a
CROSS JOIN public.schemes b
WHERE a.scheme_code = 'IN-PM-KISAN'
  AND b.scheme_code = 'MH-LADKI-BAHIN'
  AND NOT EXISTS (
      SELECT 1
      FROM public.benefit_relationships r
      WHERE r.source_scheme_id = a.scheme_id
        AND r.target_scheme_id = b.scheme_id
  );


-- 2. PM-KISAN <-> LEK LADKI

INSERT INTO public.benefit_relationships
(
    source_scheme_id,
    target_scheme_id,
    relationship_type,
    explanation,
    conditions,
    verification_status
)
SELECT
    a.scheme_id,
    b.scheme_id,
    'unknown',
    'Benefit compatibility has not yet been verified using official government evidence.',
    '{"verification_required": true, "review_required": true}'::jsonb,
    'pending'
FROM public.schemes a
CROSS JOIN public.schemes b
WHERE a.scheme_code = 'IN-PM-KISAN'
  AND b.scheme_code = 'MH-LEK-LADKI'
  AND NOT EXISTS (
      SELECT 1
      FROM public.benefit_relationships r
      WHERE r.source_scheme_id = a.scheme_id
        AND r.target_scheme_id = b.scheme_id
  );


-- 3. LADKI BAHIN <-> LEK LADKI

INSERT INTO public.benefit_relationships
(
    source_scheme_id,
    target_scheme_id,
    relationship_type,
    explanation,
    conditions,
    verification_status
)
SELECT
    a.scheme_id,
    b.scheme_id,
    'unknown',
    'Benefit compatibility has not yet been verified using official government evidence.',
    '{"verification_required": true, "review_required": true}'::jsonb,
    'pending'
FROM public.schemes a
CROSS JOIN public.schemes b
WHERE a.scheme_code = 'MH-LADKI-BAHIN'
  AND b.scheme_code = 'MH-LEK-LADKI'
  AND NOT EXISTS (
      SELECT 1
      FROM public.benefit_relationships r
      WHERE r.source_scheme_id = a.scheme_id
        AND r.target_scheme_id = b.scheme_id
  );

COMMIT;

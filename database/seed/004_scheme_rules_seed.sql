
BEGIN;

-- ==========================================
-- 004: SCHEME ELIGIBILITY RULES SEED
-- ==========================================

-- 1. PM-KISAN

INSERT INTO public.scheme_rules
    (scheme_id, source_id, rule_name, rule_description,
     rule_type, conditions, rule_version, verification_status)

SELECT
    s.scheme_id,
    ss.source_id,
    'Farmer Eligibility',
    'Applicant must satisfy the official farmer eligibility conditions.',
    'occupation',
    '{"occupation": ["farmer"], "verification_required": true}'::jsonb,
    1,
    'pending'
FROM public.schemes s
LEFT JOIN public.scheme_sources ss
    ON ss.scheme_id = s.scheme_id
   AND ss.source_url = 'https://pmkisan.gov.in/'
WHERE s.scheme_code = 'IN-PM-KISAN'
AND NOT EXISTS (
    SELECT 1 FROM public.scheme_rules r
    WHERE r.scheme_id = s.scheme_id
      AND r.rule_name = 'Farmer Eligibility'
);

-- 2. Mukhyamantri Majhi Ladki Bahin Yojana

INSERT INTO public.scheme_rules
    (scheme_id, source_id, rule_name, rule_description,
     rule_type, conditions, rule_version, verification_status)

SELECT
    s.scheme_id,
    ss.source_id,
    'Applicant Residence',
    'Applicant must satisfy the official Maharashtra residence conditions.',
    'residence',
    '{"state": "Maharashtra", "verification_required": true}'::jsonb,
    1,
    'pending'
FROM public.schemes s
LEFT JOIN public.scheme_sources ss
    ON ss.scheme_id = s.scheme_id
   AND ss.source_url = 'https://ladakibahin.maharashtra.gov.in/'
WHERE s.scheme_code = 'MH-LADKI-BAHIN'
AND NOT EXISTS (
    SELECT 1 FROM public.scheme_rules r
    WHERE r.scheme_id = s.scheme_id
      AND r.rule_name = 'Applicant Residence'
);

-- 3. Lek Ladki Yojana

INSERT INTO public.scheme_rules
    (scheme_id, source_id, rule_name, rule_description,
     rule_type, conditions, rule_version, verification_status)

SELECT
    s.scheme_id,
    ss.source_id,
    'Girl Child Eligibility',
    'Applicant must satisfy the official girl child and family eligibility conditions.',
    'family',
    '{"beneficiary_type": "girl_child", "verification_required": true}'::jsonb,
    1,
    'pending'
FROM public.schemes s
LEFT JOIN public.scheme_sources ss
    ON ss.scheme_id = s.scheme_id
   AND ss.source_url = 'https://womenchild.maharashtra.gov.in/'
WHERE s.scheme_code = 'MH-LEK-LADKI'
AND NOT EXISTS (
    SELECT 1 FROM public.scheme_rules r
    WHERE r.scheme_id = s.scheme_id
      AND r.rule_name = 'Girl Child Eligibility'
);

COMMIT;

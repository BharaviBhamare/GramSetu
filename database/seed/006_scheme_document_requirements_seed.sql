
BEGIN;

-- ==========================================
-- 006: SCHEME DOCUMENT REQUIREMENTS SEED
-- ==========================================

-- 1. PM-KISAN

INSERT INTO public.scheme_document_requirements
    (scheme_id, document_type, document_name, description,
     is_mandatory, accepted_formats, max_file_size_mb,
     verification_required, requirement_status)

SELECT
    s.scheme_id,
    d.document_type,
    d.document_name,
    d.description,
    true,
    '["pdf", "jpg", "jpeg", "png"]'::jsonb,
    10,
    true,
    'under_review'
FROM public.schemes s
CROSS JOIN (VALUES
    ('identity', 'Identity Proof', 'Identity document for applicant verification.'),
    ('bank', 'Bank Account Proof', 'Bank account details for benefit processing.'),
    ('land', 'Land Ownership Record', 'Land ownership record, where applicable.')
) AS d(document_type, document_name, description)
WHERE s.scheme_code = 'IN-PM-KISAN'
AND NOT EXISTS (
    SELECT 1
    FROM public.scheme_document_requirements r
    WHERE r.scheme_id = s.scheme_id
      AND r.document_name = d.document_name
);


-- 2. LADKI BAHIN YOJANA

INSERT INTO public.scheme_document_requirements
    (scheme_id, document_type, document_name, description,
     is_mandatory, accepted_formats, max_file_size_mb,
     verification_required, requirement_status)

SELECT
    s.scheme_id,
    d.document_type,
    d.document_name,
    d.description,
    true,
    '["pdf", "jpg", "jpeg", "png"]'::jsonb,
    10,
    true,
    'under_review'
FROM public.schemes s
CROSS JOIN (VALUES
    ('identity', 'Identity Proof', 'Identity document for applicant verification.'),
    ('residence', 'Residence Proof', 'Residence proof for applicable state eligibility verification.'),
    ('bank', 'Bank Account Proof', 'Bank account details for benefit processing.'),
    ('income', 'Income Proof', 'Income-related document, if required under official rules.')
) AS d(document_type, document_name, description)
WHERE s.scheme_code = 'MH-LADKI-BAHIN'
AND NOT EXISTS (
    SELECT 1
    FROM public.scheme_document_requirements r
    WHERE r.scheme_id = s.scheme_id
      AND r.document_name = d.document_name
);


-- 3. LEK LADKI YOJANA

INSERT INTO public.scheme_document_requirements
    (scheme_id, document_type, document_name, description,
     is_mandatory, accepted_formats, max_file_size_mb,
     verification_required, requirement_status)

SELECT
    s.scheme_id,
    d.document_type,
    d.document_name,
    d.description,
    true,
    '["pdf", "jpg", "jpeg", "png"]'::jsonb,
    10,
    true,
    'under_review'
FROM public.schemes s
CROSS JOIN (VALUES
    ('birth', 'Birth Record', 'Birth record for beneficiary verification.'),
    ('identity', 'Identity Proof', 'Identity document for applicant or guardian verification.'),
    ('family', 'Family Information Proof', 'Applicable family information document.'),
    ('bank', 'Bank Account Proof', 'Applicable bank account details for benefit processing.')
) AS d(document_type, document_name, description)
WHERE s.scheme_code = 'MH-LEK-LADKI'
AND NOT EXISTS (
    SELECT 1
    FROM public.scheme_document_requirements r
    WHERE r.scheme_id = s.scheme_id
      AND r.document_name = d.document_name
);

COMMIT;

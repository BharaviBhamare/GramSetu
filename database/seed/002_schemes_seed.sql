
-- ==========================================
-- GRAMSETU: SCHEMES MASTER SEED DATA
-- Migration: 002
-- ==========================================

BEGIN;

INSERT INTO public.schemes
(
    scheme_code,
    scheme_name,
    description,
    department_id,
    government_level,
    state,
    benefit_amount,
    application_url,
    scheme_status
)
SELECT
    seed.scheme_code,
    seed.scheme_name,
    seed.description,
    dept.department_id,
    seed.government_level,
    seed.state,
    seed.benefit_amount,
    seed.application_url,
    'under_verification'
FROM (
    VALUES
    (
        'IN-PM-KISAN',
        'Pradhan Mantri Kisan Samman Nidhi (PM-KISAN)',
        'Central government income support scheme providing eligible landholding farmer families financial assistance of Rs. 6000 per year through Direct Benefit Transfer.',
        'Agriculture Department',
        'central',
        NULL::VARCHAR,
        6000::NUMERIC,
        'https://pmkisan.gov.in/'
    ),
    (
        'MH-LADKI-BAHIN',
        'Mukhyamantri Majhi Ladki Bahin Yojana',
        'Maharashtra government scheme providing eligible women financial assistance of Rs. 1500 per month through Direct Benefit Transfer.',
        'Women and Child Development Department',
        'state',
        'Maharashtra',
        1500::NUMERIC,
        'https://ladakibahin.maharashtra.gov.in/'
    ),
    (
        'MH-LEK-LADKI',
        'Lek Ladki Yojana',
        'Maharashtra government scheme providing phased financial assistance to eligible girl children, with total assistance of Rs. 101000 subject to scheme conditions.',
        'Women and Child Development Department',
        'state',
        'Maharashtra',
        101000::NUMERIC,
        'https://womenchild.maharashtra.gov.in/'
    )
) AS seed(
    scheme_code,
    scheme_name,
    description,
    department_name,
    government_level,
    state,
    benefit_amount,
    application_url
)
LEFT JOIN public.government_departments dept
    ON dept.department_name = seed.department_name
   AND dept.department_level = 'state'
   AND dept.state = 'Maharashtra'
WHERE NOT EXISTS (
    SELECT 1
    FROM public.schemes existing
    WHERE existing.scheme_code = seed.scheme_code
);

COMMIT;


BEGIN;

-- ==========================================
-- 003: OFFICIAL SCHEME SOURCES SEED
-- ==========================================

-- 1. PM-KISAN
INSERT INTO public.scheme_sources
    (scheme_id, source_title, source_url, source_type)
SELECT
    s.scheme_id,
    'Official PM-KISAN Government Portal',
    'https://pmkisan.gov.in/',
    'government_portal'
FROM public.schemes s
WHERE s.scheme_code = 'IN-PM-KISAN'
AND NOT EXISTS (
    SELECT 1
    FROM public.scheme_sources ss
    WHERE ss.scheme_id = s.scheme_id
      AND ss.source_url = 'https://pmkisan.gov.in/'
);

-- 2. Mukhyamantri Majhi Ladki Bahin Yojana
INSERT INTO public.scheme_sources
    (scheme_id, source_title, source_url, source_type)
SELECT
    s.scheme_id,
    'Official Ladki Bahin Government Portal',
    'https://ladakibahin.maharashtra.gov.in/',
    'government_portal'
FROM public.schemes s
WHERE s.scheme_code = 'MH-LADKI-BAHIN'
AND NOT EXISTS (
    SELECT 1
    FROM public.scheme_sources ss
    WHERE ss.scheme_id = s.scheme_id
      AND ss.source_url = 'https://ladakibahin.maharashtra.gov.in/'
);

-- 3. Lek Ladki Yojana
INSERT INTO public.scheme_sources
    (scheme_id, source_title, source_url, source_type)
SELECT
    s.scheme_id,
    'Women and Child Development Department Maharashtra',
    'https://womenchild.maharashtra.gov.in/',
    'government_portal'
FROM public.schemes s
WHERE s.scheme_code = 'MH-LEK-LADKI'
AND NOT EXISTS (
    SELECT 1
    FROM public.scheme_sources ss
    WHERE ss.scheme_id = s.scheme_id
      AND ss.source_url = 'https://womenchild.maharashtra.gov.in/'
);

COMMIT;


BEGIN;

-- ==========================================
-- 007: GOVERNMENT SERVICE LOCATIONS SEED
-- ==========================================

-- 1. DEMO SERVICE LOCATION

INSERT INTO public.government_service_locations
(
    location_name,
    location_type,
    state,
    district,
    taluka,
    address,
    latitude,
    longitude,
    accessibility_information,
    is_active
)
SELECT
    'GramSetu Demo Service Centre',
    'common_service_center',
    'Maharashtra',
    'Pune',
    'Pune',
    'Demo record - replace with verified office address.',
    18.5204,
    73.8567,
    'Demo location. Not verified for public navigation.',
    false
WHERE NOT EXISTS (
    SELECT 1
    FROM public.government_service_locations
    WHERE location_name = 'GramSetu Demo Service Centre'
);

-- 2. DEMO SERVICES

INSERT INTO public.government_location_services
(
    location_id,
    service_name,
    service_description,
    service_category,
    required_documents,
    service_fee,
    is_available
)
SELECT
    l.location_id,
    v.service_name,
    v.service_description,
    v.service_category,
    v.required_documents::jsonb,
    0,
    false
FROM public.government_service_locations l
CROSS JOIN (
    VALUES
    (
        'Government Scheme Assistance',
        'Demo service for government scheme application guidance.',
        'scheme_assistance',
        '["identity_proof", "address_proof"]'
    ),
    (
        'Document Assistance',
        'Demo service for government document assistance.',
        'document_service',
        '["identity_proof", "supporting_documents"]'
    ),
    (
        'Application Status Assistance',
        'Demo service for application status enquiries.',
        'application_tracking',
        '["application_reference"]'
    )
) AS v(
    service_name,
    service_description,
    service_category,
    required_documents
)
WHERE l.location_name = 'GramSetu Demo Service Centre'
AND NOT EXISTS (
    SELECT 1
    FROM public.government_location_services gs
    WHERE gs.location_id = l.location_id
      AND gs.service_name = v.service_name
);

COMMIT;

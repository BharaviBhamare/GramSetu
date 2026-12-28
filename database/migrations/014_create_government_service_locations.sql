
BEGIN;

-- ==========================================
-- MIGRATION 014: GOVERNMENT SERVICE LOCATIONS
-- ==========================================

-- TABLE 1: GOVERNMENT SERVICE LOCATIONS

CREATE TABLE government_service_locations (
    location_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    department_id UUID,

    location_name VARCHAR(200) NOT NULL,
    location_type VARCHAR(50) NOT NULL,

    state VARCHAR(100) NOT NULL,
    district VARCHAR(100) NOT NULL,
    taluka VARCHAR(100),
    village VARCHAR(100),

    address TEXT NOT NULL,
    pincode VARCHAR(10),

    latitude NUMERIC(10,7) NOT NULL,
    longitude NUMERIC(10,7) NOT NULL,

    contact_number VARCHAR(20),
    email VARCHAR(255),

    opening_hours JSONB NOT NULL DEFAULT '{}'::jsonb,

    accessibility_information TEXT,

    is_active BOOLEAN NOT NULL DEFAULT TRUE,

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_service_location_department
        FOREIGN KEY (department_id)
        REFERENCES government_departments(department_id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_service_location_type
        CHECK (
            location_type IN (
                'gram_panchayat',
                'taluka_office',
                'district_office',
                'government_hospital',
                'agriculture_office',
                'bank',
                'common_service_center',
                'other'
            )
        ),

    CONSTRAINT chk_service_location_latitude
        CHECK (latitude BETWEEN -90 AND 90),

    CONSTRAINT chk_service_location_longitude
        CHECK (longitude BETWEEN -180 AND 180),

    CONSTRAINT chk_service_location_pincode
        CHECK (
            pincode IS NULL
            OR pincode ~ '^[0-9]{6}$'
        ),

    CONSTRAINT chk_service_location_opening_hours
        CHECK (jsonb_typeof(opening_hours) = 'object')
);

-- ==========================================
-- TABLE 2: GOVERNMENT LOCATION SERVICES
-- ==========================================

CREATE TABLE government_location_services (
    location_service_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    location_id UUID NOT NULL,

    service_name VARCHAR(200) NOT NULL,
    service_description TEXT,

    service_category VARCHAR(100),

    application_url TEXT,
    required_documents JSONB NOT NULL DEFAULT '[]'::jsonb,

    service_fee NUMERIC(10,2) NOT NULL DEFAULT 0,

    estimated_processing_days INTEGER,

    is_available BOOLEAN NOT NULL DEFAULT TRUE,

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_location_service_location
        FOREIGN KEY (location_id)
        REFERENCES government_service_locations(location_id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_location_service_fee
        CHECK (service_fee >= 0),

    CONSTRAINT chk_location_service_processing_days
        CHECK (
            estimated_processing_days IS NULL
            OR estimated_processing_days >= 0
        ),

    CONSTRAINT chk_location_service_documents
        CHECK (jsonb_typeof(required_documents) = 'array')
);

-- ==========================================
-- INDEXES: SERVICE LOCATIONS
-- ==========================================

CREATE INDEX idx_service_locations_department
ON government_service_locations(department_id);

CREATE INDEX idx_service_locations_district
ON government_service_locations(state, district);

CREATE INDEX idx_service_locations_taluka
ON government_service_locations(taluka);

CREATE INDEX idx_service_locations_type
ON government_service_locations(location_type);

CREATE INDEX idx_service_locations_active
ON government_service_locations(is_active);

CREATE INDEX idx_service_locations_coordinates
ON government_service_locations(latitude, longitude);

-- ==========================================
-- INDEXES: LOCATION SERVICES
-- ==========================================

CREATE INDEX idx_location_services_location
ON government_location_services(location_id);

CREATE INDEX idx_location_services_category
ON government_location_services(service_category);

CREATE INDEX idx_location_services_available
ON government_location_services(is_available);

-- ==========================================
-- COMMENTS
-- ==========================================

COMMENT ON TABLE government_service_locations IS
'Stores verified government office and public service location information.';

COMMENT ON TABLE government_location_services IS
'Stores government services available at each registered location.';

COMMENT ON COLUMN government_service_locations.latitude IS
'Latitude coordinate used for displaying the location on maps.';

COMMENT ON COLUMN government_service_locations.longitude IS
'Longitude coordinate used for displaying the location on maps.';

COMMENT ON COLUMN government_location_services.required_documents IS
'Stores the list of documents required for a government service.';

COMMENT ON COLUMN government_service_locations.opening_hours IS
'Stores office opening hours in structured JSON format.';

COMMIT;

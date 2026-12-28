
-- ============================================
-- GRAMSETU DATABASE
-- Migration 004: Document Management & OCR
-- PostgreSQL
-- ============================================

-- 1. USER DOCUMENTS
CREATE TABLE user_documents (
    document_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    user_id UUID NOT NULL
        REFERENCES users(user_id) ON DELETE RESTRICT,

    document_type VARCHAR(100) NOT NULL,
    document_name VARCHAR(255) NOT NULL,

    storage_key TEXT NOT NULL UNIQUE,

    mime_type VARCHAR(100) NOT NULL,
    file_size_bytes BIGINT NOT NULL
        CHECK (file_size_bytes > 0),

    file_checksum VARCHAR(128),

    document_status VARCHAR(30) NOT NULL DEFAULT 'uploaded'
        CHECK (document_status IN (
            'uploaded',
            'processing',
            'processed',
            'verified',
            'rejected',
            'expired'
        )),

    issued_date DATE,
    expiry_date DATE,

    uploaded_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT valid_document_dates CHECK (
        expiry_date IS NULL
        OR issued_date IS NULL
        OR expiry_date >= issued_date
    )
);


-- 2. DOCUMENT OCR RESULTS
CREATE TABLE document_ocr_results (
    ocr_result_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    document_id UUID NOT NULL
        REFERENCES user_documents(document_id)
        ON DELETE CASCADE,

    extracted_data JSONB NOT NULL DEFAULT '{}'::jsonb,

    detected_language VARCHAR(20),

    ocr_engine VARCHAR(100) NOT NULL,
    ocr_engine_version VARCHAR(50),

    confidence_score NUMERIC(5,4)
        CHECK (
            confidence_score IS NULL
            OR confidence_score BETWEEN 0 AND 1
        ),

    processing_status VARCHAR(30) NOT NULL DEFAULT 'pending'
        CHECK (processing_status IN (
            'pending',
            'processing',
            'completed',
            'failed',
            'requires_review'
        )),

    processed_at TIMESTAMPTZ,

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT ocr_data_must_be_object
        CHECK (jsonb_typeof(extracted_data) = 'object')
);


-- 3. DOCUMENT VERIFICATION HISTORY
CREATE TABLE document_verification_history (
    verification_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    document_id UUID NOT NULL
        REFERENCES user_documents(document_id)
        ON DELETE RESTRICT,

    reviewed_by UUID
        REFERENCES users(user_id)
        ON DELETE RESTRICT,

    verification_status VARCHAR(30) NOT NULL
        CHECK (verification_status IN (
            'verified',
            'rejected',
            'requires_correction'
        )),

    verification_notes TEXT,

    reviewed_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);


-- 4. PERFORMANCE INDEXES

CREATE INDEX idx_documents_user
ON user_documents(user_id);

CREATE INDEX idx_documents_type
ON user_documents(document_type);

CREATE INDEX idx_documents_status
ON user_documents(document_status);

CREATE INDEX idx_ocr_document
ON document_ocr_results(document_id);

CREATE INDEX idx_ocr_status
ON document_ocr_results(processing_status);

CREATE INDEX idx_document_verification_document
ON document_verification_history(document_id);

CREATE INDEX idx_document_verification_reviewer
ON document_verification_history(reviewed_by);

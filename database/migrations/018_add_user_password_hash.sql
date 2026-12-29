
-- Migration 018: Add secure password hash storage
-- Plain-text passwords must never be stored.

ALTER TABLE public.users
ADD COLUMN IF NOT EXISTS password_hash TEXT;

COMMENT ON COLUMN public.users.password_hash IS
'Secure password hash. NULL is allowed for accounts using passwordless authentication.';

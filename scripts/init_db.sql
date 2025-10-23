-- Database initialization script for AI Language Tutor
-- This script runs when the PostgreSQL container starts for the first time

-- Create required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "vector";

-- Set timezone for consistency
SET timezone = 'UTC';

-- Log successful initialization
DO $$
BEGIN
    RAISE NOTICE 'AI Language Tutor database initialized with extensions: uuid-ossp, vector';
END $$;

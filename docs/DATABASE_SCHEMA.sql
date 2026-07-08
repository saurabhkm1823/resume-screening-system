-- ============================================================
-- AI-Powered Resume Screening & Candidate Ranking System
-- PostgreSQL Database Schema
-- Note: In the running application, these tables are created
-- automatically at startup by SQLAlchemy (see app/database/init_db.py).
-- This file is provided for reference, manual provisioning, or
-- integration with external migration tooling.
-- ============================================================

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

CREATE TABLE IF NOT EXISTS candidates (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    full_name VARCHAR(255),
    email VARCHAR(255),
    phone_number VARCHAR(50),
    skills JSONB NOT NULL DEFAULT '[]',
    education JSONB NOT NULL DEFAULT '[]',
    experience JSONB NOT NULL DEFAULT '[]',
    certifications JSONB NOT NULL DEFAULT '[]',
    total_experience_years VARCHAR(20),
    raw_text TEXT,
    summary TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_candidates_email ON candidates (email);
CREATE INDEX IF NOT EXISTS idx_candidates_full_name ON candidates (full_name);

CREATE TABLE IF NOT EXISTS jobs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    title VARCHAR(255) NOT NULL,
    company VARCHAR(255),
    description TEXT NOT NULL,
    required_skills JSONB NOT NULL DEFAULT '[]',
    preferred_skills JSONB NOT NULL DEFAULT '[]',
    min_experience_years VARCHAR(10) DEFAULT '0',
    required_education VARCHAR(255),
    location VARCHAR(255),
    employment_type VARCHAR(50) DEFAULT 'Full-time',
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_jobs_title ON jobs (title);

CREATE TABLE IF NOT EXISTS resumes (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    candidate_id UUID NOT NULL REFERENCES candidates (id) ON DELETE CASCADE,
    original_filename VARCHAR(500) NOT NULL,
    stored_path VARCHAR(1000) NOT NULL,
    file_type VARCHAR(10) NOT NULL,
    file_size_bytes INTEGER,
    extraction_method VARCHAR(50) DEFAULT 'text',
    parsing_status VARCHAR(20) NOT NULL DEFAULT 'pending',
    parsing_error TEXT,
    uploaded_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_resumes_candidate_id ON resumes (candidate_id);

CREATE TABLE IF NOT EXISTS matches (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    candidate_id UUID NOT NULL REFERENCES candidates (id) ON DELETE CASCADE,
    job_id UUID NOT NULL REFERENCES jobs (id) ON DELETE CASCADE,
    overall_score FLOAT NOT NULL DEFAULT 0.0,
    skill_score FLOAT NOT NULL DEFAULT 0.0,
    semantic_score FLOAT NOT NULL DEFAULT 0.0,
    experience_score FLOAT NOT NULL DEFAULT 0.0,
    education_score FLOAT NOT NULL DEFAULT 0.0,
    matched_skills JSONB NOT NULL DEFAULT '[]',
    missing_skills JSONB NOT NULL DEFAULT '[]',
    preferred_skills_matched JSONB NOT NULL DEFAULT '[]',
    is_shortlisted BOOLEAN NOT NULL DEFAULT FALSE,
    notified BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    UNIQUE (candidate_id, job_id)
);

CREATE INDEX IF NOT EXISTS idx_matches_job_id ON matches (job_id);
CREATE INDEX IF NOT EXISTS idx_matches_candidate_id ON matches (candidate_id);
CREATE INDEX IF NOT EXISTS idx_matches_overall_score ON matches (overall_score DESC);

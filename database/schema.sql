-- schema.sql — PostgreSQL database schema for job-market-analyzer

-- users
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'user', -- 'user' | 'admin'
    created_at TIMESTAMP DEFAULT now()
);

-- raw_jobs : données brutes telles que récupérées par le scraper
CREATE TABLE IF NOT EXISTS raw_jobs (
    id SERIAL PRIMARY KEY,
    source VARCHAR(50) NOT NULL,           -- 'infojobs' | 'indeed'
    raw_payload JSONB NOT NULL,
    collected_at TIMESTAMP DEFAULT now(),
    processed BOOLEAN DEFAULT false
);

-- cities
CREATE TABLE IF NOT EXISTS cities (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL
);

-- jobs : données nettoyées et structurées
CREATE TABLE IF NOT EXISTS jobs (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    company VARCHAR(255),
    city_id INTEGER REFERENCES cities(id),
    salary_min NUMERIC,
    salary_max NUMERIC,
    contract_type VARCHAR(50),
    category VARCHAR(50),                  -- 'data_scientist' | 'data_analyst' | 'data_engineer' | 'autre'
    seniority VARCHAR(20),                 -- 'junior' | 'mid' | 'senior'
    source VARCHAR(50),
    source_url VARCHAR(500),
    published_at DATE,
    created_at TIMESTAMP DEFAULT now()
);

-- skills
CREATE TABLE IF NOT EXISTS skills (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL
);

-- job_skills (table de liaison N:N)
CREATE TABLE IF NOT EXISTS job_skills (
    job_id INTEGER REFERENCES jobs(id) ON DELETE CASCADE,
    skill_id INTEGER REFERENCES skills(id) ON DELETE CASCADE,
    PRIMARY KEY (job_id, skill_id)
);

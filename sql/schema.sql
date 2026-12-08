-- schema.sql
-- Recruitment Analytics Dashboard Database Schema

-- Drop tables if they exist (for easy resetting)
DROP TABLE IF EXISTS offers;
DROP TABLE IF EXISTS interviews;
DROP TABLE IF EXISTS candidates;

-- Candidates Table
CREATE TABLE candidates(
    candidate_id INT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    role_applied VARCHAR(100) NOT NULL,
    application_date DATE NOT NULL,
    experience_years INT NOT NULL,
    college VARCHAR(100) NOT NULL,
    college_tier VARCHAR(10), -- Optional upgrade: Tier 1, Tier 2, Tier 3
    recruiter_id INT,
    recruiter_name VARCHAR(100)
);

-- Interviews Table
CREATE TABLE interviews(
    interview_id INT PRIMARY KEY,
    candidate_id INT REFERENCES candidates(candidate_id) ON DELETE CASCADE,
    round_name VARCHAR(50) NOT NULL, -- 'Screening', 'Technical Interview', 'HR Interview'
    score FLOAT,
    status VARCHAR(20) NOT NULL -- 'Passed', 'Failed', 'Pending'
);

-- Offers Table
CREATE TABLE offers(
    offer_id INT PRIMARY KEY,
    candidate_id INT REFERENCES candidates(candidate_id) ON DELETE CASCADE,
    offered_salary FLOAT NOT NULL,
    offer_status VARCHAR(20) NOT NULL, -- 'Accepted', 'Rejected', 'Pending'
    offer_date DATE NOT NULL
);

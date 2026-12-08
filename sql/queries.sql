-- queries.sql
-- Recruitment Analytics Dashboard - Sample Analytics Queries

-- =========================================================================
-- PAGE 1: EXECUTIVE OVERVIEW
-- =========================================================================

-- Total Applications, Screened, Interviewed, Offers, Hired
SELECT 
    (SELECT COUNT(*) FROM candidates) AS total_applications,
    (SELECT COUNT(*) FROM interviews WHERE round_name = 'Screening') AS total_screened,
    (SELECT COUNT(*) FROM interviews WHERE round_name = 'Technical Interview') AS total_interviewed,
    (SELECT COUNT(*) FROM offers) AS total_offers_released,
    (SELECT COUNT(*) FROM offers WHERE offer_status = 'Accepted') AS total_hires;

-- Overall Hiring Rate & Offer Acceptance Rate
SELECT 
    CAST(COUNT(CASE WHEN o.offer_status = 'Accepted' THEN 1 END) AS FLOAT) / COUNT(c.candidate_id) AS hiring_rate,
    CAST(COUNT(CASE WHEN o.offer_status = 'Accepted' THEN 1 END) AS FLOAT) / NULLIF(COUNT(o.offer_id), 0) AS offer_acceptance_rate
FROM candidates c
LEFT JOIN offers o ON c.candidate_id = o.candidate_id;

-- Average Time To Hire (in days)
SELECT 
    AVG(o.offer_date - c.application_date) AS avg_time_to_hire_days
FROM candidates c
JOIN offers o ON c.candidate_id = o.candidate_id
WHERE o.offer_status = 'Accepted';


-- =========================================================================
-- PAGE 2: RECRUITMENT FUNNEL
-- =========================================================================
WITH funnel_stages AS (
    SELECT c.candidate_id,
           1 AS applied,
           CASE WHEN EXISTS (SELECT 1 FROM interviews WHERE candidate_id = c.candidate_id AND round_name = 'Screening') THEN 1 ELSE 0 END AS screened,
           CASE WHEN EXISTS (SELECT 1 FROM interviews WHERE candidate_id = c.candidate_id AND round_name = 'Technical Interview' AND status = 'Passed') THEN 1 ELSE 0 END AS interviewed_tech,
           CASE WHEN EXISTS (SELECT 1 FROM interviews WHERE candidate_id = c.candidate_id AND round_name = 'HR Interview' AND status = 'Passed') THEN 1 ELSE 0 END AS interviewed_hr,
           CASE WHEN EXISTS (SELECT 1 FROM offers WHERE candidate_id = c.candidate_id) THEN 1 ELSE 0 END AS offered,
           CASE WHEN EXISTS (SELECT 1 FROM offers WHERE candidate_id = c.candidate_id AND offer_status = 'Accepted') THEN 1 ELSE 0 END AS joined
    FROM candidates c
)
SELECT 
    SUM(applied) AS applications,
    SUM(screened) AS screened,
    SUM(interviewed_tech) AS tech_passed,
    SUM(interviewed_hr) AS hr_passed,
    SUM(offered) AS offers_released,
    SUM(joined) AS hires_completed
FROM funnel_stages;


-- =========================================================================
-- PAGE 3: ROLE ANALYTICS
-- =========================================================================

-- Applications, Hires, and Average Salary by Role
SELECT 
    c.role_applied,
    COUNT(c.candidate_id) AS applications,
    COUNT(CASE WHEN o.offer_status = 'Accepted' THEN 1 END) AS hires,
    ROUND(AVG(CASE WHEN o.offer_status = 'Accepted' THEN o.offered_salary END)::numeric, 2) AS avg_accepted_salary
FROM candidates c
LEFT JOIN offers o ON c.candidate_id = o.candidate_id
GROUP BY c.role_applied
ORDER BY applications DESC;


-- =========================================================================
-- PAGE 4: COLLEGE ANALYTICS
-- =========================================================================

-- Applications, Hires, and Selection Percentage by College
SELECT 
    c.college,
    c.college_tier,
    COUNT(c.candidate_id) AS applications,
    COUNT(CASE WHEN o.offer_status = 'Accepted' THEN 1 END) AS hires,
    CAST(COUNT(CASE WHEN o.offer_status = 'Accepted' THEN 1 END) AS FLOAT) / COUNT(c.candidate_id) * 100 AS selection_percentage
FROM candidates c
LEFT JOIN offers o ON c.candidate_id = o.candidate_id
GROUP BY c.college, c.college_tier
ORDER BY selection_percentage DESC;


-- =========================================================================
-- PAGE 5: RECRUITER PERFORMANCE
-- =========================================================================

-- Hires per recruiter, Average Time to Hire, and Offer Conversion Rate
SELECT 
    c.recruiter_name,
    COUNT(c.candidate_id) AS candidates_handled,
    COUNT(CASE WHEN o.offer_status = 'Accepted' THEN 1 END) AS hires_closed,
    AVG(CASE WHEN o.offer_status = 'Accepted' THEN (o.offer_date - c.application_date) END) AS avg_time_to_hire,
    CAST(COUNT(CASE WHEN o.offer_status = 'Accepted' THEN 1 END) AS FLOAT) / NULLIF(COUNT(o.offer_id), 0) * 100 AS offer_acceptance_rate
FROM candidates c
LEFT JOIN offers o ON c.candidate_id = o.candidate_id
GROUP BY c.recruiter_name, c.recruiter_id
ORDER BY hires_closed DESC;


-- =========================================================================
-- ADVANCED FEATURES: CANDIDATE RANKING SYSTEM
-- =========================================================================

-- Calculate final composite scores and rank candidates
WITH candidate_scores AS (
    SELECT 
        c.candidate_id,
        c.name,
        c.role_applied,
        MAX(CASE WHEN i.round_name = 'Screening' THEN i.score ELSE 0 END) AS aptitude_score,
        MAX(CASE WHEN i.round_name = 'Technical Interview' THEN i.score ELSE 0 END) AS technical_score,
        MAX(CASE WHEN i.round_name = 'HR Interview' THEN i.score ELSE 0 END) AS communication_score
    FROM candidates c
    JOIN interviews i ON c.candidate_id = i.candidate_id
    GROUP BY c.candidate_id, c.name, c.role_applied
)
SELECT 
    candidate_id,
    name,
    role_applied,
    aptitude_score,
    technical_score,
    communication_score,
    (technical_score * 0.5 + communication_score * 0.3 + aptitude_score * 0.2) AS final_score,
    RANK() OVER (PARTITION BY role_applied ORDER BY (technical_score * 0.5 + communication_score * 0.3 + aptitude_score * 0.2) DESC) AS role_rank
FROM candidate_scores
ORDER BY role_applied, final_score DESC;

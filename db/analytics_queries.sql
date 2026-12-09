-- SkillMesh Viva-Ready SQL Analytics Queries
-- Demonstrates JOINs, CTEs, Aggregations, Subqueries, Views, and Audit Logs.

-- 1. Cohort Readiness Leaderboard (uses SQL View v_student_role_readiness)
SELECT
    user_id,
    user_name,
    role_title,
    skills_at_target,
    total_skills_required,
    verified_ready_count,
    readiness_percent
FROM v_student_role_readiness
ORDER BY readiness_percent DESC;

-- 2. Detailed Skill Gap Breakdown for Student #1
SELECT
    skill_name,
    category,
    required_level,
    current_level,
    level_gap,
    weight,
    gap_status,
    CASE WHEN verified = 1 THEN 'Yes' ELSE 'No' END AS is_verified
FROM v_skill_gap_detail
WHERE user_id = 1
ORDER BY (level_gap * weight) DESC, weight DESC;

-- 3. Most Critical Missing Skills Across All Students (Cohort Demand)
SELECT
    skill_name,
    category,
    students_needing_skill,
    students_below_target,
    total_gap_impact
FROM v_top_missing_skills
LIMIT 10;

-- 4. Assessment Pass Rate per Skill (CTE + Aggregate)
WITH skill_stats AS (
    SELECT
        s.name AS skill_name,
        COUNT(a.id) AS total_attempts,
        SUM(a.passed) AS passed_attempts,
        ROUND(AVG(a.score_percent), 1) AS avg_score
    FROM skills s
    LEFT JOIN assessment_attempts a ON a.skill_id = s.id
    GROUP BY s.id, s.name
)
SELECT
    skill_name,
    total_attempts,
    COALESCE(passed_attempts, 0) AS passed_attempts,
    COALESCE(avg_score, 0.0) AS avg_score_percent
FROM skill_stats
WHERE total_attempts > 0
ORDER BY avg_score_percent DESC;

-- 5. Recent Trigger Audit Trail (shows automatic SQL trigger logs)
SELECT
    al.id,
    u.name AS student_name,
    al.entity_type,
    al.action,
    al.details,
    al.created_at
FROM audit_log al
LEFT JOIN users u ON u.id = al.user_id
ORDER BY al.id DESC
LIMIT 20;

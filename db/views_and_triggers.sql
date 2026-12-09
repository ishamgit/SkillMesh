-- SkillMesh Views and Triggers
PRAGMA foreign_keys = ON;

DROP VIEW IF EXISTS v_top_missing_skills;
DROP VIEW IF EXISTS v_student_role_readiness;
DROP VIEW IF EXISTS v_skill_gap_detail;

-- Detailed gap analysis per student against their target role
CREATE VIEW v_skill_gap_detail AS
SELECT
    u.id AS user_id,
    u.name AS user_name,
    r.id AS role_id,
    r.title AS role_title,
    s.id AS skill_id,
    s.name AS skill_name,
    s.category AS category,
    rs.required_level AS required_level,
    rs.weight AS weight,
    COALESCE(us.proficiency_level, 0) AS current_level,
    COALESCE(us.verified, 0) AS verified,
    COALESCE(us.source, 'none') AS source,
    MAX(0, rs.required_level - COALESCE(us.proficiency_level, 0)) AS level_gap,
    CASE
        WHEN COALESCE(us.proficiency_level, 0) = 0 THEN 'Missing'
        WHEN us.proficiency_level < rs.required_level THEN 'Needs Growth'
        WHEN COALESCE(us.verified, 0) = 0 THEN 'Unverified'
        ELSE 'Verified Ready'
    END AS gap_status,
    s.resource_title AS resource_title,
    s.resource_url AS resource_url
FROM users u
JOIN roles r ON u.target_role_id = r.id
JOIN role_skills rs ON rs.role_id = r.id
JOIN skills s ON s.id = rs.skill_id
LEFT JOIN user_skills us ON us.user_id = u.id AND us.skill_id = s.id;

-- Overall readiness summary per student for their target role
CREATE VIEW v_student_role_readiness AS
SELECT
    user_id,
    user_name,
    role_id,
    role_title,
    COUNT(*) AS total_skills_required,
    SUM(CASE WHEN current_level >= required_level THEN 1 ELSE 0 END) AS skills_at_target,
    SUM(CASE WHEN verified = 1 AND current_level >= required_level THEN 1 ELSE 0 END) AS verified_ready_count,
    ROUND(
        100.0 * SUM(
            weight * MIN(1.0, CAST(current_level AS REAL) / required_level)
        ) / NULLIF(SUM(weight), 0),
        1
    ) AS readiness_percent
FROM v_skill_gap_detail
GROUP BY user_id, user_name, role_id, role_title;

-- Cohort-wide view of the most impactful missing skills across all students
CREATE VIEW v_top_missing_skills AS
SELECT
    skill_id,
    skill_name,
    category,
    COUNT(*) AS students_needing_skill,
    SUM(CASE WHEN current_level < required_level THEN 1 ELSE 0 END) AS students_below_target,
    SUM(level_gap * weight) AS total_gap_impact
FROM v_skill_gap_detail
GROUP BY skill_id, skill_name, category
ORDER BY total_gap_impact DESC, students_below_target DESC;

-- =====================================================================
-- TRIGGERS: Proof-of-Work Skill Verification & Audit Trail
-- =====================================================================

DROP TRIGGER IF EXISTS trg_update_user_skill_on_pass;
DROP TRIGGER IF EXISTS trg_audit_user_skill_insert;
DROP TRIGGER IF EXISTS trg_audit_user_skill_update;
DROP TRIGGER IF EXISTS trg_audit_attempt_insert;

-- Automatically upgrade & verify a student's skill when they pass a quiz
CREATE TRIGGER trg_update_user_skill_on_pass
AFTER INSERT ON assessment_attempts
WHEN NEW.passed = 1
BEGIN
    INSERT INTO user_skills (user_id, skill_id, proficiency_level, verified, source, updated_at)
    VALUES (
        NEW.user_id,
        NEW.skill_id,
        CASE
            WHEN NEW.score_percent >= 90 THEN 5
            WHEN NEW.score_percent >= 75 THEN 4
            ELSE 3
        END,
        1,
        'assessment',
        datetime('now')
    )
    ON CONFLICT(user_id, skill_id) DO UPDATE SET
        proficiency_level = MAX(
            user_skills.proficiency_level,
            CASE
                WHEN NEW.score_percent >= 90 THEN 5
                WHEN NEW.score_percent >= 75 THEN 4
                ELSE 3
            END
        ),
        verified = 1,
        source = 'assessment',
        updated_at = datetime('now');
END;

CREATE TRIGGER trg_audit_user_skill_insert
AFTER INSERT ON user_skills
BEGIN
    INSERT INTO audit_log (user_id, entity_type, action, details)
    VALUES (
        NEW.user_id,
        'user_skills',
        'INSERT',
        'Skill #' || NEW.skill_id || ' added at level ' || NEW.proficiency_level ||
        ' (verified=' || NEW.verified || ', source=' || NEW.source || ')'
    );
END;

CREATE TRIGGER trg_audit_user_skill_update
AFTER UPDATE ON user_skills
BEGIN
    INSERT INTO audit_log (user_id, entity_type, action, details)
    VALUES (
        NEW.user_id,
        'user_skills',
        'UPDATE',
        'Skill #' || NEW.skill_id || ' updated from level ' || OLD.proficiency_level ||
        ' to ' || NEW.proficiency_level || ' (verified=' || NEW.verified || ', source=' || NEW.source || ')'
    );
END;

CREATE TRIGGER trg_audit_attempt_insert
AFTER INSERT ON assessment_attempts
BEGIN
    INSERT INTO audit_log (user_id, entity_type, action, details)
    VALUES (
        NEW.user_id,
        'assessment_attempts',
        CASE WHEN NEW.passed = 1 THEN 'PASS' ELSE 'FAIL' END,
        'Skill #' || NEW.skill_id || ' quiz score: ' || NEW.score_percent || '% (' ||
        NEW.correct_answers || '/' || NEW.total_questions || ')'
    );
END;

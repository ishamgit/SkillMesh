"""Skill-gap & readiness engine backed by SkillMesh SQL views."""
import sqlite3
from typing import Any, Dict, Optional

from backend.database import rows_to_dicts


def get_student_dashboard(conn: sqlite3.Connection, user_id: int) -> Optional[Dict[str, Any]]:
    """Return complete student profile, role readiness, skill gaps, evidence, and roadmap."""
    student_row = conn.execute(
        """
        SELECT u.id, u.name, u.email, u.github_username, u.target_role_id, u.created_at,
               r.title AS target_role_title, r.domain AS target_role_domain,
               r.description AS target_role_description
        FROM users u
        LEFT JOIN roles r ON r.id = u.target_role_id
        WHERE u.id = ?
        """,
        (user_id,),
    ).fetchone()
    if student_row is None:
        return None

    readiness_row = conn.execute(
        "SELECT * FROM v_student_role_readiness WHERE user_id = ?",
        (user_id,),
    ).fetchone()

    gap_rows = conn.execute(
        """
        SELECT v.*,
               EXISTS(
                   SELECT 1 FROM assessment_questions aq WHERE aq.skill_id = v.skill_id
               ) AS has_quiz
        FROM v_skill_gap_detail v
        WHERE v.user_id = ?
        ORDER BY (v.level_gap * v.weight) DESC, v.weight DESC, v.skill_name ASC
        """,
        (user_id,),
    ).fetchall()

    evidence_rows = conn.execute(
        """
        SELECT ge.id, ge.repo_name, ge.repo_url, ge.detected_language, ge.stars, ge.synced_at,
               s.name AS skill_name
        FROM github_evidence ge
        JOIN skills s ON s.id = ge.skill_id
        WHERE ge.user_id = ?
        ORDER BY ge.stars DESC, ge.id DESC
        """,
        (user_id,),
    ).fetchall()

    roadmap_rows = conn.execute(
        """
        SELECT ri.id, ri.week_number, ri.priority_score, ri.action_title, ri.status,
               s.id AS skill_id, s.name AS skill_name, s.category, s.resource_title, s.resource_url
        FROM roadmap_items ri
        JOIN skills s ON s.id = ri.skill_id
        WHERE ri.user_id = ? AND ri.role_id = ?
        ORDER BY ri.week_number ASC, ri.priority_score DESC, ri.id ASC
        """,
        (user_id, student_row["target_role_id"]),
    ).fetchall()

    attempt_rows = conn.execute(
        """
        SELECT aa.id, aa.skill_id, s.name AS skill_name, aa.score_percent,
               aa.correct_answers, aa.total_questions, aa.passed, aa.attempted_at
        FROM assessment_attempts aa
        JOIN skills s ON s.id = aa.skill_id
        WHERE aa.user_id = ?
        ORDER BY aa.id DESC
        LIMIT 10
        """,
        (user_id,),
    ).fetchall()

    all_user_skills = conn.execute(
        """
        SELECT us.skill_id, s.name AS skill_name, s.category, us.proficiency_level,
               us.verified, us.source, us.updated_at
        FROM user_skills us
        JOIN skills s ON s.id = us.skill_id
        WHERE us.user_id = ?
        ORDER BY us.proficiency_level DESC, s.name ASC
        """,
        (user_id,),
    ).fetchall()

    return {
        "student": dict(student_row),
        "readiness": dict(readiness_row) if readiness_row else {
            "readiness_percent": 0.0,
            "total_skills_required": 0,
            "skills_at_target": 0,
            "verified_ready_count": 0,
        },
        "skills_gap": rows_to_dicts(gap_rows),
        "user_skills": rows_to_dicts(all_user_skills),
        "github_evidence": rows_to_dicts(evidence_rows),
        "roadmap": rows_to_dicts(roadmap_rows),
        "recent_attempts": rows_to_dicts(attempt_rows),
    }


def upsert_user_skill(
    conn: sqlite3.Connection,
    user_id: int,
    skill_id: int,
    proficiency_level: int,
    source: str = "manual",
) -> Dict[str, Any]:
    """Insert or update a student's skill proficiency level."""
    conn.execute(
        """
        INSERT INTO user_skills (user_id, skill_id, proficiency_level, verified, source, updated_at)
        VALUES (?, ?, ?, 0, ?, datetime('now'))
        ON CONFLICT(user_id, skill_id) DO UPDATE SET
            proficiency_level = excluded.proficiency_level,
            source = CASE
                WHEN user_skills.verified = 1 THEN user_skills.source
                ELSE excluded.source
            END,
            updated_at = datetime('now')
        """,
        (user_id, skill_id, proficiency_level, source),
    )
    conn.commit()
    row = conn.execute(
        "SELECT * FROM user_skills WHERE user_id = ? AND skill_id = ?",
        (user_id, skill_id),
    ).fetchone()
    return dict(row)

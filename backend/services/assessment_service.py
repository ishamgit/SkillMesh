"""Micro-assessment service: serves skill quizzes and fires SQL verification triggers."""
import sqlite3
from typing import Any, Dict, List

from backend.database import rows_to_dicts

PASS_THRESHOLD_PERCENT = 65


def get_quiz_for_skill(conn: sqlite3.Connection, skill_id: int) -> Dict[str, Any]:
    """Return skill metadata and quiz questions without exposing correct answers."""
    skill = conn.execute(
        "SELECT id, name, category FROM skills WHERE id = ?",
        (skill_id,),
    ).fetchone()
    if skill is None:
        raise ValueError(f"Skill {skill_id} not found.")

    questions = conn.execute(
        """
        SELECT id, skill_id, question_text, option_a, option_b, option_c, option_d, difficulty
        FROM assessment_questions
        WHERE skill_id = ?
        ORDER BY id ASC
        """,
        (skill_id,),
    ).fetchall()

    return {
        "skill": dict(skill),
        "pass_threshold_percent": PASS_THRESHOLD_PERCENT,
        "questions": rows_to_dicts(questions),
    }


def submit_quiz(
    conn: sqlite3.Connection,
    user_id: int,
    skill_id: int,
    answers: Dict[str, str],
) -> Dict[str, Any]:
    """Grade answers, insert into assessment_attempts (firing SQL triggers), and return feedback."""
    questions = conn.execute(
        """
        SELECT id, question_text, correct_option
        FROM assessment_questions
        WHERE skill_id = ?
        ORDER BY id ASC
        """,
        (skill_id,),
    ).fetchall()

    if not questions:
        raise ValueError("No assessment questions are configured for this skill yet.")

    correct_count = 0
    breakdown: List[Dict[str, Any]] = []
    for q in questions:
        submitted = str(answers.get(str(q["id"]), answers.get(q["id"], ""))).strip().upper()
        is_correct = submitted == q["correct_option"]
        if is_correct:
            correct_count += 1
        breakdown.append({
            "question_id": q["id"],
            "question_text": q["question_text"],
            "submitted_option": submitted or None,
            "correct_option": q["correct_option"],
            "is_correct": is_correct,
        })

    total = len(questions)
    score_percent = round((correct_count * 100) / total)
    passed = 1 if score_percent >= PASS_THRESHOLD_PERCENT else 0

    # Inserting into assessment_attempts fires trg_update_user_skill_on_pass (when passed=1)
    # and trg_audit_attempt_insert in SQLite.
    cursor = conn.execute(
        """
        INSERT INTO assessment_attempts
            (user_id, skill_id, score_percent, total_questions, correct_answers, passed)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (user_id, skill_id, score_percent, total, correct_count, passed),
    )
    attempt_id = cursor.lastrowid
    conn.commit()

    updated_skill = conn.execute(
        "SELECT * FROM user_skills WHERE user_id = ? AND skill_id = ?",
        (user_id, skill_id),
    ).fetchone()

    return {
        "attempt_id": attempt_id,
        "score_percent": score_percent,
        "correct_answers": correct_count,
        "total_questions": total,
        "passed": bool(passed),
        "pass_threshold_percent": PASS_THRESHOLD_PERCENT,
        "updated_user_skill": dict(updated_skill) if updated_skill else None,
        "breakdown": breakdown,
    }

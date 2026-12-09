"""SkillMesh REST API Blueprint."""
import sqlite3
from flask import Blueprint, current_app, jsonify, request

from backend.database import get_connection, get_readonly_connection, rows_to_dicts
from backend.services.assessment_service import get_quiz_for_skill, submit_quiz
from backend.services.gap_engine import get_student_dashboard, upsert_user_skill
from backend.services.github_analyzer import sync_github_profile
from backend.services.roadmap_service import generate_roadmap, update_roadmap_status

api_bp = Blueprint("api", __name__, url_prefix="/api")


def _db_path():
    return current_app.config["DATABASE_PATH"]


def _validate_readonly_sql(sql: str) -> str:
    cleaned = sql.strip().rstrip(";").strip()
    if not cleaned:
        raise ValueError("SQL query cannot be empty.")
    if ";" in cleaned:
        raise ValueError("Only a single SELECT/WITH query is allowed at a time.")
    upper = cleaned.upper()
    if not (upper.startswith("SELECT ") or upper.startswith("WITH ")):
        raise ValueError("Only read-only SELECT or WITH queries are permitted in the SQL Explorer.")
    return cleaned


@api_bp.get("/health")
def health():
    return jsonify({"status": "ok", "app": "SkillMesh"})


@api_bp.get("/roles")
def list_roles():
    with get_connection(_db_path()) as conn:
        roles = conn.execute("SELECT * FROM roles ORDER BY id ASC").fetchall()
        return jsonify({"roles": rows_to_dicts(roles)})


@api_bp.get("/skills")
def list_skills():
    with get_connection(_db_path()) as conn:
        skills = conn.execute("SELECT * FROM skills ORDER BY category ASC, name ASC").fetchall()
        return jsonify({"skills": rows_to_dicts(skills)})


@api_bp.get("/students")
def list_students():
    with get_connection(_db_path()) as conn:
        students = conn.execute(
            """
            SELECT u.id, u.name, u.email, u.github_username, u.target_role_id,
                   r.title AS target_role_title,
                   COALESCE(v.readiness_percent, 0.0) AS readiness_percent
            FROM users u
            LEFT JOIN roles r ON r.id = u.target_role_id
            LEFT JOIN v_student_role_readiness v ON v.user_id = u.id
            ORDER BY u.id ASC
            """
        ).fetchall()
        return jsonify({"students": rows_to_dicts(students)})


@api_bp.post("/students")
def create_student():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    github_username = (data.get("github_username") or "").strip()
    target_role_id = data.get("target_role_id")

    if not name or not email or not target_role_id:
        return jsonify({"error": "name, email, and target_role_id are required."}), 400

    try:
        with get_connection(_db_path()) as conn:
            cur = conn.execute(
                """
                INSERT INTO users (name, email, github_username, target_role_id)
                VALUES (?, ?, ?, ?)
                """,
                (name, email, github_username, int(target_role_id)),
            )
            conn.commit()
            user_id = cur.lastrowid
            return jsonify({"id": user_id, "message": "Student profile created."}), 201
    except sqlite3.IntegrityError as exc:
        return jsonify({"error": f"Database constraint error: {exc}"}), 409


@api_bp.patch("/students/<int:user_id>/role")
def update_target_role(user_id: int):
    data = request.get_json(silent=True) or {}
    role_id = data.get("target_role_id")
    if not role_id:
        return jsonify({"error": "target_role_id is required."}), 400

    with get_connection(_db_path()) as conn:
        role = conn.execute("SELECT id FROM roles WHERE id = ?", (int(role_id),)).fetchone()
        if not role:
            return jsonify({"error": "Target role not found."}), 404
        cur = conn.execute(
            "UPDATE users SET target_role_id = ? WHERE id = ?",
            (int(role_id), user_id),
        )
        if cur.rowcount == 0:
            return jsonify({"error": "Student not found."}), 404
        conn.commit()
    return jsonify({"message": "Target role updated."})


@api_bp.get("/students/<int:user_id>/dashboard")
def student_dashboard(user_id: int):
    with get_connection(_db_path()) as conn:
        payload = get_student_dashboard(conn, user_id)
        if payload is None:
            return jsonify({"error": "Student not found."}), 404
        return jsonify(payload)


@api_bp.post("/students/<int:user_id>/skills")
def save_student_skill(user_id: int):
    data = request.get_json(silent=True) or {}
    try:
        skill_id = int(data["skill_id"])
        proficiency = int(data["proficiency_level"])
    except (KeyError, TypeError, ValueError):
        return jsonify({"error": "skill_id and integer proficiency_level (1-5) are required."}), 400

    if not 1 <= proficiency <= 5:
        return jsonify({"error": "proficiency_level must be between 1 and 5."}), 400

    try:
        with get_connection(_db_path()) as conn:
            skill = upsert_user_skill(conn, user_id, skill_id, proficiency, source="manual")
            return jsonify({"user_skill": skill})
    except sqlite3.IntegrityError as exc:
        return jsonify({"error": f"Invalid student or skill reference: {exc}"}), 400


@api_bp.post("/students/<int:user_id>/github-sync")
def github_sync(user_id: int):
    data = request.get_json(silent=True) or {}
    github_username = (data.get("github_username") or "").strip()
    simulate_offline = bool(data.get("simulate_offline", False))

    try:
        with get_connection(_db_path()) as conn:
            if not github_username:
                row = conn.execute(
                    "SELECT github_username FROM users WHERE id = ?",
                    (user_id,),
                ).fetchone()
                if not row:
                    return jsonify({"error": "Student not found."}), 404
                github_username = row["github_username"] or ""
            result = sync_github_profile(
                conn,
                user_id,
                github_username,
                simulate_offline=simulate_offline,
            )
            return jsonify(result)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@api_bp.get("/skills/<int:skill_id>/quiz")
def fetch_quiz(skill_id: int):
    try:
        with get_connection(_db_path()) as conn:
            return jsonify(get_quiz_for_skill(conn, skill_id))
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 404


@api_bp.post("/students/<int:user_id>/quiz/<int:skill_id>")
def grade_quiz(user_id: int, skill_id: int):
    data = request.get_json(silent=True) or {}
    answers = data.get("answers")
    if not isinstance(answers, dict):
        return jsonify({"error": "answers object mapping question_id to A/B/C/D is required."}), 400

    try:
        with get_connection(_db_path()) as conn:
            result = submit_quiz(conn, user_id, skill_id, answers)
            return jsonify(result)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except sqlite3.IntegrityError as exc:
        return jsonify({"error": f"Database integrity error: {exc}"}), 400


@api_bp.post("/students/<int:user_id>/roadmap/generate")
def build_roadmap(user_id: int):
    try:
        with get_connection(_db_path()) as conn:
            items = generate_roadmap(conn, user_id)
            return jsonify({"roadmap": items})
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@api_bp.patch("/roadmap/<int:item_id>")
def patch_roadmap_item(item_id: int):
    data = request.get_json(silent=True) or {}
    status = (data.get("status") or "").strip()
    try:
        with get_connection(_db_path()) as conn:
            updated = update_roadmap_status(conn, item_id, status)
            return jsonify({"item": updated})
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@api_bp.get("/analytics/overview")
def analytics_overview():
    with get_readonly_connection(_db_path()) as conn:
        leaderboard = conn.execute(
            "SELECT * FROM v_student_role_readiness ORDER BY readiness_percent DESC"
        ).fetchall()
        missing_skills = conn.execute(
            "SELECT * FROM v_top_missing_skills LIMIT 8"
        ).fetchall()
        audit_rows = conn.execute(
            """
            SELECT al.id, u.name AS student_name, al.entity_type, al.action, al.details, al.created_at
            FROM audit_log al
            LEFT JOIN users u ON u.id = al.user_id
            ORDER BY al.id DESC
            LIMIT 15
            """
        ).fetchall()

    preset_queries = [
        {
            "label": "Cohort Role Readiness (SQL View)",
            "sql": "SELECT user_name, role_title, skills_at_target, total_skills_required, verified_ready_count, readiness_percent FROM v_student_role_readiness ORDER BY readiness_percent DESC;",
        },
        {
            "label": "Top Missing Skills Across Students",
            "sql": "SELECT skill_name, category, students_needing_skill, students_below_target, total_gap_impact FROM v_top_missing_skills LIMIT 10;",
        },
        {
            "label": "SQL Trigger Audit Log",
            "sql": "SELECT al.id, u.name AS student_name, al.entity_type, al.action, al.details, al.created_at FROM audit_log al LEFT JOIN users u ON u.id = al.user_id ORDER BY al.id DESC LIMIT 15;",
        },
        {
            "label": "Assessment Pass Rates (CTE + JOIN)",
            "sql": "WITH stats AS (SELECT skill_id, COUNT(*) AS attempts, SUM(passed) AS passes, ROUND(AVG(score_percent), 1) AS avg_score FROM assessment_attempts GROUP BY skill_id) SELECT s.name AS skill_name, stats.attempts, stats.passes, stats.avg_score FROM stats JOIN skills s ON s.id = stats.skill_id ORDER BY stats.avg_score DESC;",
        },
    ]

    return jsonify({
        "leaderboard": rows_to_dicts(leaderboard),
        "top_missing_skills": rows_to_dicts(missing_skills),
        "audit_log": rows_to_dicts(audit_rows),
        "preset_queries": preset_queries,
    })


@api_bp.post("/analytics/query")
def run_readonly_query():
    data = request.get_json(silent=True) or {}
    sql = data.get("sql") or ""
    try:
        cleaned = _validate_readonly_sql(sql)
        with get_readonly_connection(_db_path()) as conn:
            cur = conn.execute(cleaned)
            columns = [desc[0] for desc in (cur.description or [])]
            rows = [list(row) for row in cur.fetchmany(100)]
            return jsonify({"columns": columns, "rows": rows, "row_count": len(rows)})
    except (ValueError, sqlite3.Error) as exc:
        return jsonify({"error": str(exc)}), 400

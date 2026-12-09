"""Adaptive 6-week roadmap generator and progress tracker."""
import sqlite3
from typing import Any, Dict, List

from backend.database import rows_to_dicts


def generate_roadmap(conn: sqlite3.Connection, user_id: int) -> List[Dict[str, Any]]:
    """Build or refresh a prioritized 6-week roadmap for the student's target role."""
    user = conn.execute(
        "SELECT id, target_role_id FROM users WHERE id = ?",
        (user_id,),
    ).fetchone()
    if user is None or user["target_role_id"] is None:
        raise ValueError("Student or target role not found.")

    role_id = user["target_role_id"]
    gaps = conn.execute(
        """
        SELECT skill_id, skill_name, required_level, current_level, level_gap,
               weight, verified, gap_status
        FROM v_skill_gap_detail
        WHERE user_id = ? AND (level_gap > 0 OR verified = 0)
        ORDER BY (level_gap * weight) DESC, weight DESC, skill_name ASC
        """,
        (user_id,),
    ).fetchall()

    # Remove obsolete roadmap items for skills already verified at target
    active_skill_ids = [row["skill_id"] for row in gaps]
    if active_skill_ids:
        placeholders = ",".join("?" for _ in active_skill_ids)
        conn.execute(
            f"""
            DELETE FROM roadmap_items
            WHERE user_id = ? AND role_id = ? AND skill_id NOT IN ({placeholders})
            """,
            [user_id, role_id, *active_skill_ids],
        )
    else:
        conn.execute(
            "DELETE FROM roadmap_items WHERE user_id = ? AND role_id = ?",
            (user_id, role_id),
        )

    for idx, gap in enumerate(gaps):
        week_number = min(6, (idx // 2) + 1)
        priority_score = int(gap["level_gap"] * gap["weight"] + (10 if gap["verified"] == 0 else 0))
        if gap["level_gap"] > 0:
            action_title = (
                f"Raise {gap['skill_name']} from L{gap['current_level']} to L{gap['required_level']} "
                f"& pass verification quiz"
            )
        else:
            action_title = f"Verify {gap['skill_name']} (L{gap['current_level']}) with proof-of-work quiz"

        conn.execute(
            """
            INSERT INTO roadmap_items
                (user_id, role_id, skill_id, week_number, priority_score, action_title, status)
            VALUES (?, ?, ?, ?, ?, ?, 'pending')
            ON CONFLICT(user_id, role_id, skill_id) DO UPDATE SET
                week_number = excluded.week_number,
                priority_score = excluded.priority_score,
                action_title = excluded.action_title
            """,
            (user_id, role_id, gap["skill_id"], week_number, priority_score, action_title),
        )

    conn.commit()
    rows = conn.execute(
        """
        SELECT ri.id, ri.week_number, ri.priority_score, ri.action_title, ri.status,
               s.id AS skill_id, s.name AS skill_name, s.category, s.resource_title, s.resource_url
        FROM roadmap_items ri
        JOIN skills s ON s.id = ri.skill_id
        WHERE ri.user_id = ? AND ri.role_id = ?
        ORDER BY ri.week_number ASC, ri.priority_score DESC, ri.id ASC
        """,
        (user_id, role_id),
    ).fetchall()
    return rows_to_dicts(rows)


def update_roadmap_status(conn: sqlite3.Connection, item_id: int, status: str) -> Dict[str, Any]:
    """Update completion state of a roadmap milestone."""
    if status not in ("pending", "in_progress", "completed"):
        raise ValueError("Invalid status. Must be pending, in_progress, or completed.")

    cur = conn.execute(
        "UPDATE roadmap_items SET status = ? WHERE id = ?",
        (status, item_id),
    )
    if cur.rowcount == 0:
        raise ValueError(f"Roadmap item {item_id} not found.")
    conn.commit()
    row = conn.execute("SELECT * FROM roadmap_items WHERE id = ?", (item_id,)).fetchone()
    return dict(row)

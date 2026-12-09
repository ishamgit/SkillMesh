"""Automated unit and integration tests for SkillMesh."""
from pathlib import Path
import tempfile
import unittest

from app import create_app
from backend.database import get_connection
from db.init_db import init_database


class SkillMeshTestCase(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmpdir.name) / "test_skillmesh.db"
        init_database(self.db_path)
        self.app = create_app(self.db_path)
        self.client = self.app.test_client()

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_index_and_health(self):
        res_home = self.client.get("/")
        self.assertEqual(res_home.status_code, 200)
        self.assertIn(b"SkillMesh", res_home.data)

        res_health = self.client.get("/api/health")
        self.assertEqual(res_health.status_code, 200)
        self.assertEqual(res_health.get_json()["status"], "ok")

    def test_dashboard_and_views(self):
        res = self.client.get("/api/students/1/dashboard")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data["student"]["name"], "Aarav Sharma")
        self.assertGreater(data["readiness"]["readiness_percent"], 0)
        self.assertGreater(len(data["skills_gap"]), 0)

    def test_create_student_and_unique_email_constraint(self):
        payload = {
            "name": "Neha Gupta",
            "email": "neha.cse@college.edu",
            "github_username": "nehag",
            "target_role_id": 1,
        }
        res1 = self.client.post("/api/students", json=payload)
        self.assertEqual(res1.status_code, 201)

        res2 = self.client.post("/api/students", json=payload)
        self.assertEqual(res2.status_code, 409)

    def test_quiz_pass_fires_sql_verification_trigger(self):
        # Fetch SQL & Relational DBMS (skill_id=1) quiz and read correct answers from test DB
        res_quiz = self.client.get("/api/skills/1/quiz")
        self.assertEqual(res_quiz.status_code, 200)
        questions = res_quiz.get_json()["questions"]
        self.assertGreaterEqual(len(questions), 3)

        # Ensure quiz payload does not leak correct_option
        for q in questions:
            self.assertNotIn("correct_option", q)

        with get_connection(self.db_path) as conn:
            answer_rows = conn.execute(
                "SELECT id, correct_option FROM assessment_questions WHERE skill_id = 1"
            ).fetchall()
        answers = {str(r["id"]): r["correct_option"] for r in answer_rows}

        res_submit = self.client.post("/api/students/1/quiz/1", json={"answers": answers})
        self.assertEqual(res_submit.status_code, 200)
        result = res_submit.get_json()
        self.assertTrue(result["passed"])
        self.assertEqual(result["score_percent"], 100)
        self.assertEqual(result["updated_user_skill"]["verified"], 1)
        self.assertEqual(result["updated_user_skill"]["proficiency_level"], 5)
        self.assertEqual(result["updated_user_skill"]["source"], "assessment")

        # Verify SQL trigger wrote into audit_log
        with get_connection(self.db_path) as conn:
            logs = conn.execute(
                "SELECT action, entity_type FROM audit_log WHERE user_id = 1 ORDER BY id DESC LIMIT 5"
            ).fetchall()
        actions = {(r["entity_type"], r["action"]) for r in logs}
        self.assertIn(("assessment_attempts", "PASS"), actions)

    def test_quiz_fail_does_not_verify_skill(self):
        # Student 1 has no entry for Docker (skill_id=8) initially
        with get_connection(self.db_path) as conn:
            q_rows = conn.execute(
                "SELECT id, correct_option FROM assessment_questions WHERE skill_id = 8"
            ).fetchall()
        wrong_answers = {
            str(r["id"]): ("B" if r["correct_option"] == "A" else "A")
            for r in q_rows
        }
        res = self.client.post("/api/students/1/quiz/8", json={"answers": wrong_answers})
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertFalse(data["passed"])
        self.assertIsNone(data["updated_user_skill"])

    def test_github_sync_and_roadmap_workflow(self):
        sync_res = self.client.post(
            "/api/students/1/github-sync",
            json={"github_username": "demo-student", "simulate_offline": True},
        )
        self.assertEqual(sync_res.status_code, 200)
        self.assertGreater(sync_res.get_json()["evidence_saved"], 0)

        rm_res = self.client.post("/api/students/1/roadmap/generate")
        self.assertEqual(rm_res.status_code, 200)
        items = rm_res.get_json()["roadmap"]
        self.assertGreater(len(items), 0)

        first_id = items[0]["id"]
        patch_res = self.client.patch(f"/api/roadmap/{first_id}", json={"status": "completed"})
        self.assertEqual(patch_res.status_code, 200)
        self.assertEqual(patch_res.get_json()["item"]["status"], "completed")

    def test_sql_explorer_blocks_mutations_and_allows_select(self):
        bad_res = self.client.post("/api/analytics/query", json={"sql": "DELETE FROM users;"})
        self.assertEqual(bad_res.status_code, 400)

        good_res = self.client.post(
            "/api/analytics/query",
            json={"sql": "SELECT user_name, readiness_percent FROM v_student_role_readiness;"},
        )
        self.assertEqual(good_res.status_code, 200)
        payload = good_res.get_json()
        self.assertEqual(payload["columns"], ["user_name", "readiness_percent"])
        self.assertEqual(payload["row_count"], 3)


if __name__ == "__main__":
    unittest.main()

# SkillMesh — 6-Week Plan & 5-Member Team Split

## 1. 5-Member Role Allocation

Each member owns a distinct, graded subsystem with clean interfaces:

| Member | Role Title | Primary Files Owned | Key Responsibilities |
|---|---|---|---|
| **Member 1 (You)** | **DBMS & Data Architecture Lead** | `db/schema.sql`, `db/views_and_triggers.sql`, `db/seed.sql`, `db/analytics_queries.sql`, `docs/ER_DIAGRAM.md` | ER diagram, 3NF normalization, foreign keys, views, triggers, seed dataset, SQL analytics queries |
| **Member 2** | **Backend API & Auth/Profile Lead** | `app.py`, `backend/database.py`, `backend/routes/api.py` | Flask REST endpoints, input validation, error handling, student profile CRUD |
| **Member 3** | **Skill-Gap & GitHub Analyzer Lead** | `backend/services/gap_engine.py`, `backend/services/github_analyzer.py` | GitHub public API integration, language-to-skill mapping, readiness scoring logic |
| **Member 4** | **Assessment & Roadmap Lead** | `backend/services/assessment_service.py`, `backend/services/roadmap_service.py` | Quiz scoring, trigger verification workflow, adaptive roadmap generation |
| **Member 5** | **Frontend UI, QA & Docs Lead** | `templates/index.html`, `static/css/style.css`, `static/js/app.js`, `tests/test_skillmesh.py` | Dashboard UI, SVG visualizations, quiz modal, automated tests, PPT & demo script |

---

## 2. 6-Week Execution Schedule

### Week 1 — Setup, ER Design & Git Workflow
- Create a shared GitHub repository with `main` and feature branches (`db-schema`, `backend-api`, `gap-github`, `quiz-roadmap`, `frontend-qa`).
- Review `docs/ER_DIAGRAM.md` and finalize all entities, cardinalities, and constraints.
- Everyone sets up Python locally and runs `python db/init_db.py` + `python app.py`.

### Week 2 — Database & Core CRUD APIs
- **Member 1:** Expand `db/seed.sql` with additional campus-relevant roles (e.g., Cybersecurity Analyst, Mobile Developer) and quiz questions.
- **Member 2:** Add student creation/selection, skill addition/deletion, and role switching endpoints; verify HTTP status codes.
- **Member 5:** Connect UI cards to live `/api/students` and `/api/roles` endpoints.

### Week 3 — GitHub Proof-of-Work & Skill-Gap Engine
- **Member 3:** Enhance `github_analyzer.py` to inspect repo descriptions, topics, and README keywords (e.g., `Dockerfile`, `PostgreSQL`, `PyTorch`) in addition to primary languages.
- **Member 1:** Verify `v_student_role_readiness` and `v_skill_gap_detail` SQL views match business rules.
- **Member 4:** Build roadmap resource links (curated free docs/courses per skill).

### Week 4 — Micro-Assessments, Triggers & Frontend Polish
- **Member 4 & 1:** Test `trg_update_user_skill_on_pass` and `trg_audit_user_skill_change` end-to-end when students pass/fail quizzes.
- **Member 5:** Polish responsive layout, interactive SVG gap chart, roadmap checkboxes, and DBMS SQL showcase tab.

### Week 5 — Integration, Security & Analytics
- Add user login/session support (optional enhancement if required by faculty).
- Write additional test cases in `tests/test_skillmesh.py` covering edge cases (0 skills, unknown GitHub user, failing quiz score, duplicate roadmap generation).
- Run `analytics_queries.sql` to produce charts/tables for the project report.

### Week 6 — Testing, Report & Viva Preparation
- Freeze feature commits 4 days before submission.
- Prepare final IEEE/university project report (include ER diagram, schema tables, SQL triggers, test results, screenshots).
- Rehearse a **5-minute live demo** where every member presents the module they built.

---

## 3. Git Workflow for 5 Members

```powershell
# Create your feature branch from main
git checkout -b feature/db-seed-expansion

# Commit small, clear changes
git add .
git commit -m "Add cybersecurity role and 10 verification questions"

# Pull latest main before opening a Pull Request
git fetch origin
git merge origin/main
git push -u origin feature/db-seed-expansion
```

---

## 4. Expected Viva Questions (Especially for DBMS Lead!)

1. **Why is your database in 3NF (Third Normal Form)?**
   - Every non-key attribute depends only on the primary key (`users`, `roles`, `skills`). Repeating role-skill pairs are separated into the junction table `role_skills(role_id, skill_id)` with `required_level` and `weight`, eliminating partial and transitive dependencies.
2. **Why did you use a composite primary key in `role_skills` and `user_skills`?**
   - It enforces uniqueness at the database level so the same student cannot have duplicate entries for the same skill, and the same role cannot list the same skill twice.
3. **What do your SQL Triggers do?**
   - `trg_update_user_skill_on_pass` automatically promotes a student's skill in `user_skills` to `verified = 1` and updates their proficiency when they pass an assessment (`passed = 1`).
   - `trg_audit_user_skill_change` logs every proficiency/verification change into `audit_log` for traceability.
4. **Why use SQL Views like `v_student_role_readiness`?**
   - Views encapsulate complex multi-table joins and weighted readiness math inside the DBMS, keeping backend queries clean and consistent.

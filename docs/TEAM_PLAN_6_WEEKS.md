# SkillMesh — 6-Week Plan & 4-Member Team Split

## 1. 4-Member Role Allocation

Each member owns a distinct, graded subsystem with clean interfaces. *(Standard Git/GitHub version control and pull-request collaboration are shared across all 4 members as baseline engineering practice.)*

| Member | Role Title | Primary Files Owned | Key Responsibilities |
|---|---|---|---|
| **Member 1 (Isham Firoz, Roll No. 26)** | **DBMS & Data Architecture Lead** | `db/schema.sql`, `db/views_and_triggers.sql`, `db/seed.sql`, `db/analytics_queries.sql`, `docs/ER_DIAGRAM.md` | ER diagram, 3NF normalization, foreign keys, SQL views, triggers, seed dataset, SQL analytics queries |
| **Member 2 (Mohit Kumar, Roll No. 27)** | **Backend API & Skill-Gap Engine Lead** | `app.py`, `backend/database.py`, `backend/routes/api.py`, `backend/services/gap_engine.py`, `backend/services/github_analyzer.py` | Flask REST endpoints, input validation, read-only SQL helper, skill-gap scoring, repository evidence sync |
| **Member 3 (Shubham Kumar, Roll No. 23)** | **Frontend UI, QA & Documentation Lead** | `templates/index.html`, `static/css/style.css`, `static/js/app.js`, `tests/test_skillmesh.py` | Dashboard UI, SVG readiness gauge, quiz & profile modals, SQL Explorer UI, automated tests, report & PPT |
| **Member 4 (Muskan Khatoon, Roll No. 1)** | **Assessment & Roadmap Lead** | `backend/services/assessment_service.py`, `backend/services/roadmap_service.py` | Quiz delivery & grading logic, SQL trigger verification workflow, adaptive 6-week roadmap generation & tracking |

---

## 2. 6-Week Execution Schedule (4 Members)

### Week 1 — Setup, Architecture & ER Design
- **All 4 Members:** Set up Python, Flask, and feature branches (`db-schema`, `backend-gap`, `frontend-qa`, `assessment-roadmap`), and verify `python db/init_db.py` + `python app.py` locally.
- **Member 1 (Isham):** Finalize entities, cardinalities, and 3NF schema in `docs/ER_DIAGRAM.md`.
- **Member 2 (Mohit):** Set up `app.py`, database connection helpers (`backend/database.py`), and API Blueprint structure.
- **Member 3 (Shubham):** Design dashboard layout wireframes and navigation tabs.
- **Member 4 (Muskan):** Define quiz pass threshold rules (≥ 65%) and roadmap prioritization formula (`level_gap × weight`).

### Week 2 — Database Seeding & Core CRUD APIs
- **Member 1 (Isham):** Implement `db/schema.sql` and populate `db/seed.sql` with CSE roles, skills, weighted role requirements, and initial student records.
- **Member 2 (Mohit):** Build student profile CRUD, target role switching, and skill proficiency endpoints in `backend/routes/api.py`.
- **Member 3 (Shubham):** Build `templates/index.html` and `static/css/style.css`; connect dropdowns to `/api/students` and `/api/roles`.
- **Member 4 (Muskan):** Author topic-wise verification MCQs in `db/seed.sql` and curate learning resource links per skill.

### Week 3 — Skill-Gap Engine, SQL Views & Assessment API
- **Member 1 (Isham):** Implement and verify `v_skill_gap_detail`, `v_student_role_readiness`, and `v_top_missing_skills` SQL views.
- **Member 2 (Mohit):** Implement `gap_engine.py` and external repository evidence parsing (`github_analyzer.py` + offline demo fallback).
- **Member 3 (Shubham):** Build the interactive Skill-Gap Matrix table, SVG readiness ring, and manual skill entry panel in `static/js/app.js`.
- **Member 4 (Muskan):** Implement `assessment_service.py` (`/api/skills/<id>/quiz` and grading logic without leaking answers).

### Week 4 — SQL Triggers & Adaptive 6-Week Roadmap
- **Member 1 (Isham) & Member 4 (Muskan):** Implement and test `trg_update_user_skill_on_pass` and `trg_audit_*` triggers end-to-end on quiz pass/fail.
- **Member 4 (Muskan):** Build `roadmap_service.py` for prioritized Week 1–6 milestone generation and status updates.
- **Member 2 (Mohit):** Wire roadmap routes and read-only SQL Explorer endpoint (`PRAGMA query_only = ON`) in `api.py`.
- **Member 3 (Shubham):** Build the Quiz modal and 6-Week Roadmap tab in the frontend.

### Week 5 — SQL Analytics Showcase, Integration & Automated QA
- **Member 1 (Isham) & Member 2 (Mohit):** Finalize `db/analytics_queries.sql` and preset viva queries in `/api/analytics/overview`.
- **Member 3 (Shubham) & Member 4 (Muskan):** Write and expand automated tests in `tests/test_skillmesh.py` (unique constraints, trigger firing on pass/fail, roadmap workflow, read-only SQL security) and polish responsive UI.

### Week 6 — Freeze, Project Report, PPT & Viva Rehearsal
- Freeze feature commits 4 days before submission and run full `python -m unittest discover -s tests -v`.
- **Member 3 (Shubham)** coordinates final project report & slides with screenshots and ER/schema contributions from **Members 1, 2, and 4**.
- Rehearse a **5-minute live demo** where each of the 4 members presents their owned module.

---

## 3. Standard Team Git Workflow

```powershell
# Create your feature branch from main
git checkout -b feature/your-module

# Commit small, clear changes
git add .
git commit -m "Describe your change clearly"

# Sync with main before opening a Pull Request
git fetch origin
git merge origin/main
git push -u origin feature/your-module
```

---

## 4. Expected Viva Questions (Especially for DBMS Lead!)

1. **Why is your database in 3NF (Third Normal Form)?**
   - Every non-key attribute depends only on the primary key (`users`, `roles`, `skills`). Repeating role-skill pairs are separated into the junction table `role_skills(role_id, skill_id)` with `required_level` and `weight`, eliminating partial and transitive dependencies.
2. **Why did you use a composite primary key in `role_skills` and `user_skills`?**
   - It enforces uniqueness at the database level so the same student cannot have duplicate entries for the same skill, and the same role cannot list the same skill twice.
3. **What do your SQL Triggers do?**
   - `trg_update_user_skill_on_pass` automatically promotes a student's skill in `user_skills` to `verified = 1` and updates their proficiency when they pass an assessment (`passed = 1`).
   - `trg_audit_user_skill_insert`, `trg_audit_user_skill_update`, and `trg_audit_attempt_insert` log changes into `audit_log` for traceability.
4. **Why use SQL Views like `v_student_role_readiness`?**
   - Views encapsulate complex multi-table joins and weighted readiness math inside the DBMS, keeping backend queries clean and consistent.

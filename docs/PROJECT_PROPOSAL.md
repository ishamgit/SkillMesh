# Semester Project Proposal

## **SkillMesh: Proof-of-Work Career & Skill-Gap Navigator**

- **Course / Department:** B.Tech / B.E. — Computer Science & Engineering (CSE)
- **Project Type:** Group Project (4 Members)
- **Duration:** 6 Weeks
  - **Member 1 (DBMS & Data Architecture Lead):** *[Name —Isham Firoz, Roll No.26]*
  - **Member 2 (Backend API Lead):** *[Teammate 2 Name —Mohit Kumar, Roll No.27]*
  - **Member 3 (Frontend UI, QA & Documentation Lead):** *[Teammate 3 Name — Shubham Kumar ,Roll No.23]*
  - **Member 4 (Assessment & Roadmap Lead):** *[Teammate 4 Name —Muskan Khatoon, Roll No.1]*
- **Project Guide:** *[Faculty Guide Name]*
- **Academic Term:** *[7th Sem]*

---

## 1. Abstract

In an increasingly competitive software engineering market, traditional resumes fail to provide verifiable proof of technical competence, while Computer Science students often lack clear visibility into the exact skills required for specific industry roles. **SkillMesh** is a full-stack web application designed to bridge this gap through **proof-of-work skill profiling, relational skill-gap analytics, micro-assessment verification, and adaptive learning roadmaps**.

Built on a normalized 3NF relational database with SQL views and automated verification triggers, paired with a modular Python Flask REST API and an interactive web dashboard, SkillMesh evaluates a student's current and GitHub-evidenced proficiency against weighted role requirements, verifies mastery via topic quizzes, and generates a prioritized 6-week upskilling roadmap.

---

## 2. Problem Statement

Students preparing for internships and campus placements face three recurring challenges:
1. **Unverified Skill Claims:** Self-listed skills on resumes do not distinguish between surface-level familiarity and verified proficiency.
2. **Role-Requirement Opacity:** Students rarely know how heavily specific skills are weighted across distinct CSE tracks (e.g., *Backend Software Engineer* vs. *Data & Analytics Engineer* vs. *AI / ML Engineer*).
3. **Unstructured Preparation:** Without quantified skill gaps (`required_level - current_level`), students spend equal time on low-impact topics instead of prioritizing high-weight gaps.

---

## 3. Objectives

1. **Design a 3NF Relational Database:** Model students, industry roles, skills, weighted role requirements, GitHub repository evidence, quizzes, roadmaps, and audit logs with strict referential integrity.
2. **Automate Skill-Gap & Readiness Scoring in SQL:** Use SQL Views (`v_skill_gap_detail`, `v_student_role_readiness`, `v_top_missing_skills`) to compute weighted readiness percentages dynamically.
3. **Integrate GitHub Proof-of-Work Sync:** Fetch public GitHub repository metadata via REST API to infer practical skills and store repository evidence (with an offline demo fallback for lab presentations).
4. **Enforce Trigger-Backed Skill Verification:** Implement topic-based multiple-choice quizzes where passing (≥ 65%) fires SQL triggers (`trg_update_user_skill_on_pass` and audit triggers) to mark skills as `verified` and record an immutable trail in `audit_log`.
5. **Generate Adaptive 6-Week Roadmaps:** Prioritize missing or unverified skills by `level_gap × weight` into weekly milestones with curated learning resources and progress tracking.
6. **Provide a Safe DBMS Analytics Explorer:** Allow faculty and students to inspect cohort readiness, trigger logs, and run read-only `SELECT` / `WITH` queries safely.

---

## 4. System Architecture & Technology Stack

| Layer | Technology | Purpose & Key Files |
|---|---|---|
| **Frontend UI** | HTML5, CSS3, Vanilla JavaScript, SVG | Single-page responsive dashboard, readiness gauge, quiz modal, roadmap tracker, SQL Explorer (`templates/index.html`, `static/css/style.css`, `static/js/app.js`) |
| **Backend API** | Python 3.13, Flask 3.0.3 | Modular REST API (`/api/*`) and service layer (`app.py`, `backend/routes/api.py`, `backend/services/*`) |
| **Database (DBMS)** | SQLite 3 (ANSI-compatible SQL) | 10 normalized 3NF tables, 3 SQL Views, 4 SQL Triggers, indexes, read-only query mode (`db/schema.sql`, `db/views_and_triggers.sql`, `db/seed.sql`, `db/analytics_queries.sql`) |
| **External API** | GitHub REST API (`api.github.com`) | Public repository language & topic analysis (`backend/services/github_analyzer.py`) |
| **Testing & QA** | Python `unittest` + Flask Test Client | Automated unit and integration tests (`tests/test_skillmesh.py`) |

### High-Level Architecture Flow

```text
[Browser Dashboard (HTML/CSS/JS)]
        │  JSON over HTTP (/api/*)
        ▼
[Flask REST API & Services (Python)]
   ├── gap_engine.py        ──▶ SQL Views (v_skill_gap_detail, v_student_role_readiness)
   ├── github_analyzer.py   ──▶ GitHub Public API ──▶ github_evidence + user_skills
   ├── assessment_service.py──▶ assessment_attempts ──▶ SQL Triggers ──▶ user_skills + audit_log
   ├── roadmap_service.py   ──▶ roadmap_items (Weeks 1–6)
   └── database.py (RO)     ──▶ Read-only SQL Explorer (PRAGMA query_only = ON)
        │
        ▼
[SQLite 3 Relational Database (db/skillmesh.db)]
```

---

## 5. Database Design Summary

The relational schema in `db/schema.sql` follows **Third Normal Form (3NF)**:
- **Master Tables:** `roles` (5 CSE career tracks), `skills` (20 technical skills with curated learning resources), `users` (student profiles).
- **Junction Tables (Composite PKs):** `role_skills(role_id, skill_id)` storing `required_level` (1–5) and `weight` (1–100); `user_skills(user_id, skill_id)` storing `proficiency_level` (1–5), `verified` (0/1), and `source` (`manual`, `github`, `assessment`).
- **Evidence, Assessments & Planning:** `github_evidence`, `assessment_questions`, `assessment_attempts`, `roadmap_items`, and `audit_log`.
- **Views & Triggers:**
  - `v_skill_gap_detail` & `v_student_role_readiness` compute per-student readiness percentages using `LEFT JOIN` and weighted ratios.
  - `trg_update_user_skill_on_pass` automatically promotes passed quiz skills to `verified = 1` and updates proficiency.
  - `trg_audit_user_skill_insert`, `trg_audit_user_skill_update`, and `trg_audit_attempt_insert` maintain an automatic audit trail.

---

## 6. Team Roles & Module Ownership (4 Members)

*(Note: Git/GitHub version control and branch collaboration are part of the standard development workflow followed by all 4 members.)*

| Member | Role | Assigned Modules & Deliverables |
|---|---|---|
| **Member 1 (Isham Firoz, Roll No. 26)** | **DBMS & Data Architecture Lead** | ER diagram, 3NF schema, SQL views & triggers, seed dataset, analytics queries, viva SQL documentation |
| **Member 2 (Mohit Kumar, Roll No. 27)** | **Backend API & Skill-Gap Engine Lead** | Flask app configuration, REST endpoints, request validation, database connection helpers, skill-gap scoring & profile evidence services |
| **Member 3 (Shubham Kumar, Roll No. 23)** | **Frontend UI, QA & Documentation Lead** | Dashboard layout, SVG readiness gauge, quiz & profile modals, SQL Explorer UI, automated test suite, report & presentation |
| **Member 4 (Muskan Khatoon, Roll No. 1)** | **Assessment & Roadmap Lead** | Quiz delivery & grading service, trigger verification integration, 6-week roadmap prioritization & milestone status tracking |

---

## 7. 6-Week Implementation Plan (4-Member Schedule)

| Week | Focus & Member Assignments | Key Deliverables |
|---|---|---|
| **Week 1** | **Setup & Architecture:** All members configure Python, Git workflow, and local environment; Member 1 drafts ER diagram & 3NF schema; Member 2 sets up Flask app skeleton; Member 3 drafts UI wireframes; Member 4 defines quiz & roadmap rules. | Approved proposal, `docs/ER_DIAGRAM.md`, starter Flask repo |
| **Week 2** | **Database & Core APIs:** Member 1 implements `schema.sql` and `seed.sql`; Member 2 builds student, role, and skill CRUD endpoints; Member 3 builds base dashboard layout and connects `/api/students` & `/api/roles`; Member 4 curates skill quiz bank & learning resources. | `db/schema.sql`, `db/seed.sql`, core REST APIs, base UI |
| **Week 3** | **Skill-Gap Engine & Views:** Member 1 finalizes SQL Views (`v_skill_gap_detail`, `v_student_role_readiness`, `v_top_missing_skills`); Member 2 implements `gap_engine.py` and repository evidence sync; Member 3 builds the Skill-Gap Matrix table & SVG readiness gauge; Member 4 builds `assessment_service.py`. | Live gap analysis dashboard & quiz grading API |
| **Week 4** | **Triggers & Adaptive Roadmap:** Member 1 & Member 4 integrate `trg_update_user_skill_on_pass` and audit triggers with quiz grading; Member 4 completes `roadmap_service.py` (`level_gap × weight`); Member 2 exposes roadmap & read-only SQL analytics endpoints; Member 3 implements Quiz modal & Roadmap tab. | Trigger-backed verification, 6-week roadmap UI |
| **Week 5** | **SQL Explorer, Integration & Testing:** Member 1 & Member 2 finalize `analytics_queries.sql` and read-only SQL Explorer validation; Member 3 & Member 4 expand `tests/test_skillmesh.py` for edge cases, polish responsive UI, and fix integration bugs. | SQL Explorer tab, passing `unittest` suite |
| **Week 6** | **Final QA, Documentation & Viva Prep:** Freeze features; Member 3 leads report/PPT assembly with contributions from all 4 members; Member 1 finalizes DBMS viva Q&A; all 4 members rehearse a unified live demo. | Final submission build, report, PPT & demo rehearsal |

---

## 8. Software & Hardware Requirements

- **Software:**
  - Operating System: Windows 10/11, macOS, or Linux
  - Runtime & Framework: Python 3.10+ (tested on Python 3.13), Flask 3.0+
  - Database: SQLite 3 (bundled with Python; ANSI SQL compatible with PostgreSQL for future scaling)
  - Browser: Any modern web browser (Chrome, Edge, Firefox)
  - Version Control: Git & GitHub
- **Hardware (Minimum per Developer):**
  - Dual-core processor, 4 GB RAM, 500 MB free disk space

---

## 9. Risk Analysis & Mitigation

| Risk | Mitigation Strategy |
|---|---|
| GitHub API rate limit or offline classroom Wi-Fi during demo | Built-in `offline_fallback` and **Demo Sample** mode in `github_analyzer.py` ensures uninterrupted demonstrations. |
| Destructive queries entered in the live SQL Explorer | Dedicated read-only connection (`?mode=ro` + `PRAGMA query_only = ON`) plus strict `SELECT`/`WITH` validation in `api.py`. |
| Tight 6-week schedule across 4 members | Modular file separation (DB, routes/services, assessments/roadmap, UI/tests) allows parallel development with minimal merge conflicts. |

---

## 10. Expected Outcomes & Future Scope

Upon completion, SkillMesh delivers a fully functional, tested web platform demonstrating practical **DBMS engineering (3NF, Views, Triggers, CTEs)** alongside full-stack software development.

**Future Enhancements:**
- Role-based student/faculty authentication and PDF readiness transcript export
- Migration to PostgreSQL with multi-campus cohort analytics
- Optional LLM-assisted coding project evaluation and adaptive coding sandboxes

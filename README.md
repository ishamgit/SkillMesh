# SkillMesh — Proof-of-Work Career & Skill-Gap Navigator

**SkillMesh** is a full-stack CSE semester project built for a **4-member team** on a **6-week timeline**, featuring a strong **SQL / DBMS core** paired with a **Flask REST API** and an interactive **web dashboard**.

## What SkillMesh Does
1. **Student Skill Profiling & GitHub Proof-of-Work:** Imports public GitHub repository languages/topics (or lets students log skills manually and link project repos).
2. **Weighted Role-Gap Analysis (SQL Views):** Compares a student's verified proficiency against target industry roles (*Backend Engineer*, *Data & Analytics Engineer*, *AI/ML Engineer*, *Full-Stack Developer*, *Cloud & DevOps Engineer*) using normalized relational weights.
3. **Proof-of-Work Micro-Assessments (SQL Triggers):** Students take timed topic quizzes; passing automatically triggers a database update upgrading that skill to `verified` and writing an entry to `audit_log`.
4. **Adaptive Learning Roadmap:** Automatically generates prioritized week-by-week learning tasks for missing or below-target skills and tracks completion.
5. **DBMS Analytics Showcase:** Displays live SQL analytics queries (joins, CTEs, aggregations, views, and trigger audit logs) directly in the UI for easy CSE viva demonstrations.

---

## Project Structure

```text
SkillMesh/
├── app.py                      # Flask entry point & app factory
├── requirements.txt            # Python dependencies (Flask 3.x)
├── db/
│   ├── schema.sql              # 3NF relational schema (tables, PKs, FKs, CHECKs, indexes)
│   ├── views_and_triggers.sql  # SQL views and automated verification/audit triggers
│   ├── seed.sql                # Roles, skills, role weights, sample students, quizzes
│   ├── analytics_queries.sql   # Viva-ready SQL analytics queries (CTEs, JOINs, aggregates)
│   └── init_db.py              # Script to build/reset skillmesh.db
├── backend/
│   ├── database.py             # SQLite connection helpers (RW + read-only analytics mode)
│   ├── services/
│   │   ├── gap_engine.py       # Skill-gap & readiness computation
│   │   ├── github_analyzer.py  # Public GitHub repo language/topic analyzer + fallback
│   │   ├── assessment_service.py # Quiz grading & trigger-backed skill verification
│   │   └── roadmap_service.py  # Personalized roadmap generator & tracker
│   └── routes/
│       └── api.py              # REST API Blueprint (/api/*)
├── templates/
│   └── index.html              # Single-page SkillMesh dashboard
├── static/
│   ├── css/style.css           # Modern responsive dashboard styling
│   └── js/app.js               # Frontend state, charts, quiz modal, SQL viewer
├── tests/
│   └── test_skillmesh.py       # Automated unit & integration tests
└── docs/
    ├── TEAM_PLAN_6_WEEKS.md    # 4-member role split, weekly milestones & viva Q&A
    ├── PROJECT_PROPOSAL.md     # Semester project proposal (4-member scope & schedule)
    └── ER_DIAGRAM.md           # Mermaid ER diagram & 3NF normalization notes
```

---

## Team Roles (4 Members)

| Member | Role | Core Focus |
|---|---|---|
| **Isham Firoz (Roll No. 26)** | **DBMS & Data Architecture Lead** | 3NF schema, SQL views & triggers, seed data, analytics queries, ER diagram |
| **Mohit Kumar (Roll No. 27)** | **Backend API & Skill-Gap Engine Lead** | Flask REST APIs, database helpers, skill-gap engine, repository evidence sync |
| **Shubham Kumar (Roll No. 23)** | **Frontend UI, QA & Documentation Lead** | Dashboard UI, SVG gauge, modals, SQL Explorer UI, automated tests, report & PPT |
| **Muskan Khatoon (Roll No. 1)** | **Assessment & Roadmap Lead** | Verification quiz service, SQL trigger integration, adaptive 6-week roadmap |

---

## Quick Start (Windows PowerShell)

```powershell
# 1. Initialize and seed the SQLite database
python db/init_db.py

# 2. Run automated tests
python -m unittest discover -s tests -v

# 3. Start the SkillMesh server
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.

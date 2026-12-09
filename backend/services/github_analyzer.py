"""GitHub Proof-of-Work analyzer mapping public repositories to SkillMesh skills."""
import json
import sqlite3
from typing import Any, Dict, List
import urllib.error
import urllib.request

# Maps GitHub languages & repository keywords to SkillMesh skill names
LANGUAGE_TO_SKILL = {
    "Python": "Python",
    "JavaScript": "JavaScript / TypeScript",
    "TypeScript": "JavaScript / TypeScript",
    "SQL": "SQL & Relational DBMS",
    "PLpgSQL": "PostgreSQL Optimization",
    "Shell": "Linux & Shell Scripting",
    "Dockerfile": "Docker & Containers",
    "Jupyter Notebook": "Pandas & Data Analysis",
}

KEYWORD_TO_SKILL = {
    "react": "React / Frontend UI",
    "fastapi": "REST API Design",
    "flask": "REST API Design",
    "express": "REST API Design",
    "api": "REST API Design",
    "docker": "Docker & Containers",
    "sql": "SQL & Relational DBMS",
    "postgres": "PostgreSQL Optimization",
    "pytorch": "Deep Learning (PyTorch)",
    "scikit": "Machine Learning (Scikit-Learn)",
    "rag": "LLM & RAG Engineering",
    "llm": "LLM & RAG Engineering",
    "etl": "Data Modeling & ETL",
    "pytest": "Automated Testing & QA",
    "ci": "CI/CD & GitHub Actions",
    "aws": "Cloud Fundamentals",
}


def fetch_github_repos(username: str, timeout: int = 5) -> List[Dict[str, Any]]:
    """Fetch public repositories for a GitHub username via GitHub REST API."""
    url = f"https://api.github.com/users/{username}/repos?sort=updated&per_page=15"
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "SkillMesh-CSE-Project",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _get_skill_lookup(conn: sqlite3.Connection) -> Dict[str, int]:
    rows = conn.execute("SELECT id, name FROM skills").fetchall()
    return {row["name"]: row["id"] for row in rows}


def sync_github_profile(
    conn: sqlite3.Connection,
    user_id: int,
    github_username: str,
    simulate_offline: bool = False,
) -> Dict[str, Any]:
    """Sync GitHub repositories as proof-of-work evidence and update user_skills."""
    clean_username = github_username.strip().lstrip("@")
    if not clean_username:
        raise ValueError("GitHub username cannot be empty.")

    conn.execute(
        "UPDATE users SET github_username = ? WHERE id = ?",
        (clean_username, user_id),
    )

    mode = "live_github"
    warning = None
    if simulate_offline:
        repos = _sample_offline_repos(clean_username)
        mode = "simulated_demo"
    else:
        try:
            repos = fetch_github_repos(clean_username)
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError) as exc:
            repos = _sample_offline_repos(clean_username)
            mode = "offline_fallback"
            warning = f"GitHub API unavailable ({exc}); loaded representative offline sample for demo."

    skill_lookup = _get_skill_lookup(conn)
    detected_counts: Dict[int, int] = {}
    evidence_saved = 0

    for repo in repos:
        if repo.get("fork"):
            continue
        repo_name = repo.get("name", "unknown-repo")
        repo_url = repo.get("html_url", f"https://github.com/{clean_username}/{repo_name}")
        language = repo.get("language") or "Unknown"
        stars = int(repo.get("stargazers_count") or 0)
        text_blob = f"{repo_name} {repo.get('description') or ''} {' '.join(repo.get('topics') or [])}".lower()

        matched_skill_names = set()
        if language in LANGUAGE_TO_SKILL:
            matched_skill_names.add(LANGUAGE_TO_SKILL[language])
        for keyword, skill_name in KEYWORD_TO_SKILL.items():
            if keyword in text_blob:
                matched_skill_names.add(skill_name)

        for skill_name in matched_skill_names:
            skill_id = skill_lookup.get(skill_name)
            if not skill_id:
                continue
            conn.execute(
                """
                INSERT INTO github_evidence (user_id, skill_id, repo_name, repo_url, detected_language, stars, synced_at)
                VALUES (?, ?, ?, ?, ?, ?, datetime('now'))
                ON CONFLICT(user_id, skill_id, repo_name) DO UPDATE SET
                    stars = excluded.stars,
                    detected_language = excluded.detected_language,
                    synced_at = datetime('now')
                """,
                (user_id, skill_id, repo_name, repo_url, language, stars),
            )
            detected_counts[skill_id] = detected_counts.get(skill_id, 0) + 1
            evidence_saved += 1

    # Grant Git & Version Control credit if user has >= 2 active public repositories
    non_fork_count = sum(1 for r in repos if not r.get("fork"))
    git_skill_id = skill_lookup.get("Git & Version Control")
    if git_skill_id and non_fork_count >= 2:
        detected_counts[git_skill_id] = max(detected_counts.get(git_skill_id, 0), 2)

    for skill_id, repo_hits in detected_counts.items():
        inferred_level = 4 if repo_hits >= 3 else 3
        conn.execute(
            """
            INSERT INTO user_skills (user_id, skill_id, proficiency_level, verified, source, updated_at)
            VALUES (?, ?, ?, 0, 'github', datetime('now'))
            ON CONFLICT(user_id, skill_id) DO UPDATE SET
                proficiency_level = MAX(user_skills.proficiency_level, excluded.proficiency_level),
                source = CASE
                    WHEN user_skills.verified = 1 THEN user_skills.source
                    ELSE 'github'
                END,
                updated_at = datetime('now')
            """,
            (user_id, skill_id, inferred_level),
        )

    conn.commit()
    return {
        "github_username": clean_username,
        "mode": mode,
        "warning": warning,
        "repos_scanned": len(repos),
        "evidence_saved": evidence_saved,
        "skills_updated": len(detected_counts),
    }


def _sample_offline_repos(username: str) -> List[Dict[str, Any]]:
    """Deterministic fallback repositories when offline during classroom demos."""
    return [
        {
            "name": "campus-rest-api-sql",
            "html_url": f"https://github.com/{username}/campus-rest-api-sql",
            "language": "Python",
            "description": "FastAPI REST service with PostgreSQL and Docker",
            "topics": ["python", "sql", "docker", "api"],
            "stargazers_count": 12,
            "fork": False,
        },
        {
            "name": "react-student-portal",
            "html_url": f"https://github.com/{username}/react-student-portal",
            "language": "TypeScript",
            "description": "React frontend dashboard with automated pytest & CI",
            "topics": ["react", "typescript"],
            "stargazers_count": 7,
            "fork": False,
        },
    ]

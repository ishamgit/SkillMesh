"""Initialize or reset the SkillMesh SQLite database from SQL scripts."""
from pathlib import Path
import sqlite3

ROOT_DIR = Path(__file__).resolve().parent.parent
DB_DIR = Path(__file__).resolve().parent
DEFAULT_DB_PATH = DB_DIR / "skillmesh.db"


def init_database(db_path: Path = DEFAULT_DB_PATH) -> Path:
    """Create schema, views, triggers, and seed data in the target SQLite file."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()

    conn = sqlite3.connect(db_path)
    try:
        conn.execute("PRAGMA foreign_keys = ON;")
        for sql_file in ("schema.sql", "views_and_triggers.sql", "seed.sql"):
            script = (DB_DIR / sql_file).read_text(encoding="utf-8")
            conn.executescript(script)
        conn.commit()
    finally:
        conn.close()
    return db_path


if __name__ == "__main__":
    created_path = init_database()
    print(f"Initialized SkillMesh database at: {created_path}")

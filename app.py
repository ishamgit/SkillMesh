"""SkillMesh Flask application entry point."""
from pathlib import Path
from flask import Flask, render_template

from backend.database import DEFAULT_DB_PATH
from backend.routes.api import api_bp
from db.init_db import init_database


def create_app(database_path: Path | None = None) -> Flask:
    """Create and configure the SkillMesh Flask app."""
    app = Flask(__name__)
    db_path = Path(database_path) if database_path else DEFAULT_DB_PATH
    app.config["DATABASE_PATH"] = db_path

    if not db_path.exists():
        init_database(db_path)

    app.register_blueprint(api_bp)

    @app.get("/")
    def index():
        return render_template("index.html")

    return app


if __name__ == "__main__":
    application = create_app()
    application.run(host="127.0.0.1", port=5000, debug=True)

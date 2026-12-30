"""Main Flask application factory and entry point."""

import os
import secrets
from pathlib import Path
from dotenv import load_dotenv
from flask import Flask, render_template, session

import db as database
from routes.public import public_bp
from routes.chat import chat_bp
from routes.admin import admin_bp

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent


def create_app(test_config: dict | None = None) -> Flask:
    """Create and configure the Flask application."""
    app = Flask(__name__)

    db_path = Path(os.getenv("DATABASE_PATH", "instance/college_chatbot.db"))
    if not db_path.is_absolute():
        db_path = BASE_DIR / db_path

    app.config.from_mapping(
        SECRET_KEY=os.getenv("FLASK_SECRET_KEY") or secrets.token_hex(32),
        DATABASE_PATH=str(db_path),
        GEMINI_API_KEY=os.getenv("GEMINI_API_KEY", ""),
        GEMINI_MODEL=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        MAX_CONTENT_LENGTH=1 * 1024 * 1024,  # 1 MB limit
    )

    if test_config:
        app.config.update(test_config)

    database.init_app(app)

    # Register Blueprints
    app.register_blueprint(public_bp)
    app.register_blueprint(chat_bp)
    app.register_blueprint(admin_bp)

    @app.context_processor
    def inject_globals():
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_hex(32)
        return {"csrf_token": session["csrf_token"]}

    @app.route("/favicon.ico")
    def favicon():
        return "", 204

    @app.errorhandler(404)
    def not_found(error):
        return render_template("404.html"), 404

    @app.errorhandler(500)
    def server_error(error):
        return render_template("500.html"), 500

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)

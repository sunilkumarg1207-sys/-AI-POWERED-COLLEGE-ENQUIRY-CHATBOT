"""Chat blueprint: chat API, history, clear chat, and report unanswered question."""

import time
import uuid
from collections import defaultdict
from flask import Blueprint, current_app, jsonify, request, session
from db import get_db
from services.gemini_service import generate_chat_reply
from services.retrieval import detect_language, retrieve_context

chat_bp = Blueprint("chat", __name__, url_prefix="/api/chat")

# Simple in-memory rate limiter: max 20 requests per 60 seconds per IP
_rate_buckets: dict[str, list[float]] = defaultdict(list)
RATE_LIMIT_MAX = 20
RATE_LIMIT_WINDOW = 60


def _is_rate_limited(key: str) -> bool:
    now = time.time()
    bucket = [t for t in _rate_buckets[key] if now - t < RATE_LIMIT_WINDOW]
    _rate_buckets[key] = bucket
    if len(bucket) >= RATE_LIMIT_MAX:
        return True
    bucket.append(now)
    return False


def _get_session_id() -> str:
    if "chat_session_id" not in session:
        session["chat_session_id"] = str(uuid.uuid4())
    return session["chat_session_id"]


@chat_bp.route("/history", methods=["GET"])
def get_history():
    """Return non-hidden chat messages for the current anonymous session."""
    sid = _get_session_id()
    db = get_db()
    rows = db.execute(
        """
        SELECT id, role, message, language, found, created_at
        FROM chat_history
        WHERE session_id = ? AND is_hidden = 0
        ORDER BY id ASC
        """,
        (sid,),
    ).fetchall()
    return jsonify({"session_id": sid, "messages": [dict(r) for r in rows]})


@chat_bp.route("", methods=["POST"])
def send_message():
    """Handle a user chat message, retrieve DB context, call Gemini or fallback, and log."""
    ip = request.remote_addr or "unknown"
    if _is_rate_limited(f"chat:{ip}"):
        return jsonify({"error": "Too many messages. Please wait a minute before trying again."}), 429

    payload = request.get_json(silent=True) or {}
    message = (payload.get("message") or "").strip()
    preferred_lang = payload.get("language")

    if not message:
        return jsonify({"error": "Please enter a question."}), 400
    if len(message) > 500:
        return jsonify({"error": "Message must be 500 characters or fewer."}), 400

    language = detect_language(message, preferred_lang if preferred_lang in ("en", "ta") else None)
    sid = _get_session_id()
    db = get_db()

    # Retrieve relevant database records and generate reply
    retrieval = retrieve_context(db, message)
    reply = generate_chat_reply(
        question=message,
        retrieval=retrieval,
        language=language,
        api_key=current_app.config.get("GEMINI_API_KEY", ""),
        model_name=current_app.config.get("GEMINI_MODEL", "gemini-2.5-flash"),
    )

    found_int = 1 if reply["found"] else 0

    # Save user and assistant messages
    db.execute(
        "INSERT INTO chat_history (session_id, role, message, language, found) VALUES (?, 'user', ?, ?, ?)",
        (sid, message, language, found_int),
    )
    db.execute(
        "INSERT INTO chat_history (session_id, role, message, language, found) VALUES (?, 'assistant', ?, ?, ?)",
        (sid, reply["answer"], language, found_int),
    )

    # Automatically log unanswered questions
    if not reply["found"]:
        db.execute(
            """
            INSERT INTO unanswered_questions (session_id, question, language, source, status)
            VALUES (?, ?, ?, 'auto', 'Open')
            """,
            (sid, message, language),
        )

    db.commit()

    return jsonify(
        {
            "answer": reply["answer"],
            "found": reply["found"],
            "follow_ups": reply["follow_ups"],
            "language": language,
            "mode": reply["mode"],
        }
    )


@chat_bp.route("/clear", methods=["POST"])
def clear_chat():
    """Hide all messages in the current session from the user."""
    sid = _get_session_id()
    db = get_db()
    db.execute("UPDATE chat_history SET is_hidden = 1 WHERE session_id = ?", (sid,))
    db.commit()
    return jsonify({"ok": True})


@chat_bp.route("/report", methods=["POST"])
def report_unanswered():
    """Manually report a question the user feels was unanswered."""
    payload = request.get_json(silent=True) or {}
    question = (payload.get("question") or "").strip()
    language = payload.get("language") if payload.get("language") in ("en", "ta") else "en"

    if not question:
        return jsonify({"error": "No question provided to report."}), 400
    if len(question) > 500:
        return jsonify({"error": "Question must be 500 characters or fewer."}), 400

    sid = _get_session_id()
    db = get_db()
    db.execute(
        """
        INSERT INTO unanswered_questions (session_id, question, language, source, status)
        VALUES (?, ?, ?, 'reported', 'Open')
        """,
        (sid, question, language),
    )
    db.commit()
    return jsonify({"ok": True, "message": "Thank you! This question has been reported for the college office."})

"""Basic automated tests covering the acceptance checklist."""

import sqlite3
from pathlib import Path
import pytest
from werkzeug.security import generate_password_hash

from app import create_app
from services.gemini_service import FALLBACK_EN, FALLBACK_TA

BASE_DIR = Path(__file__).resolve().parent.parent


@pytest.fixture
def client(tmp_path):
    db_file = tmp_path / "test.db"
    conn = sqlite3.connect(db_file)
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.executescript((BASE_DIR / "schema.sql").read_text(encoding="utf-8"))
    conn.executescript((BASE_DIR / "seed.sql").read_text(encoding="utf-8"))
    conn.execute(
        "INSERT INTO admin_users (username, password_hash) VALUES (?, ?)",
        ("admin", generate_password_hash("StrongPass123")),
    )
    conn.commit()
    conn.close()

    app = create_app(
        {
            "TESTING": True,
            "DATABASE_PATH": str(db_file),
            "GEMINI_API_KEY": "",  # Force offline fallback mode
            "SECRET_KEY": "test-secret",
        }
    )
    with app.test_client() as test_client:
        yield test_client


def test_homepage_and_chat_page(client):
    assert client.get("/").status_code == 200
    assert b"Sample College of Engineering" in client.get("/").data
    assert client.get("/chat").status_code == 200


def test_admin_requires_login(client):
    res = client.get("/admin/", follow_redirects=False)
    assert res.status_code == 302
    assert "/admin/login" in res.headers["Location"]


def test_offline_fee_question_and_unknown_fallback(client):
    # Known fee question (offline fallback)
    res = client.post("/api/chat", json={"message": "What is the annual fee for B.E. CSE?", "language": "en"})
    assert res.status_code == 200
    data = res.get_json()
    assert data["found"] is True
    assert "80,000" in data["answer"]

    # Ambiguous fee question asks clarifying question
    res_amb = client.post("/api/chat", json={"message": "fees", "language": "en"})
    assert res_amb.status_code == 200
    assert "Which course" in res_amb.get_json()["answer"]

    # Unknown question returns exact English fallback
    res_unk = client.post("/api/chat", json={"message": "zzzzunknownxyzquestion", "language": "en"})
    assert res_unk.status_code == 200
    unk_data = res_unk.get_json()
    assert unk_data["found"] is False
    assert unk_data["answer"] == FALLBACK_EN

    # Unknown Tamil question returns exact Tamil fallback
    res_ta_unk = client.post("/api/chat", json={"message": "அறியாதகேள்விxyz", "language": "ta"})
    assert res_ta_unk.status_code == 200
    assert res_ta_unk.get_json()["answer"] == FALLBACK_TA


def test_tamil_fee_question_finds_english_record(client):
    res = client.post("/api/chat", json={"message": "CSE கட்டணம் என்ன?", "language": "ta"})
    assert res.status_code == 200
    data = res.get_json()
    assert data["found"] is True
    assert "80,000" in data["answer"]


def test_chat_history_clear_and_report(client):
    client.post("/api/chat", json={"message": "What scholarships are available?", "language": "en"})
    hist = client.get("/api/chat/history").get_json()
    assert len(hist["messages"]) == 2

    client.post("/api/chat/clear")
    hist_after = client.get("/api/chat/history").get_json()
    assert len(hist_after["messages"]) == 0

    rep = client.post("/api/chat/report", json={"question": "When is the next fest?", "language": "en"})
    assert rep.status_code == 200
    assert rep.get_json()["ok"] is True


def test_search_and_404(client):
    res = client.get("/api/search?q=hostel")
    assert res.status_code == 200
    assert len(res.get_json()["faqs"]) >= 1
    assert client.get("/does-not-exist").status_code == 404
    assert client.get("/favicon.ico").status_code == 204


def test_admin_login_and_unanswered_logged(client):
    # Unknown question should be auto-logged into unanswered_questions
    client.post("/api/chat", json={"message": "totallyunknownitem999", "language": "en"})

    # Fetch login page to get CSRF token
    login_page = client.get("/admin/login")
    assert login_page.status_code == 200
    with client.session_transaction() as sess:
        csrf = sess["csrf_token"]

    res = client.post(
        "/admin/login",
        data={"username": "admin", "password": "StrongPass123", "csrf_token": csrf},
        follow_redirects=True,
    )
    assert res.status_code == 200
    assert b"Dashboard Overview" in res.data

    unanswered_page = client.get("/admin/unanswered")
    assert unanswered_page.status_code == 200
    assert b"totallyunknownitem999" in unanswered_page.data


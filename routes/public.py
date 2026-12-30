"""Public blueprint: homepage, course/FAQ search, and enquiry form."""

import secrets
from flask import Blueprint, flash, jsonify, redirect, render_template, request, session, url_for
from db import get_college_info_map, get_db

public_bp = Blueprint("public", __name__)


def ensure_csrf_token() -> str:
    """Get or create a CSRF token stored in the user's Flask session."""
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)
    return session["csrf_token"]


@public_bp.route("/")
def index():
    """Render the Sample College of Engineering homepage."""
    db = get_db()
    info = get_college_info_map()
    departments = db.execute("SELECT * FROM departments ORDER BY name").fetchall()
    courses = db.execute(
        """
        SELECT c.*, d.name AS department_name, d.code AS department_code,
               f.total_fee, f.tuition_fee, f.exam_fee, f.other_fees, f.academic_year
        FROM courses c
        JOIN departments d ON c.department_id = d.id
        LEFT JOIN fee_details f ON f.course_id = c.id
        ORDER BY c.degree_level, c.name
        """
    ).fetchall()
    scholarships = db.execute("SELECT * FROM scholarships ORDER BY name").fetchall()
    hostels = db.execute("SELECT * FROM hostel_info ORDER BY hostel_type").fetchall()
    routes = db.execute("SELECT * FROM transport_routes ORDER BY route_number").fetchall()
    placements = db.execute(
        """
        SELECT p.*, d.name AS department_name, d.code AS department_code
        FROM placements p
        LEFT JOIN departments d ON p.department_id = d.id
        ORDER BY p.placement_percentage DESC
        """
    ).fetchall()
    faqs = db.execute("SELECT * FROM faqs ORDER BY category, id").fetchall()

    return render_template(
        "index.html",
        info=info,
        departments=departments,
        courses=courses,
        scholarships=scholarships,
        hostels=hostels,
        routes=routes,
        placements=placements,
        faqs=faqs,
        csrf_token=ensure_csrf_token(),
    )


@public_bp.route("/chat")
def chat_page():
    """Render the full-page chat interface."""
    info = get_college_info_map()
    return render_template("chat.html", info=info, csrf_token=ensure_csrf_token())


@public_bp.route("/api/search")
def search():
    """Search across courses and FAQs."""
    query = (request.args.get("q") or "").strip()
    db = get_db()
    if not query:
        courses = db.execute(
            "SELECT id, name, degree_level, duration_years, intake, eligibility FROM courses ORDER BY name"
        ).fetchall()
        faqs = db.execute(
            "SELECT id, category, question, answer FROM faqs ORDER BY category, id"
        ).fetchall()
    else:
        like = f"%{query}%"
        courses = db.execute(
            """
            SELECT id, name, degree_level, duration_years, intake, eligibility
            FROM courses
            WHERE name LIKE ? OR description LIKE ? OR eligibility LIKE ?
            ORDER BY name
            """,
            (like, like, like),
        ).fetchall()
        faqs = db.execute(
            """
            SELECT id, category, question, answer
            FROM faqs
            WHERE question LIKE ? OR answer LIKE ? OR category LIKE ? OR keywords LIKE ?
            ORDER BY category, id
            """,
            (like, like, like, like),
        ).fetchall()

    return jsonify(
        {
            "query": query,
            "courses": [dict(c) for c in courses],
            "faqs": [dict(f) for f in faqs],
        }
    )


@public_bp.route("/enquiry", methods=["POST"])
def submit_enquiry():
    """Validate and save a student enquiry from the contact form."""
    token = request.form.get("csrf_token") or request.headers.get("X-CSRF-Token", "")
    if not token or token != session.get("csrf_token"):
        flash("Security check failed. Please refresh the page and try again.", "danger")
        return redirect(url_for("public.index") + "#enquiry")

    name = (request.form.get("name") or "").strip()
    contact = (request.form.get("contact") or "").strip()
    subject = (request.form.get("subject") or "").strip()
    message = (request.form.get("message") or "").strip()

    if not name or not contact or not subject or not message:
        flash("Please fill in all required fields in the enquiry form.", "danger")
        return redirect(url_for("public.index") + "#enquiry")

    if len(name) > 100 or len(contact) > 120 or len(subject) > 150 or len(message) > 1500:
        flash("One or more fields exceed the allowed length.", "danger")
        return redirect(url_for("public.index") + "#enquiry")

    db = get_db()
    db.execute(
        """
        INSERT INTO student_enquiries (name, contact, subject, message, status)
        VALUES (?, ?, ?, ?, 'New')
        """,
        (name, contact, subject, message),
    )
    db.commit()
    flash("Thank you! Your enquiry has been submitted. Our college office will respond soon.", "success")
    return redirect(url_for("public.index") + "#enquiry")

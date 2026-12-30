"""Admin blueprint: login, logout, password change, CRUD, enquiries, unanswered, and stats."""

import functools
import secrets
import time
from collections import defaultdict
from datetime import datetime, timedelta
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash
from db import get_db

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")

# Simple in-memory login rate limiter: max 8 attempts per 5 minutes per IP
_login_buckets: dict[str, list[float]] = defaultdict(list)


def _is_login_limited(ip: str) -> bool:
    now = time.time()
    bucket = [t for t in _login_buckets[ip] if now - t < 300]
    _login_buckets[ip] = bucket
    if len(bucket) >= 8:
        return True
    bucket.append(now)
    return False


def _verify_csrf() -> bool:
    token = request.form.get("csrf_token", "")
    return bool(token and token == session.get("csrf_token"))


def login_required(view):
    @functools.wraps(view)
    def wrapped(*args, **kwargs):
        if "admin_id" not in session:
            return redirect(url_for("admin.login"))
        return view(*args, **kwargs)
    return wrapped


# Metadata configuration for simple, readable CRUD screens
ENTITY_CONFIG = {
    "departments": {
        "title": "Departments",
        "table": "departments",
        "fields": [
            ("name", "Department Name", "text", True),
            ("code", "Code", "text", True),
            ("hod_name", "HOD Name", "text", True),
            ("description", "Description", "textarea", True),
        ],
        "columns": ["code", "name", "hod_name"],
    },
    "courses": {
        "title": "Courses",
        "table": "courses",
        "fields": [
            ("department_id", "Department", "select_dept", True),
            ("name", "Course Name", "text", True),
            ("degree_level", "Level (UG/PG/Diploma)", "select_level", True),
            ("duration_years", "Duration (Years)", "number", True),
            ("intake", "Intake Seats", "number", True),
            ("eligibility", "Eligibility", "textarea", True),
            ("description", "Description", "textarea", True),
        ],
        "columns": ["name", "degree_level", "duration_years", "intake"],
    },
    "fees": {
        "title": "Fee Details",
        "table": "fee_details",
        "fields": [
            ("course_id", "Course", "select_course", True),
            ("academic_year", "Academic Year", "text", True),
            ("tuition_fee", "Tuition Fee (INR)", "number", True),
            ("exam_fee", "Exam Fee (INR)", "number", True),
            ("other_fees", "Other Fees (INR)", "number", True),
            ("total_fee", "Total Fee (INR)", "number", True),
            ("notes", "Notes", "textarea", False),
        ],
        "columns": ["course_id", "academic_year", "tuition_fee", "total_fee"],
    },
    "scholarships": {
        "title": "Scholarships",
        "table": "scholarships",
        "fields": [
            ("name", "Scholarship Name", "text", True),
            ("eligibility", "Eligibility", "textarea", True),
            ("amount", "Amount / Benefit", "text", True),
            ("application_process", "Application Process", "textarea", True),
            ("deadline", "Deadline", "text", False),
        ],
        "columns": ["name", "amount", "deadline"],
    },
    "hostel": {
        "title": "Hostel Info",
        "table": "hostel_info",
        "fields": [
            ("hostel_type", "Hostel Type (Boys/Girls)", "text", True),
            ("room_types", "Room Types", "text", True),
            ("annual_fee", "Annual Fee (INR)", "number", True),
            ("mess_fee_per_month", "Mess Fee / Month (INR)", "number", True),
            ("facilities", "Facilities", "textarea", True),
            ("rules", "Rules", "textarea", True),
            ("warden_contact", "Warden Contact", "text", True),
        ],
        "columns": ["hostel_type", "annual_fee", "mess_fee_per_month", "warden_contact"],
    },
    "transport": {
        "title": "Transport Routes",
        "table": "transport_routes",
        "fields": [
            ("route_number", "Route Number", "text", True),
            ("route_name", "Route Name", "text", True),
            ("stops", "Stops", "textarea", True),
            ("departure_time", "Departure Time", "text", True),
            ("annual_fee", "Annual Fee (INR)", "number", True),
        ],
        "columns": ["route_number", "route_name", "departure_time", "annual_fee"],
    },
    "placements": {
        "title": "Placements",
        "table": "placements",
        "fields": [
            ("academic_year", "Academic Year", "text", True),
            ("department_id", "Department", "select_dept", False),
            ("placement_percentage", "Placement %", "number", True),
            ("highest_package", "Highest Package", "text", True),
            ("average_package", "Average Package", "text", True),
            ("top_recruiters", "Top Recruiters", "textarea", True),
            ("notes", "Notes", "textarea", False),
        ],
        "columns": ["academic_year", "placement_percentage", "highest_package", "average_package"],
    },
    "faqs": {
        "title": "FAQs",
        "table": "faqs",
        "fields": [
            ("category", "Category", "text", True),
            ("question", "Question", "text", True),
            ("answer", "Answer", "textarea", True),
            ("keywords", "Keywords (space separated)", "text", False),
        ],
        "columns": ["category", "question"],
    },
    "college_info": {
        "title": "Contact & College Info",
        "table": "college_info",
        "fields": [
            ("info_key", "Key", "text", True),
            ("info_label", "Label", "text", True),
            ("info_value", "Value", "textarea", True),
        ],
        "columns": ["info_key", "info_label", "info_value"],
    },
}


@admin_bp.route("/login", methods=["GET", "POST"])
def login():
    """Admin login page with Werkzeug password verification and rate limiting."""
    if "admin_id" in session:
        return redirect(url_for("admin.dashboard"))

    if request.method == "POST":
        if not _verify_csrf():
            flash("Invalid form token. Please try again.", "danger")
            return redirect(url_for("admin.login"))

        ip = request.remote_addr or "unknown"
        if _is_login_limited(ip):
            flash("Too many login attempts. Please wait 5 minutes.", "danger")
            return render_template("admin/login.html"), 429

        username = (request.form.get("username") or "").strip()
        password = request.form.get("password") or ""

        user = get_db().execute(
            "SELECT * FROM admin_users WHERE username = ?", (username,)
        ).fetchone()

        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["admin_id"] = user["id"]
            session["admin_username"] = user["username"]
            session["csrf_token"] = secrets.token_hex(32)
            flash(f"Welcome back, {user['username']}!", "success")
            return redirect(url_for("admin.dashboard"))

        flash("Invalid username or password.", "danger")

    return render_template("admin/login.html")


@admin_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    """Log out the current admin user."""
    if _verify_csrf():
        session.clear()
        flash("You have been logged out.", "success")
    return redirect(url_for("admin.login"))


@admin_bp.route("/")
@login_required
def dashboard():
    """Admin dashboard with 4 stat cards, 7-day chat chart, top questions, and recent enquiries."""
    db = get_db()
    total_chats = db.execute("SELECT COUNT(*) FROM chat_history WHERE role = 'user'").fetchone()[0]
    unanswered_count = db.execute("SELECT COUNT(*) FROM unanswered_questions WHERE status = 'Open'").fetchone()[0]
    new_enquiries = db.execute("SELECT COUNT(*) FROM student_enquiries WHERE status = 'New'").fetchone()[0]
    faq_count = db.execute("SELECT COUNT(*) FROM faqs").fetchone()[0]

    # Chats per day for last 7 days
    today = datetime.utcnow().date()
    days = []
    max_count = 1
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        d_str = d.strftime("%Y-%m-%d")
        cnt = db.execute(
            "SELECT COUNT(*) FROM chat_history WHERE role = 'user' AND substr(created_at, 1, 10) = ?",
            (d_str,),
        ).fetchone()[0]
        if cnt > max_count:
            max_count = cnt
        days.append({"label": d.strftime("%d %b"), "count": cnt})

    top_questions = db.execute(
        """
        SELECT message, COUNT(*) AS cnt
        FROM chat_history
        WHERE role = 'user'
        GROUP BY lower(trim(message))
        ORDER BY cnt DESC
        LIMIT 5
        """
    ).fetchall()

    recent_enquiries = db.execute(
        "SELECT * FROM student_enquiries ORDER BY id DESC LIMIT 5"
    ).fetchall()

    return render_template(
        "admin/dashboard.html",
        total_chats=total_chats,
        unanswered_count=unanswered_count,
        new_enquiries=new_enquiries,
        faq_count=faq_count,
        days=days,
        max_count=max_count,
        top_questions=top_questions,
        recent_enquiries=recent_enquiries,
    )


@admin_bp.route("/manage/<entity>")
@login_required
def manage_list(entity: str):
    """Generic CRUD list view for college data tables."""
    if entity not in ENTITY_CONFIG:
        flash("Unknown management section.", "danger")
        return redirect(url_for("admin.dashboard"))

    cfg = ENTITY_CONFIG[entity]
    db = get_db()
    rows = db.execute(f"SELECT * FROM {cfg['table']} ORDER BY id DESC").fetchall()
    departments = db.execute("SELECT id, name, code FROM departments ORDER BY name").fetchall()
    courses = db.execute("SELECT id, name FROM courses ORDER BY name").fetchall()
    course_map = {c["id"]: c["name"] for c in courses}

    return render_template(
        "admin/manage.html",
        entity=entity,
        cfg=cfg,
        rows=[dict(r) for r in rows],
        departments=departments,
        courses=courses,
        course_map=course_map,
    )


@admin_bp.route("/manage/<entity>/save", methods=["POST"])
@login_required
def manage_save(entity: str):
    """Create or update a record in the selected table."""
    if not _verify_csrf():
        flash("Security check failed. Please try again.", "danger")
        return redirect(url_for("admin.manage_list", entity=entity))
    if entity not in ENTITY_CONFIG:
        return redirect(url_for("admin.dashboard"))

    cfg = ENTITY_CONFIG[entity]
    record_id = request.form.get("id", "").strip()
    cols = []
    vals = []
    for field_name, label, ftype, required in cfg["fields"]:
        val = (request.form.get(field_name) or "").strip()
        if required and not val:
            flash(f"'{label}' is required.", "danger")
            return redirect(url_for("admin.manage_list", entity=entity))
        cols.append(field_name)
        vals.append(val if val != "" else None)

    db = get_db()
    try:
        if record_id:
            set_clause = ", ".join(f"{c} = ?" for c in cols) + ", updated_at = datetime('now')"
            db.execute(f"UPDATE {cfg['table']} SET {set_clause} WHERE id = ?", (*vals, record_id))
            flash(f"{cfg['title']} record updated.", "success")
        else:
            placeholders = ", ".join("?" for _ in cols)
            col_names = ", ".join(cols)
            db.execute(f"INSERT INTO {cfg['table']} ({col_names}) VALUES ({placeholders})", vals)
            flash(f"{cfg['title']} record added.", "success")
        db.commit()
    except Exception as exc:
        flash(f"Could not save record: {exc}", "danger")

    return redirect(url_for("admin.manage_list", entity=entity))


@admin_bp.route("/manage/<entity>/delete/<int:record_id>", methods=["POST"])
@login_required
def manage_delete(entity: str, record_id: int):
    """Delete a record from the selected table."""
    if not _verify_csrf():
        flash("Security check failed.", "danger")
        return redirect(url_for("admin.manage_list", entity=entity))
    if entity not in ENTITY_CONFIG:
        return redirect(url_for("admin.dashboard"))

    cfg = ENTITY_CONFIG[entity]
    db = get_db()
    db.execute(f"DELETE FROM {cfg['table']} WHERE id = ?", (record_id,))
    db.commit()
    flash("Record deleted.", "success")
    return redirect(url_for("admin.manage_list", entity=entity))


@admin_bp.route("/enquiries")
@login_required
def enquiries():
    """View student enquiries."""
    rows = get_db().execute("SELECT * FROM student_enquiries ORDER BY id DESC").fetchall()
    return render_template("admin/enquiries.html", enquiries=rows)


@admin_bp.route("/enquiries/<int:enq_id>/status", methods=["POST"])
@login_required
def update_enquiry_status(enq_id: int):
    """Update an enquiry's status (New, In progress, Resolved)."""
    if not _verify_csrf():
        flash("Security check failed.", "danger")
        return redirect(url_for("admin.enquiries"))

    status = request.form.get("status", "New")
    if status not in ("New", "In progress", "Resolved"):
        flash("Invalid status value.", "danger")
        return redirect(url_for("admin.enquiries"))

    db = get_db()
    db.execute(
        "UPDATE student_enquiries SET status = ?, updated_at = datetime('now') WHERE id = ?",
        (status, enq_id),
    )
    db.commit()
    flash("Enquiry status updated.", "success")
    return redirect(url_for("admin.enquiries"))


@admin_bp.route("/unanswered")
@login_required
def unanswered():
    """Review unanswered questions and convert them into FAQs."""
    rows = get_db().execute("SELECT * FROM unanswered_questions ORDER BY id DESC").fetchall()
    return render_template("admin/unanswered.html", items=rows)


@admin_bp.route("/unanswered/<int:item_id>/convert", methods=["POST"])
@login_required
def convert_unanswered(item_id: int):
    """Convert an unanswered question into a published FAQ."""
    if not _verify_csrf():
        flash("Security check failed.", "danger")
        return redirect(url_for("admin.unanswered"))

    category = (request.form.get("category") or "General").strip()
    question = (request.form.get("question") or "").strip()
    answer = (request.form.get("answer") or "").strip()
    keywords = (request.form.get("keywords") or "").strip()

    if not question or not answer:
        flash("Question and answer are required to create an FAQ.", "danger")
        return redirect(url_for("admin.unanswered"))

    db = get_db()
    try:
        db.execute(
            "INSERT INTO faqs (category, question, answer, keywords, is_sample) VALUES (?, ?, ?, ?, 0)",
            (category, question, answer, keywords),
        )
        db.execute(
            "UPDATE unanswered_questions SET status = 'Converted', updated_at = datetime('now') WHERE id = ?",
            (item_id,),
        )
        db.commit()
        flash("Converted into an FAQ successfully!", "success")
    except Exception as exc:
        flash(f"Could not convert to FAQ: {exc}", "danger")

    return redirect(url_for("admin.unanswered"))


@admin_bp.route("/unanswered/<int:item_id>/dismiss", methods=["POST"])
@login_required
def dismiss_unanswered(item_id: int):
    """Mark an unanswered question as dismissed."""
    if not _verify_csrf():
        flash("Security check failed.", "danger")
        return redirect(url_for("admin.unanswered"))
    db = get_db()
    db.execute(
        "UPDATE unanswered_questions SET status = 'Dismissed', updated_at = datetime('now') WHERE id = ?",
        (item_id,),
    )
    db.commit()
    flash("Question dismissed.", "success")
    return redirect(url_for("admin.unanswered"))


@admin_bp.route("/password", methods=["GET", "POST"])
@login_required
def change_password():
    """Change the currently logged-in admin user's password."""
    if request.method == "POST":
        if not _verify_csrf():
            flash("Security check failed.", "danger")
            return redirect(url_for("admin.change_password"))

        current_pw = request.form.get("current_password") or ""
        new_pw = request.form.get("new_password") or ""
        confirm_pw = request.form.get("confirm_password") or ""

        if len(new_pw) < 8:
            flash("New password must be at least 8 characters long.", "danger")
            return redirect(url_for("admin.change_password"))
        if new_pw != confirm_pw:
            flash("New passwords do not match.", "danger")
            return redirect(url_for("admin.change_password"))

        db = get_db()
        user = db.execute("SELECT * FROM admin_users WHERE id = ?", (session["admin_id"],)).fetchone()
        if not user or not check_password_hash(user["password_hash"], current_pw):
            flash("Current password is incorrect.", "danger")
            return redirect(url_for("admin.change_password"))

        db.execute(
            "UPDATE admin_users SET password_hash = ?, updated_at = datetime('now') WHERE id = ?",
            (generate_password_hash(new_pw), user["id"]),
        )
        db.commit()
        flash("Password changed successfully.", "success")
        return redirect(url_for("admin.dashboard"))

    return render_template("admin/password.html")

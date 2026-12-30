"""Keyword-based SQLite retrieval with Tamil-to-English keyword mapping."""

import re

TAMIL_UNICODE_RE = re.compile(r"[\u0B80-\u0BFF]")

# Map common Tamil enquiry terms to English search keywords
TAMIL_TO_ENGLISH = {
    "கட்டணம்": "fee fees tuition",
    "பீஸ்": "fee fees tuition",
    "சேர்க்கை": "admission apply",
    "அட்மிஷன்": "admission apply",
    "விண்ணப்பம்": "apply admission form",
    "கடைசி தேதி": "deadline last date admission",
    "தேதி": "date deadline",
    "தகுதி": "eligibility criteria",
    "பாடநெறி": "course courses program",
    "படிப்பு": "course courses degree",
    "துறை": "department",
    "விடுதி": "hostel room mess",
    "ஹாஸ்டல்": "hostel room mess",
    "பேருந்து": "bus transport route",
    "பஸ்": "bus transport route",
    "போக்குவரத்து": "transport bus route",
    "வேலைவாய்ப்பு": "placement job package",
    "பிளேஸ்மென்ட்": "placement job package",
    "பயிற்சி": "internship training",
    "உதவித்தொகை": "scholarship waiver",
    "ஸ்காலர்ஷிப்": "scholarship waiver",
    "தொடர்பு": "contact phone email office",
    "தொலைபேசி": "phone contact",
    "மின்னஞ்சல்": "email contact",
    "முகவரி": "address location",
    "நேரம்": "office hours timing",
    "கணினி": "cse computer science",
    "மின்னணு": "ece electronics",
    "இயந்திர": "mech mechanical",
    "சிவில்": "civil",
}

STOP_WORDS = {
    "a", "an", "the", "is", "are", "was", "were", "what", "which", "who", "whom",
    "when", "where", "why", "how", "do", "does", "did", "can", "could", "will",
    "would", "shall", "should", "in", "on", "at", "to", "for", "of", "with",
    "about", "tell", "me", "please", "give", "info", "information", "college",
    "sample", "engineering", "i", "my", "you", "your", "there", "any", "and",
    "or", "be", "have", "has", "it", "this", "that",
}

TOPIC_SYNONYMS = {
    "fee": ["fee", "fees", "tuition", "cost", "payment", "instalment", "installment"],
    "admission": ["admission", "admissions", "apply", "enroll", "enrol", "join", "procedure", "deadline", "document"],
    "course": ["course", "courses", "program", "programs", "degree", "branch", "branches", "duration", "intake", "cse", "ece", "mech", "civil", "ai", "ds"],
    "scholarship": ["scholarship", "scholarships", "waiver", "concession", "grant", "merit", "first graduate", "sports"],
    "hostel": ["hostel", "hostels", "room", "mess", "accommodation", "warden", "boys", "girls"],
    "transport": ["transport", "bus", "buses", "route", "routes", "shuttle"],
    "placement": ["placement", "placements", "job", "salary", "package", "lpa", "recruiter", "recruiters", "internship", "internships"],
    "contact": ["contact", "phone", "email", "address", "office", "hours", "timing", "call"],
}


def detect_language(text: str, preferred: str | None = None) -> str:
    """Return 'ta' or 'en', respecting an explicit user toggle override."""
    if preferred in ("en", "ta"):
        return preferred
    if TAMIL_UNICODE_RE.search(text or ""):
        return "ta"
    return "en"


def extract_keywords(query: str) -> list[str]:
    """Extract lowercase English keywords, translating common Tamil terms first."""
    lowered = query.lower()
    expanded_parts = [lowered]

    for ta_phrase, en_words in TAMIL_TO_ENGLISH.items():
        if ta_phrase in query:
            expanded_parts.append(en_words)

    combined = " ".join(expanded_parts)
    # Keep ASCII alphanumeric tokens and Tamil tokens
    tokens = re.findall(r"[a-z0-9]+|[\u0B80-\u0BFF]+", combined)
    keywords = []
    for tok in tokens:
        if len(tok) < 2:
            continue
        if tok in STOP_WORDS:
            continue
        if tok not in keywords:
            keywords.append(tok)
    return keywords


def _score_text(text: str, keywords: list[str]) -> int:
    if not text or not keywords:
        return 0
    lowered = text.lower()
    score = 0
    for kw in keywords:
        if kw in lowered:
            score += 2
    return score


def is_ambiguous_fee_query(query: str, keywords: list[str]) -> bool:
    """Check if the user only asked about fees without naming a course/hostel/bus."""
    fee_terms = {"fee", "fees", "tuition", "cost"}
    specific_terms = {"cse", "computer", "ai", "ds", "data", "ece", "electronics", "mech", "mechanical", "civil", "pg", "m.e", "me", "hostel", "bus", "transport", "instalment", "installment"}
    has_fee = any(k in fee_terms for k in keywords)
    has_specific = any(k in specific_terms for k in keywords)
    if has_fee and not has_specific and len(keywords) <= 2:
        return True
    return False


def retrieve_context(db, query: str) -> dict:
    """Retrieve only relevant database records for the given user query."""
    keywords = extract_keywords(query)
    if not keywords:
        return {"keywords": [], "items": [], "context_text": "", "best_faq": None}

    items = []
    scored_faqs = []

    # 1. Search FAQs
    for row in db.execute("SELECT category, question, answer, keywords FROM faqs").fetchall():
        hay = f"{row['category']} {row['question']} {row['answer']} {row['keywords']}"
        score = _score_text(hay, keywords)
        if score > 0:
            scored_faqs.append((score, dict(row)))
    scored_faqs.sort(key=lambda x: x[0], reverse=True)
    for score, faq in scored_faqs[:4]:
        items.append({"type": "FAQ", "score": score, "text": f"Q: {faq['question']}\nA: {faq['answer']}", "raw": faq})

    # 2. Check active topics
    active_topics = set()
    for topic, syns in TOPIC_SYNONYMS.items():
        if any(k in syns or any(s in k for s in syns) for k in keywords):
            active_topics.add(topic)

    # 3. Search Departments & Courses
    if active_topics & {"course", "fee", "admission"} or any(k in {"cse", "ece", "mech", "civil", "ai", "ds", "department", "hod"} for k in keywords):
        for row in db.execute(
            """
            SELECT c.name, c.degree_level, c.duration_years, c.intake, c.eligibility, c.description,
                   d.name AS dept_name, d.code AS dept_code, d.hod_name,
                   f.academic_year, f.tuition_fee, f.exam_fee, f.other_fees, f.total_fee, f.notes AS fee_notes
            FROM courses c
            JOIN departments d ON c.department_id = d.id
            LEFT JOIN fee_details f ON f.course_id = c.id
            """
        ).fetchall():
            hay = f"{row['name']} {row['dept_name']} {row['dept_code']} {row['degree_level']} {row['eligibility']} {row['description']}"
            score = _score_text(hay, keywords)
            if "fee" in active_topics or "course" in active_topics:
                score += 1
            if score > 0:
                fee_str = ""
                if row["total_fee"] is not None:
                    fee_str = (
                        f" | Fee ({row['academic_year']}): Total INR {row['total_fee']:,.0f} "
                        f"(Tuition INR {row['tuition_fee']:,.0f}, Exam INR {row['exam_fee']:,.0f}, Other INR {row['other_fees']:,.0f})"
                    )
                text = (
                    f"Course: {row['name']} ({row['degree_level']}, {row['duration_years']} yrs, Intake: {row['intake']}, "
                    f"Dept: {row['dept_name']}, HOD: {row['hod_name']}). "
                    f"Eligibility: {row['eligibility']}{fee_str}"
                )
                items.append({"type": "Course/Fee", "score": score, "text": text, "raw": dict(row)})

    # 4. Scholarships
    if "scholarship" in active_topics:
        for row in db.execute("SELECT name, eligibility, amount, application_process, deadline FROM scholarships").fetchall():
            text = (
                f"Scholarship: {row['name']} | Amount: {row['amount']} | "
                f"Eligibility: {row['eligibility']} | Process: {row['application_process']} | Deadline: {row['deadline']}"
            )
            items.append({"type": "Scholarship", "score": 3 + _score_text(text, keywords), "text": text, "raw": dict(row)})

    # 5. Hostel
    if "hostel" in active_topics:
        for row in db.execute("SELECT * FROM hostel_info").fetchall():
            text = (
                f"{row['hostel_type']} Hostel: Rooms: {row['room_types']} | "
                f"Annual fee: INR {row['annual_fee']:,.0f} | Mess: INR {row['mess_fee_per_month']:,.0f}/month | "
                f"Facilities: {row['facilities']} | Rules: {row['rules']} | Warden: {row['warden_contact']}"
            )
            items.append({"type": "Hostel", "score": 3 + _score_text(text, keywords), "text": text, "raw": dict(row)})

    # 6. Transport
    if "transport" in active_topics:
        for row in db.execute("SELECT * FROM transport_routes").fetchall():
            text = (
                f"Bus Route {row['route_number']} ({row['route_name']}): Stops: {row['stops']} | "
                f"Departure: {row['departure_time']} | Annual fee: INR {row['annual_fee']:,.0f}"
            )
            items.append({"type": "Transport", "score": 3 + _score_text(text, keywords), "text": text, "raw": dict(row)})

    # 7. Placements
    if "placement" in active_topics:
        for row in db.execute(
            """
            SELECT p.*, d.name AS dept_name, d.code AS dept_code
            FROM placements p
            LEFT JOIN departments d ON p.department_id = d.id
            """
        ).fetchall():
            text = (
                f"Placements ({row['academic_year']}, {row['dept_name'] or 'All'}): "
                f"{row['placement_percentage']}% placed | Highest: {row['highest_package']} | "
                f"Average: {row['average_package']} | Recruiters: {row['top_recruiters']}"
            )
            items.append({"type": "Placement", "score": 3 + _score_text(text, keywords), "text": text, "raw": dict(row)})

    # 8. College Contact Info
    if "contact" in active_topics or "admission" in active_topics:
        for row in db.execute("SELECT info_label, info_value FROM college_info").fetchall():
            text = f"{row['info_label']}: {row['info_value']}"
            items.append({"type": "CollegeInfo", "score": 2 + _score_text(text, keywords), "text": text, "raw": dict(row)})

    items.sort(key=lambda x: x["score"], reverse=True)
    top_items = items[:8]
    context_text = "\n\n".join(f"[{it['type']}]\n{it['text']}" for it in top_items)
    best_faq = scored_faqs[0][1] if scored_faqs and scored_faqs[0][0] >= 2 else None

    return {
        "keywords": keywords,
        "items": top_items,
        "context_text": context_text,
        "best_faq": best_faq,
    }

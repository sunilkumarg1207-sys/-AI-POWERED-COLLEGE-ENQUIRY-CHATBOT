-- Schema for Sample College of Engineering - AI-Powered College Enquiry Chatbot
-- All tables use primary keys, foreign keys, constraints, and timestamps.

PRAGMA foreign_keys = ON;

-- 1. Admin users
CREATE TABLE IF NOT EXISTS admin_users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- 2. Departments
CREATE TABLE IF NOT EXISTS departments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    code TEXT NOT NULL UNIQUE,
    hod_name TEXT NOT NULL,
    description TEXT NOT NULL,
    is_sample INTEGER NOT NULL DEFAULT 1 CHECK (is_sample IN (0, 1)),
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- 3. Courses
CREATE TABLE IF NOT EXISTS courses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    department_id INTEGER NOT NULL,
    name TEXT NOT NULL UNIQUE,
    degree_level TEXT NOT NULL CHECK (degree_level IN ('UG', 'PG', 'Diploma')),
    duration_years INTEGER NOT NULL CHECK (duration_years > 0),
    intake INTEGER NOT NULL CHECK (intake > 0),
    eligibility TEXT NOT NULL,
    description TEXT NOT NULL,
    is_sample INTEGER NOT NULL DEFAULT 1 CHECK (is_sample IN (0, 1)),
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (department_id) REFERENCES departments (id) ON DELETE CASCADE
);

-- 4. Fee details
CREATE TABLE IF NOT EXISTS fee_details (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    course_id INTEGER NOT NULL,
    academic_year TEXT NOT NULL,
    tuition_fee REAL NOT NULL CHECK (tuition_fee >= 0),
    exam_fee REAL NOT NULL DEFAULT 0 CHECK (exam_fee >= 0),
    other_fees REAL NOT NULL DEFAULT 0 CHECK (other_fees >= 0),
    total_fee REAL NOT NULL CHECK (total_fee >= 0),
    notes TEXT,
    is_sample INTEGER NOT NULL DEFAULT 1 CHECK (is_sample IN (0, 1)),
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE (course_id, academic_year),
    FOREIGN KEY (course_id) REFERENCES courses (id) ON DELETE CASCADE
);

-- 5. Scholarships
CREATE TABLE IF NOT EXISTS scholarships (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    eligibility TEXT NOT NULL,
    amount TEXT NOT NULL,
    application_process TEXT NOT NULL,
    deadline TEXT,
    is_sample INTEGER NOT NULL DEFAULT 1 CHECK (is_sample IN (0, 1)),
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- 6. Hostel information
CREATE TABLE IF NOT EXISTS hostel_info (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    hostel_type TEXT NOT NULL UNIQUE CHECK (hostel_type IN ('Boys', 'Girls')),
    room_types TEXT NOT NULL,
    annual_fee REAL NOT NULL CHECK (annual_fee >= 0),
    mess_fee_per_month REAL NOT NULL DEFAULT 0 CHECK (mess_fee_per_month >= 0),
    facilities TEXT NOT NULL,
    rules TEXT NOT NULL,
    warden_contact TEXT NOT NULL,
    is_sample INTEGER NOT NULL DEFAULT 1 CHECK (is_sample IN (0, 1)),
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- 7. Transport routes
CREATE TABLE IF NOT EXISTS transport_routes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    route_number TEXT NOT NULL UNIQUE,
    route_name TEXT NOT NULL,
    stops TEXT NOT NULL,
    departure_time TEXT NOT NULL,
    annual_fee REAL NOT NULL CHECK (annual_fee >= 0),
    is_sample INTEGER NOT NULL DEFAULT 1 CHECK (is_sample IN (0, 1)),
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- 8. Placements
CREATE TABLE IF NOT EXISTS placements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    academic_year TEXT NOT NULL,
    department_id INTEGER,
    placement_percentage REAL NOT NULL CHECK (placement_percentage >= 0 AND placement_percentage <= 100),
    highest_package TEXT NOT NULL,
    average_package TEXT NOT NULL,
    top_recruiters TEXT NOT NULL,
    notes TEXT,
    is_sample INTEGER NOT NULL DEFAULT 1 CHECK (is_sample IN (0, 1)),
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (department_id) REFERENCES departments (id) ON DELETE SET NULL
);

-- 9. College contact & general info
CREATE TABLE IF NOT EXISTS college_info (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    info_key TEXT NOT NULL UNIQUE,
    info_label TEXT NOT NULL,
    info_value TEXT NOT NULL,
    is_sample INTEGER NOT NULL DEFAULT 1 CHECK (is_sample IN (0, 1)),
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- 10. FAQs
CREATE TABLE IF NOT EXISTS faqs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category TEXT NOT NULL,
    question TEXT NOT NULL UNIQUE,
    answer TEXT NOT NULL,
    keywords TEXT NOT NULL DEFAULT '',
    is_sample INTEGER NOT NULL DEFAULT 1 CHECK (is_sample IN (0, 1)),
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- 11. Student enquiries submitted via contact form
CREATE TABLE IF NOT EXISTS student_enquiries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    contact TEXT NOT NULL,
    subject TEXT NOT NULL,
    message TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'New' CHECK (status IN ('New', 'In progress', 'Resolved')),
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- 12. Chat history tied to anonymous session ID
CREATE TABLE IF NOT EXISTS chat_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
    message TEXT NOT NULL,
    language TEXT NOT NULL DEFAULT 'en' CHECK (language IN ('en', 'ta')),
    found INTEGER NOT NULL DEFAULT 1 CHECK (found IN (0, 1)),
    is_hidden INTEGER NOT NULL DEFAULT 0 CHECK (is_hidden IN (0, 1)),
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_chat_history_session ON chat_history (session_id);
CREATE INDEX IF NOT EXISTS idx_chat_history_created ON chat_history (created_at);

-- 13. Unanswered questions (auto-logged or reported by users)
CREATE TABLE IF NOT EXISTS unanswered_questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT,
    question TEXT NOT NULL,
    language TEXT NOT NULL DEFAULT 'en' CHECK (language IN ('en', 'ta')),
    source TEXT NOT NULL DEFAULT 'auto' CHECK (source IN ('auto', 'reported')),
    status TEXT NOT NULL DEFAULT 'Open' CHECK (status IN ('Open', 'Converted', 'Dismissed')),
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

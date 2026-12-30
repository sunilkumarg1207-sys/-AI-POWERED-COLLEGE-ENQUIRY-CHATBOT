# AI-Powered College Enquiry Chatbot

A beginner-friendly, full-stack **College Enquiry Chatbot** web application built with **Flask**, **SQLite**, **Bootstrap 5**, vanilla **JavaScript**, and the official **Google Gen AI Python SDK (`google-genai`)**.

> **Sample Data Notice:** All college details belong to the fictional **Sample College of Engineering** and are clearly labeled as sample data for demonstration only.

## Features
- **Bilingual AI Assistant (`EN | தமிழ்`)**: Answers questions about admissions, courses, fees, scholarships, hostel, transport, placements, internships, and contacts using grounded database context.
- **Offline Fallback**: Works even without a `GEMINI_API_KEY` by searching the SQLite database and FAQs.
- **Floating & Full-Page Chat**: `380 × 600px` floating panel on desktop, full-screen on mobile (`< 576px`), and standalone at `/chat`.
- **Chat Controls**: Quick question chips, 2–3 follow-up suggestions, anonymous session chat history, **Clear chat**, and **Report unanswered question**.
- **Public Portal**: Responsive homepage with topic cards, department/course table, searchable FAQ accordion, and enquiry form.
- **Admin Dashboard**: Login/logout, password change, CSRF protection, CRUD modals for all college tables, enquiry status management, unanswered question review with **Convert to FAQ**, 7-day chat chart, and top questions.

## Installation & Setup

### 1. Clone the repository
```bash
git clone <your-repo-url>
cd -AI-POWERED-COLLEGE-ENQUIRY-CHATBOT
```

### 2. Create a virtual environment & install dependencies
**Linux / macOS:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Configure environment variables
**Linux / macOS:**
```bash
cp .env.example .env
```
**Windows:**
```powershell
copy .env.example .env
```
Edit `.env` and set `FLASK_SECRET_KEY`. Optionally add your `GEMINI_API_KEY` (leave blank to run in offline FAQ/database search mode).

### 4. Initialize the database & create the first admin user
```bash
python init_db.py
python create_admin.py
```

### 5. Run the app
```bash
python app.py
```
Open `http://127.0.0.1:5000` in your browser.
- Standalone chat: `http://127.0.0.1:5000/chat`
- Admin login: `http://127.0.0.1:5000/admin/login`

## Running Tests
```bash
pytest
```

## Troubleshooting
- **`ModuleNotFoundError: No module named 'dotenv'`**: Make sure your virtual environment is activated and run `pip install -r requirements.txt`.
- **`Database not found`**: Run `python init_db.py` before starting the server or creating an admin user.
- **Gemini API errors / missing key**: The chatbot automatically falls back to offline database/FAQ search and continues running normally.
- **Forgot admin password**: Delete the row in `admin_users` or create a new admin username via `python create_admin.py`.

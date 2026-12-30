"""Create an admin user from the command line (no default password in code).

Run:
    python create_admin.py
"""

import getpass
import os
import sqlite3
from pathlib import Path
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = Path(os.getenv("DATABASE_PATH", "instance/college_chatbot.db"))
if not DB_PATH.is_absolute():
    DB_PATH = BASE_DIR / DB_PATH


def create_admin() -> None:
    if not DB_PATH.exists():
        print("Database not found. Run 'python init_db.py' first.")
        return

    username = input("Enter admin username: ").strip()
    if not username or len(username) < 3:
        print("Error: Username must be at least 3 characters long.")
        return

    password = getpass.getpass("Enter admin password (min 8 chars): ")
    if len(password) < 8:
        print("Error: Password must be at least 8 characters long.")
        return

    confirm = getpass.getpass("Confirm admin password: ")
    if password != confirm:
        print("Error: Passwords do not match.")
        return

    password_hash = generate_password_hash(password)

    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute(
            "INSERT INTO admin_users (username, password_hash) VALUES (?, ?)",
            (username, password_hash),
        )
        conn.commit()
        print(f"Admin user '{username}' created successfully.")
    except sqlite3.IntegrityError:
        print(f"Error: Admin username '{username}' already exists.")
    finally:
        conn.close()


if __name__ == "__main__":
    create_admin()

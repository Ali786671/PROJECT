import os
import sqlite3
import hashlib
import secrets
from datetime import datetime
from backend.app.config import DATA_DIR

DB_PATH = os.path.join(DATA_DIR, "users.db")

def get_db_connection():
    os.makedirs(DATA_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_auth_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        farm_location TEXT DEFAULT 'Punjab',
        created_at TEXT NOT NULL
    );
    """)
    conn.commit()

    # Pre-seed demo farmer account
    cursor.execute("SELECT id FROM users WHERE email = 'farmer@agro.ai'")
    if not cursor.fetchone():
        demo_hash = hash_password("farmer123")
        cursor.execute("""
        INSERT INTO users (name, email, password_hash, farm_location, created_at)
        VALUES (?, ?, ?, ?, ?)
        """, ("Ramesh Kumar", "farmer@agro.ai", demo_hash, "Amritsar, Punjab", datetime.utcnow().isoformat()))
        conn.commit()
    conn.close()

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

def register_user(name: str, email: str, password: str, farm_location: str = "General Agro-Zone") -> dict:
    email_clean = email.strip().lower()
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM users WHERE email = ?", (email_clean,))
    if cursor.fetchone():
        conn.close()
        return {"success": False, "message": "Email is already registered"}

    pwd_hash = hash_password(password)
    now = datetime.utcnow().isoformat()
    cursor.execute("""
    INSERT INTO users (name, email, password_hash, farm_location, created_at)
    VALUES (?, ?, ?, ?, ?)
    """, (name.strip(), email_clean, pwd_hash, farm_location.strip(), now))
    conn.commit()
    user_id = cursor.lastrowid
    conn.close()

    token = secrets.token_hex(20)
    return {
        "success": True,
        "token": token,
        "user": {
            "id": user_id,
            "name": name.strip(),
            "email": email_clean,
            "farm_location": farm_location.strip()
        }
    }

def authenticate_user(email: str, password: str, name: str = None) -> dict:
    email_clean = email.strip().lower()
    conn = get_db_connection()
    cursor = conn.cursor()

    pwd_hash = hash_password(password)
    cursor.execute("""
    SELECT id, name, email, farm_location FROM users
    WHERE email = ? AND password_hash = ?
    """, (email_clean, pwd_hash))
    user = cursor.fetchone()

    if not user:
        conn.close()
        # If farmer provides name, auto-register them
        if name and name.strip():
            return register_user(name.strip(), email_clean, password, "General Farm")
        return {"success": False, "message": "Invalid email or password"}

    user_name = user["name"]
    # If a specific name was provided in login, synchronize it
    if name and name.strip() and name.strip().lower() != user_name.lower():
        cursor.execute("UPDATE users SET name = ? WHERE id = ?", (name.strip(), user["id"]))
        conn.commit()
        user_name = name.strip()

    conn.close()

    token = secrets.token_hex(20)
    return {
        "success": True,
        "token": token,
        "user": {
            "id": user["id"],
            "name": user_name,
            "email": user["email"],
            "farm_location": user["farm_location"]
        }
    }

# Initialize database table on import
init_auth_db()

import sqlite3
from werkzeug.security import generate_password_hash

conn = sqlite3.connect("app.db")
cur = conn.cursor()

# USERS TABLE
cur.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    email TEXT UNIQUE,
    password TEXT
)
""")

# ADMIN TABLE (Not used but created)
cur.execute("""
CREATE TABLE IF NOT EXISTS admin (
    username TEXT,
    password TEXT
)
""")

# PREDICTIONS LOG TABLE
cur.execute("""
CREATE TABLE IF NOT EXISTS predictions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tweet TEXT,
    prediction TEXT,
    confidence TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

# Insert admin
cur.execute("DELETE FROM admin")
cur.execute("INSERT INTO admin (username, password) VALUES (?, ?)", 
            ("admin", generate_password_hash("admin123")))

conn.commit()
conn.close()

print("✅ Database initialized successfully!")

import sqlite3
import os

DB_FILE = 'billing.db'

def migrate():
    if not os.path.exists(DB_FILE):
        print(f"Error: {DB_FILE} not found.")
        return

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    print("Checking for trash table...")
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='trash'")
    if cursor.fetchone():
        print("Trash table already exists.")
    else:
        print("Creating trash table...")
        cursor.execute('''
        CREATE TABLE trash (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT NOT NULL, -- 'company' or 'bill'
            original_id INTEGER,
            data TEXT NOT NULL, -- JSON string
            deleted_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        print("Trash table created successfully.")

    conn.commit()
    conn.close()

if __name__ == "__main__":
    migrate()

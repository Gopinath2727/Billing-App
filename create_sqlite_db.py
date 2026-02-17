import sqlite3
import os
from datetime import datetime

DB_FILE = 'billing.db'

def create_database():
    if os.path.exists(DB_FILE):
        print(f"Database {DB_FILE} already exists. Removing it to start fresh...")
        os.remove(DB_FILE)

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    print("Creating tables...")

    # Companies Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS companies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        updated_at TEXT DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # Bills Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS bills (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        company_id INTEGER NOT NULL,
        date TEXT NOT NULL DEFAULT CURRENT_DATE,
        bill_no TEXT,
        vehicle_no TEXT,
        liters REAL DEFAULT 0,
        rate REAL DEFAULT 0,
        total_amount REAL NOT NULL DEFAULT 0,
        received_amount REAL NOT NULL DEFAULT 0,
        balance REAL NOT NULL DEFAULT 0,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (company_id) REFERENCES companies (id) ON DELETE CASCADE
    )
    ''')

    # Trash Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS trash (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        type TEXT NOT NULL, -- 'company' or 'bill'
        original_id INTEGER,
        data TEXT NOT NULL, -- JSON string
        deleted_at TEXT DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    print("Creating indexes...")
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_bills_company_id ON bills(company_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_bills_date ON bills(date DESC)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_bills_balance ON bills(balance) WHERE balance > 0')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_bills_company_date ON bills(company_id, date DESC)')

    print("Creating views...")
    # View: company_summary (Adapted for SQLite)
    cursor.execute('''
    CREATE VIEW IF NOT EXISTS company_summary AS
    SELECT 
        c.id,
        c.name,
        c.created_at,
        COUNT(b.id) AS total_bills,
        COALESCE(SUM(b.total_amount), 0) AS total,
        COALESCE(SUM(b.received_amount), 0) AS received,
        COALESCE(SUM(b.balance), 0) AS balance,
        COUNT(CASE WHEN b.balance > 0 THEN 1 END) AS pending_bills
    FROM companies c
    LEFT JOIN bills b ON c.id = b.company_id
    GROUP BY c.id, c.name, c.created_at
    ORDER BY c.name;
    ''')

    # View: pending_bills
    cursor.execute('''
    CREATE VIEW IF NOT EXISTS pending_bills AS
    SELECT 
        b.*,
        c.name AS company_name
    FROM bills b
    JOIN companies c ON b.company_id = c.id
    WHERE b.balance > 0
    ORDER BY b.date DESC;
    ''')

    print("Inserting sample data...")
    # Sample Data
    cursor.execute("INSERT INTO companies (name) VALUES ('ABC Transport Ltd')")
    cursor.execute("INSERT INTO companies (name) VALUES ('XYZ Logistics')")
    cursor.execute("INSERT INTO companies (name) VALUES ('Quick Delivery Co')")
    
    # Get verify IDs
    cursor.execute("SELECT id FROM companies WHERE name='ABC Transport Ltd'")
    c1_id = cursor.fetchone()[0]
    cursor.execute("SELECT id FROM companies WHERE name='XYZ Logistics'")
    c2_id = cursor.fetchone()[0]

    # Sample Bills
    cursor.execute("INSERT INTO bills (company_id, date, bill_no, vehicle_no, liters, rate, total_amount, received_amount, balance) VALUES (?, '2026-02-01', 'INV-001', 'MH-01-AB-1234', 100.50, 95.00, 9547.50, 5000.00, 4547.50)", (c1_id,))
    cursor.execute("INSERT INTO bills (company_id, date, bill_no, vehicle_no, liters, rate, total_amount, received_amount, balance) VALUES (?, '2026-02-05', 'INV-002', 'MH-01-AB-1234', 75.25, 96.00, 7224.00, 7224.00, 0.00)", (c1_id,))
    cursor.execute("INSERT INTO bills (company_id, date, bill_no, vehicle_no, liters, rate, total_amount, received_amount, balance) VALUES (?, '2026-02-03', 'INV-003', 'DL-02-CD-5678', 150.00, 94.50, 14175.00, 10000.00, 4175.00)", (c2_id,))

    conn.commit()
    conn.close()
    print(f"Database {DB_FILE} created successfully!")

if __name__ == "__main__":
    create_database()

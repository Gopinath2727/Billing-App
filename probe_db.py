import sqlite3
import os

DB_FILE = 'billing.db'

def probe():
    if not os.path.exists(DB_FILE):
        print(f"Error: {DB_FILE} does not exist.")
        return

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    try:
        print("--- Table: companies ---")
        cursor.execute("PRAGMA table_info(companies)")
        print(cursor.fetchall())
        
        print("\n--- Table: bills ---")
        cursor.execute("PRAGMA table_info(bills)")
        print(cursor.fetchall())
        
        print("\n--- View: company_summary ---")
        cursor.execute("SELECT sql FROM sqlite_master WHERE type='view' AND name='company_summary'")
        print(cursor.fetchone())
        
        print("\n--- Testing query from server.py ---")
        try:
            cursor.execute('SELECT id, name, created_at, total_bills, total, received, balance, pending_bills FROM company_summary')
            print("Query succeeded!")
            print(f"Result count: {len(cursor.fetchall())}")
        except Exception as e:
            print(f"Query failed: {e}")
            
    except Exception as e:
        print(f"Probing failed: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    probe()

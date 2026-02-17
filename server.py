#!/usr/bin/env python
# Install dependencies: python -m pip install flask
from flask import Flask, jsonify, request, send_from_directory
import sqlite3
import os
import json
from datetime import datetime

app = Flask(__name__, static_folder='.')
DB_FILE = 'billing.db'

def get_db_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.execute('PRAGMA foreign_keys = ON')
    conn.row_factory = sqlite3.Row
    return conn

@app.after_request
def add_header(response):
    if request.path.startswith('/api/'):
        response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
    return response

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory('.', path)

# API: Get all companies with summaries
@app.route('/api/companies', methods=['GET'])
def get_companies():
    try:
        conn = get_db_connection()
        companies = conn.execute('SELECT id, name, created_at, total_bills, total, received, balance, pending_bills FROM company_summary').fetchall()
        conn.close()
        return jsonify([dict(row) for row in companies])
    except Exception as e:
        print(f"Error in get_companies: {e}")
        return jsonify({'error': str(e)}), 500

# API: Add a new company
@app.route('/api/companies', methods=['POST'])
def add_company():
    try:
        data = request.json
        name = data.get('name')
        if not name:
            return jsonify({'error': 'Name is required'}), 400
            
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('INSERT INTO companies (name) VALUES (?)', (name,))
        new_id = cursor.lastrowid
        conn.commit()
        
        # Return the new company data structure matching company_summary
        new_company = {
            'id': new_id,
            'name': name,
            'created_at': datetime.now().isoformat(),
            'total_bills': 0,
            'total': 0,
            'received': 0,
            'balance': 0,
            'pending_bills': 0
        }
        conn.close()
        return jsonify(new_company), 201
    except Exception as e:
        print(f"Error in add_company: {e}")
        return jsonify({'error': str(e)}), 500

# API: Delete a company (and its bills) - Moves to Trash
@app.route('/api/companies/<int:id>', methods=['DELETE'])
def delete_company(id):
    try:
        conn = get_db_connection()
        # 1. Fetch company data
        company = conn.execute('SELECT * FROM companies WHERE id = ?', (id,)).fetchone()
        if not company:
            return jsonify({'error': 'Company not found'}), 404
        
        # 2. Fetch all bills
        bills = conn.execute('SELECT * FROM bills WHERE company_id = ?', (id,)).fetchall()
        
        # 3. Serialize data
        trash_data = {
            'company': dict(company),
            'bills': [dict(b) for b in bills]
        }
        
        # 4. Move to trash table
        conn.execute('INSERT INTO trash (type, original_id, data) VALUES (?, ?, ?)',
                     ('company', id, json.dumps(trash_data)))
        
        # 5. Delete from original table
        conn.execute('DELETE FROM companies WHERE id = ?', (id,))
        
        conn.commit()
        conn.close()
        return jsonify({'success': True})
    except Exception as e:
        print(f"Error in delete_company: {e}")
        return jsonify({'error': str(e)}), 500

# API: Get bills for a specific company
@app.route('/api/bills', methods=['GET'])
def get_bills():
    try:
        company_id = request.args.get('company_id')
        if not company_id:
            return jsonify({'error': 'company_id is required'}), 400
            
        conn = get_db_connection()
        bills = conn.execute('SELECT * FROM bills WHERE company_id = ? ORDER BY date DESC', (company_id,)).fetchall()
        conn.close()
        return jsonify([dict(row) for row in bills])
    except Exception as e:
        print(f"Error in get_bills: {e}")
        return jsonify({'error': str(e)}), 500

# API: Add new bills
@app.route('/api/bills', methods=['POST'])
def add_bills():
    try:
        data = request.json
        company_id = data.get('company_id')
        bills = data.get('bills') # Expecting a list of bills
        
        if not company_id or not bills:
            return jsonify({'error': 'company_id and bills are required'}), 400
            
        conn = get_db_connection()
        for b in bills:
            conn.execute('''
                INSERT INTO bills (company_id, date, bill_no, vehicle_no, liters, rate, total_amount, received_amount, balance)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                company_id, 
                b.get('date'), 
                b.get('billNo'), 
                b.get('vehicleNo'), 
                b.get('liters', 0), 
                b.get('rate', 0), 
                b.get('total', 0), 
                b.get('received', 0), 
                b.get('balance', 0)
            ))
        conn.commit()
        conn.close()
        return jsonify({'success': True}), 201
    except Exception as e:
        print(f"Error in add_bills: {e}")
        return jsonify({'error': str(e)}), 500

# API: Update bill payment
@app.route('/api/bills/<int:id>/payment', methods=['PUT'])
def update_payment(id):
    try:
        data = request.json
        received_amount = data.get('received_amount')
        balance = data.get('balance')
        
        conn = get_db_connection()
        conn.execute('UPDATE bills SET received_amount = ?, balance = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?', 
                     (received_amount, balance, id))
        conn.commit()
        conn.close()
        return jsonify({'success': True})
    except Exception as e:
        print(f"Error in update_payment: {e}")
        return jsonify({'error': str(e)}), 500

# API: Delete a bill - Moves to Trash
@app.route('/api/bills/<int:id>', methods=['DELETE'])
def delete_bill(id):
    try:
        conn = get_db_connection()
        # 1. Fetch bill data
        bill = conn.execute('SELECT * FROM bills WHERE id = ?', (id,)).fetchone()
        if not bill:
            return jsonify({'error': 'Bill not found'}), 404
            
        # Get company name for context
        company = conn.execute('SELECT name FROM companies WHERE id = ?', (bill['company_id'],)).fetchone()
        company_name = company['name'] if company else "Unknown"

        # 2. Serialize data
        trash_data = {
            'bill': dict(bill),
            'company_name': company_name
        }
        
        # 3. Move to trash table
        conn.execute('INSERT INTO trash (type, original_id, data) VALUES (?, ?, ?)',
                     ('bill', id, json.dumps(trash_data)))
        
        # 4. Delete from original table
        conn.execute('DELETE FROM bills WHERE id = ?', (id,))
        
        conn.commit()
        conn.close()
        return jsonify({'success': True})
    except Exception as e:
        print(f"Error in delete_bill: {e}")
        return jsonify({'error': str(e)}), 500

# ==================== TRASH API ====================

@app.route('/api/trash', methods=['GET'])
def get_trash():
    try:
        conn = get_db_connection()
        items = conn.execute('SELECT * FROM trash ORDER BY deleted_at DESC').fetchall()
        conn.close()
        return jsonify([dict(row) for row in items])
    except Exception as e:
        print(f"Error in get_trash: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/trash/restore/<int:trash_id>', methods=['POST'])
def restore_trash(trash_id):
    try:
        conn = get_db_connection()
        item = conn.execute('SELECT * FROM trash WHERE id = ?', (trash_id,)).fetchone()
        if not item:
            return jsonify({'error': 'Trash item not found'}), 404
            
        data = json.loads(item['data'])
        
        if item['type'] == 'company':
            c = data['company']
            # Restore company
            cursor = conn.cursor()
            cursor.execute('INSERT INTO companies (id, name, created_at, updated_at) VALUES (?, ?, ?, ?)',
                         (c['id'], c['name'], c['created_at'], c['updated_at']))
            
            # Restore bills
            for b in data['bills']:
                cursor.execute('''
                    INSERT INTO bills (id, company_id, date, bill_no, vehicle_no, liters, rate, total_amount, received_amount, balance, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (b['id'], b['company_id'], b['date'], b['bill_no'], b['vehicle_no'], b['liters'], b['rate'], b['total_amount'], b['received_amount'], b['balance'], b['created_at'], b['updated_at']))
        
        elif item['type'] == 'bill':
            b = data['bill']
            # Check if company still exists
            company = conn.execute('SELECT id FROM companies WHERE id = ?', (b['company_id'],)).fetchone()
            if not company:
                return jsonify({'error': 'Cannot restore bill: Parent company no longer exists.'}), 400
                
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO bills (id, company_id, date, bill_no, vehicle_no, liters, rate, total_amount, received_amount, balance, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (b['id'], b['company_id'], b['date'], b['bill_no'], b['vehicle_no'], b['liters'], b['rate'], b['total_amount'], b['received_amount'], b['balance'], b['created_at'], b['updated_at']))
        
        # Remove from trash
        conn.execute('DELETE FROM trash WHERE id = ?', (trash_id,))
        
        conn.commit()
        conn.close()
        return jsonify({'success': True})
    except Exception as e:
        print(f"Error in restore_trash: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/trash', methods=['DELETE'])
def clear_trash():
    try:
        conn = get_db_connection()
        conn.execute('DELETE FROM trash')
        conn.commit()
        conn.close()
        return jsonify({'success': True})
    except Exception as e:
        print(f"Error in clear_trash: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    from waitress import serve
    port = int(os.environ.get('PORT', 5000))
    print(f"Starting Production Billing App Server on port {port}")
    print("Accessible via your cloud URL!")
    serve(app, host='0.0.0.0', port=port)

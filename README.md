# 💼 Billing App (SQLite Version)

A fast, beautiful, and offline-capable billing application using a local SQLite database.

## 🚀 How to Run

1. **Double-click `RUN_APP.bat`**
   - This will start the Python server and automatically open the app in your browser.

## 🛠️ Setup (If running manually)

1. Install Python (if not installed).
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the server:
   ```bash
   python server.py
   ```
4. Open `http://localhost:5000` in your browser.

## 📂 Project Structure

- `index.html` - Frontend application
- `server.py` - Backend API (Flask)
- `billing.db` - SQLite Database (Stores all data)
- `create_sqlite_db.py` - Script to reset database
- `RUN_APP.bat` - One-click launcher

## ✨ Features

- **Local Database**: All data is stored securely in `billing.db` on your computer.
- **Fast & Responsive**: Modern UI with instant interactions.
- **PDF Reports**: Generate professional invoices and reports.
- **Data Backup**: Export/Import your data as JSON.

## ⚠️ Important

- **Do not delete `billing.db`** unless you want to lose all your data.
- The `server.py` window must remain open while using the app.

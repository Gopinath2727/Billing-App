@echo off
echo Starting Billing App Server...
echo.
echo Please wait while the server starts...
echo.
start "" "http://localhost:5000"
python server.py
pause

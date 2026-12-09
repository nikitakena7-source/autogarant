@echo off
cd /d D:\autogarant

echo [1/3] Initializing Database...
"D:\autogarant\venv\Scripts\python.exe" backend/init_db.py

echo [2/3] Starting Telegram Bot...
start "AutoGarant Bot" "D:\autogarant\venv\Scripts\python.exe" bot/bot.py

echo [3/3] Starting Backend API...
start "AutoGarant API" "D:\autogarant\venv\Scripts\python.exe" -m uvicorn backend.app.main:app --port 8000

echo.
echo SUCCESS! Bot and Backend are running.
echo API: http://localhost:8000
echo.
pause

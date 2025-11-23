@echo off
echo ==================================================
echo      🚀 ALGO TRADING SYSTEM LAUNCHER 🚀
echo ==================================================
echo.

cd /d "E:\algo_trade"
call .venv\Scripts\activate

echo 1. Starting Trading Engine...
start "Trading Engine" cmd /k "python main.py"

echo 2. Starting Dashboard...
start "Dashboard" cmd /k "streamlit run dashboard.py"

echo.
echo ✅ System Started! Minimizing this window...
timeout /t 5
exit
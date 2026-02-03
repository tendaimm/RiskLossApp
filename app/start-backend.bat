@echo off
echo Starting Enterprise Risk Management Backend...
cd /d "%~dp0"
cd backend
python -m app.main
pause

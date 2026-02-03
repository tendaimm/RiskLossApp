@echo off
echo Starting Frontend2...
cd /d "%~dp0"
cd frontend2
echo Setting Node.js PATH...
set "PATH=C:\Program Files\nodejs;%PATH%"
echo Installing dependencies...
call "C:\Program Files\nodejs\npm.cmd" install
if errorlevel 1 (
    echo Failed to install dependencies
    pause
    exit /b 1
)
echo Starting development server...
echo Server will start at http://localhost:3001
call "C:\Program Files\nodejs\npm.cmd" run dev
pause

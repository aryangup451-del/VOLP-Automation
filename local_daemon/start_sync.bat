@echo off
title VOLP Auto-Sync Daemon
cd /d "%~dp0"
echo ================================================
echo   VOLP Auto-Sync Daemon (Windows)
echo   Press Ctrl+C to stop
echo ================================================
set PYTHONIOENCODING=utf-8
python auto_sync.py
if errorlevel 1 (
    echo.
    echo ❌ An error occurred. Make sure Python is installed and on PATH.
    echo    Install dependencies: pip install requests win10toast
    pause
)

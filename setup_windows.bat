@echo off
title VOLP Automation — Windows Setup
cd /d "%~dp0"

echo ================================================
echo   VOLP Automation — Windows Setup
echo ================================================
echo.

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not on PATH.
    echo    Download from https://www.python.org/downloads/
    echo    Make sure to check "Add Python to PATH" during installation.
    pause
    exit /b 1
)

echo ✅ Python found:
python --version
echo.

:: Check Git
git --version >nul 2>&1
if errorlevel 1 (
    echo ⚠️  Git is not installed or not on PATH.
    echo    Download from https://git-scm.com/download/win
    echo    Git is required for the auto-sync daemon to push to GitHub.
    echo.
)

:: Create virtual environment
if not exist ".venv" (
    echo 📦 Creating virtual environment...
    python -m venv .venv
    echo ✅ Virtual environment created at .venv\
) else (
    echo ✅ Virtual environment already exists.
)
echo.

:: Activate and install dependencies
echo 📥 Installing dependencies...
call .venv\Scripts\activate.bat
pip install -r requirements.txt
echo.

:: Create .env from template if needed
if not exist "cloud_submitter\.env" (
    if exist "cloud_submitter\.env.example" (
        copy "cloud_submitter\.env.example" "cloud_submitter\.env" >nul
        echo 📝 Created cloud_submitter\.env from template.
        echo    ⚠️  IMPORTANT: Edit cloud_submitter\.env with your VOLP credentials!
    )
) else (
    echo ✅ cloud_submitter\.env already exists.
)

echo.
echo ================================================
echo   ✅ Setup Complete!
echo ================================================
echo.
echo   Next steps:
echo.
echo   1. Edit cloud_submitter\.env with your VOLP portal credentials
echo      (PORTAL_USERNAME and PORTAL_PASSWORD)
echo.
echo   2. Start the auto-sync daemon:
echo      Double-click local_daemon\start_sync.bat
echo      OR run: python local_daemon\auto_sync.py
echo.
echo   3. (Optional) Auto-start on login:
echo      Double-click local_daemon\install_startup.bat
echo      OR run: powershell -File local_daemon\install_task.ps1
echo.
echo   4. For the cloud submitter (GitHub Actions):
echo      Push cloud_submitter\ to a private GitHub repo
echo      and add PORTAL_USERNAME / PORTAL_PASSWORD as repo secrets.
echo.
pause

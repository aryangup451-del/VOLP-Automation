@echo off
:: Creates a shortcut to start_sync.bat in the Windows Startup folder
:: so the VOLP auto-sync daemon starts automatically when you log in.

set "STARTUP=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup"
set "TARGET=%~dp0start_sync.bat"
set "SHORTCUT=%STARTUP%\VOLP-AutoSync.lnk"

echo ================================================
echo   VOLP Auto-Sync — Startup Installer
echo ================================================
echo.

:: Create shortcut using PowerShell
powershell -Command "$ws = New-Object -ComObject WScript.Shell; $sc = $ws.CreateShortcut('%SHORTCUT%'); $sc.TargetPath = '%TARGET%'; $sc.WorkingDirectory = '%~dp0'; $sc.Description = 'VOLP Auto-Sync Daemon'; $sc.Save()"

if exist "%SHORTCUT%" (
    echo ✅ Startup shortcut created successfully!
    echo    Location: %SHORTCUT%
    echo.
    echo    The VOLP auto-sync daemon will now start automatically
    echo    every time you log in to Windows.
    echo.
    echo    To remove: delete the shortcut from
    echo    %STARTUP%
    echo    Or press Win+R, type "shell:startup", and delete VOLP-AutoSync.lnk
) else (
    echo ❌ Failed to create startup shortcut.
)
echo.
pause

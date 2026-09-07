# VOLP Auto-Sync — Windows Task Scheduler Installer
# ==================================================
# Replaces the Linux systemd service with a Windows Scheduled Task.
#
# Usage:
#   .\install_task.ps1            # Install the scheduled task
#   .\install_task.ps1 -Remove    # Remove the scheduled task
#

param(
    [switch]$Remove
)

$TaskName = "VOLP-AutoSync"
$ScriptDir = $PSScriptRoot
$SyncScript = Join-Path $ScriptDir "auto_sync.py"

if ($Remove) {
    Write-Host "🗑️ Removing VOLP-AutoSync scheduled task..."
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction SilentlyContinue
    Write-Host "✅ Task '$TaskName' removed."
    exit 0
}

# Find Python
$Python = Get-Command python -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source
if (-not $Python) {
    $Python = Get-Command python3 -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source
}
if (-not $Python) {
    Write-Host "❌ Python not found on PATH. Please install Python 3.10+ first."
    exit 1
}

Write-Host "🐍 Using Python: $Python"
Write-Host "📄 Sync script:  $SyncScript"

# Create the action: run python auto_sync.py --once
$Action = New-ScheduledTaskAction `
    -Execute $Python `
    -Argument "`"$SyncScript`" --once" `
    -WorkingDirectory $ScriptDir

# Trigger 1: At user logon
$TriggerLogon = New-ScheduledTaskTrigger -AtLogOn

# Trigger 2: Every 5 minutes (repetition for continuous coverage)
$TriggerRepeat = New-ScheduledTaskTrigger -Once -At (Get-Date) `
    -RepetitionInterval (New-TimeSpan -Minutes 5) `
    -RepetitionDuration ([TimeSpan]::MaxValue)

# Settings
$Settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -StartWhenAvailable `
    -ExecutionTimeLimit (New-TimeSpan -Minutes 2) `
    -RestartCount 3 `
    -RestartInterval (New-TimeSpan -Minutes 1)

# Register the task (runs as current user, no admin required)
Register-ScheduledTask `
    -TaskName $TaskName `
    -Action $Action `
    -Trigger $TriggerLogon, $TriggerRepeat `
    -Settings $Settings `
    -Description "VOLP Auto-Sync: Watches Documents folders for new assignments and pushes to GitHub cloud submitter." `
    -Force

Write-Host ""
Write-Host "✅ Scheduled task '$TaskName' installed successfully!"
Write-Host ""
Write-Host "📋 Verify with:"
Write-Host "   Get-ScheduledTask -TaskName '$TaskName' | Format-List"
Write-Host ""
Write-Host "▶️  Test run now:"
Write-Host "   Start-ScheduledTask -TaskName '$TaskName'"
Write-Host ""
Write-Host "🗑️ To remove later:"
Write-Host "   .\install_task.ps1 -Remove"

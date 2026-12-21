# FinWise_AI one-shot Windows setup: venv, deps, .env template, SMTP test
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root

Write-Host "=== FinWise_AI setup ===" -ForegroundColor Cyan

if (-not (Test-Path "$Root\.venv\Scripts\python.exe")) {
    Write-Host "Creating .venv ..." -ForegroundColor Yellow
    python -m venv .venv
}
& "$Root\.venv\Scripts\python.exe" -m pip install --upgrade pip
& "$Root\.venv\Scripts\pip.exe" install -r "$Root\requirements.txt"

# Ensure .env exists (app also auto-copies on first import)
if (-not (Test-Path "$Root\.env") -and (Test-Path "$Root\.env.example")) {
    Copy-Item "$Root\.env.example" "$Root\.env"
    Write-Host "Created .env from .env.example — add Gmail SMTP_USER and SMTP_PASSWORD." -ForegroundColor Yellow
}

Write-Host "`nVerifying SMTP (edit .env first for live email) ..." -ForegroundColor Cyan
& "$Root\.venv\Scripts\python.exe" "$Root\scripts\verify_live_config.py" @args

Write-Host "`nRun the app:" -ForegroundColor Green
Write-Host "  .\.venv\Scripts\python.exe app.py" -ForegroundColor White
Write-Host "Or:  .\.venv\Scripts\python.exe -c `"import app; app.socketio.run(app.app, debug=True, host='0.0.0.0', port=5000)`""

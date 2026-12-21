@echo off
title FinWise_AI - Unified Personal & Family Financial Platform
cd /d "%~dp0"

echo.
echo  ========================================
echo   FinWise_AI - starting...
echo  ========================================
echo.

if not exist ".venv\Scripts\python.exe" (
  echo [1/3] Creating Python virtual environment (.venv)...
  python -m venv .venv 2>nul
  if errorlevel 1 py -3 -m venv .venv
  if errorlevel 1 (
    echo ERROR: Install Python 3 from https://www.python.org/downloads/
    echo Make sure "Add Python to PATH" was checked during install.
    pause
    exit /b 1
  )
)

echo [2/3] Installing dependencies (first time may take a minute)...
".venv\Scripts\python.exe" -m pip install --upgrade pip -q
".venv\Scripts\python.exe" -m pip install -r requirements.txt -q
if errorlevel 1 (
  echo pip failed. Try: .venv\Scripts\pip install -r requirements.txt
  pause
  exit /b 1
)

echo [3/3] Starting web server...
echo.
echo  ----------------------------------------
echo   Browser:  http://127.0.0.1:5000  ^(or http://localhost:5000^)
echo   Stop:     press Ctrl+C here
echo   If page won't load: wait a few seconds — your browser may open automatically.
echo   Port busy? Set PORT=5001 in .env then run this file again.
echo  ----------------------------------------
echo   OTP without Gmail: look at THIS window when you verify UPI / mobile.
echo   OTP in Gmail:      edit .env (SMTP_USER + SMTP_PASSWORD), restart this file.
echo  ----------------------------------------
echo.

REM Open browser shortly after Python starts (backup if auto-open fails)
start "" cmd /c "timeout /t 3 /nobreak >nul & start http://127.0.0.1:5000/"

".venv\Scripts\python.exe" app.py
pause

@echo off
title FinWise_AI — create / refresh virtual environment
cd /d "%~dp0"

echo.
echo  ========================================
echo   FinWise_AI — virtual environment (fresh)
echo   Project folder: %CD%
echo  ========================================
echo.

where python >nul 2>&1
if errorlevel 1 (
  echo ERROR: python not found in PATH. Install Python 3 and enable "Add Python to PATH".
  pause
  exit /b 1
)

if exist ".venv\Scripts\python.exe" (
  echo Removing existing .venv for a clean environment...
  rmdir /s /q ".venv" 2>nul
  if exist ".venv\" (
    echo ERROR: Could not delete .venv — close apps using it, then retry.
    pause
    exit /b 1
  )
)

echo Creating .venv ...
python -m venv .venv
if errorlevel 1 (
  py -3 -m venv .venv
)
if errorlevel 1 (
  echo.
  echo venv failed. If you use OneDrive on Desktop, move the project to e.g. C:\dev\FinWise_AI and run again.
  pause
  exit /b 1
)

echo.
echo Installing dependencies into .venv ...
call ".venv\Scripts\activate.bat"
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
if errorlevel 1 (
  echo pip install failed.
  pause
  exit /b 1
)

echo.
echo  ----------------------------------------
echo   Done. Virtual env is here: %CD%\.venv
echo  ----------------------------------------
echo   Activate later ^(Command Prompt^):
echo     cd /d "%CD%"
echo     .venv\Scripts\activate.bat
echo   Activate ^(PowerShell^):
echo     Set-Location "%CD%"
echo     .\.venv\Scripts\Activate.ps1
echo  ----------------------------------------
echo   Run the app: START_HERE.bat ^(from this folder^)
echo  ----------------------------------------
echo.
pause

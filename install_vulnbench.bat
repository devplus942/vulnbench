@echo off
setlocal
cd /d "%~dp0"
echo ================================================
echo  VulnBench - installation
echo ================================================

where python >nul 2>nul
if errorlevel 1 (
  echo [ERROR] Python was not found. Install Python 3.11 or 3.12 (3.10 to 3.13 are accepted) from https://www.python.org/downloads/
  echo         and tick "Add python.exe to PATH" in the installer. Then run this script again.
  pause & exit /b 1
)

python -c "import sys; sys.exit(0 if (3,10) <= sys.version_info[:2] <= (3,13) else 1)"
if errorlevel 1 (
  echo [WARNING] Python 3.10 to 3.13 is expected. Your version is:
  python --version
  echo           Continuing, but package installation may fail on newer versions.
)

if not exist ".venv\Scripts\python.exe" (
  echo Creating virtual environment .venv ...
  python -m venv .venv
  if errorlevel 1 ( echo [ERROR] Could not create the virtual environment. & pause & exit /b 1 )
)

echo Installing packages (internet needed once) ...
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 ( echo [ERROR] Package installation failed. See WINDOWS_DEPLOYMENT_GUIDE.md, Troubleshooting. & pause & exit /b 1 )

echo.
echo Checking external tools ...
".venv\Scripts\python.exe" -m vulnbench doctor
echo.
echo Done. Start the application with start_vulnbench.bat
pause

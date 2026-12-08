@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo VulnBench is not installed yet. Run install_vulnbench.bat first.
  pause & exit /b 1
)
".venv\Scripts\python.exe" -m pip install -q -r requirements-dev.txt
if errorlevel 1 ( echo [ERROR] Could not install the test packages. & pause & exit /b 1 )
".venv\Scripts\python.exe" run_tests.py
pause

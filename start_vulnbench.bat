@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo VulnBench is not installed yet. Running the installer first ...
  call install_vulnbench.bat
)
echo Starting VulnBench - it opens in your browser at http://localhost:8501
echo Keep this window open while you use the application. Close it to stop VulnBench.
".venv\Scripts\python.exe" -m streamlit run app.py --server.port 8501 --browser.gatherUsageStats false
pause

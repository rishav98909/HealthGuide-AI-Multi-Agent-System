@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe python -m venv .venv
if errorlevel 1 goto fail
.venv\Scripts\python -c "import autogen_agentchat.agents" 2>nul
if errorlevel 1 (
 .venv\Scripts\python -m pip install -r requirements.txt
 if errorlevel 1 goto fail
)
.venv\Scripts\python app.py --open
:fail
pause

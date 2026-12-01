@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
 echo Run py -3 -m venv .venv and install requirements first.
 pause
 exit /b 1
)
.venv\Scripts\python.exe -m app

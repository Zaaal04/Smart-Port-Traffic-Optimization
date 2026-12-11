@echo off
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" module4\module4.py
) else (
  echo Using system Python. For isolated setup see README.md.
  python module4\module4.py
)
if errorlevel 1 pause

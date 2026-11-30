@echo off
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" jalankan.py
) else (
  python jalankan.py
)
pause

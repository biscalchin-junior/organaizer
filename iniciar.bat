@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\pythonw.exe" (
    echo Ambiente nao configurado. Veja o README.md.
    pause
    exit /b 1
)
start "" ".venv\Scripts\pythonw.exe" -m app.main

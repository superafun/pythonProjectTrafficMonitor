@echo off
cd /d "%~dp0"

set "PYTHON=%~dp0.venv\Scripts\pythonw.exe"
if not exist "%PYTHON%" (
    echo [ERROR] Python environment not found: %PYTHON%
    echo [ERROR] check that the .venv directory exists and requirements.txt is installed
    pause
    exit /b 1
)

if not exist "%~dp0TrafficMonitorQt.py" (
    echo [ERROR] main script not found: %~dp0TrafficMonitorQt.py
    pause
    exit /b 1
)

start "" "%PYTHON%" "%~dp0TrafficMonitorQt.py"

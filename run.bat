@echo off
:: run.bat - Launcher for Qwen3-ASR Transcriber
:: This script activates the virtual environment and launches the app.

set VENV_PATH=.venv

if not exist "%VENV_PATH%\Scripts\activate.bat" (
    echo [ERROR] Virtual environment not found at %VENV_PATH%
    echo Please ensure the .venv is created in the parent directory.
    pause
    exit /b 1
)

echo [LAUNCH] Activating virtual environment...
call "%VENV_PATH%\Scripts\activate.bat"

echo [LAUNCH] Starting Qwen3-ASR Transcriber...
python src\main.py

if %ERRORLEVEL% neq 0 (
    echo [ERROR] App exited with code %ERRORLEVEL%
    pause
)

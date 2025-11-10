@echo off
REM Quick run script for Ollama Chat Application

echo Starting Ollama Chat Application...
echo.

REM Check if virtual environment exists
if not exist .venv (
    echo Virtual environment not found!
    echo Please run setup.bat first.
    pause
    exit /b 1
)

REM Check if Ollama is running
curl -s http://localhost:11434/api/tags >nul 2>&1
if %errorlevel% neq 0 (
    echo Starting Ollama service...
    start /min ollama serve
    timeout /t 3 >nul
)

REM Activate virtual environment and run app
call .venv\Scripts\activate.bat
python main.py

pause

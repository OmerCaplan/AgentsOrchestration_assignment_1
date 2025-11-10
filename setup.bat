@echo off
REM Ollama Chat Application Setup Script
REM For Windows systems (Command Prompt)

echo ================================
echo Ollama Chat Application Setup
echo ================================
echo.

REM Check Python
echo Checking Python installation...
python --version >nul 2>&1
if %errorlevel% == 0 (
    echo [OK] Python found
    python --version
) else (
    echo [ERROR] Python not found. Please install Python 3.8 or higher.
    echo Download from: https://www.python.org/downloads/
    pause
    exit /b 1
)

REM Check Ollama
echo.
echo Checking Ollama installation...
ollama --version >nul 2>&1
if %errorlevel% == 0 (
    echo [OK] Ollama found
) else (
    echo [ERROR] Ollama not found.
    echo Please download and install from: https://ollama.com/download/windows
    echo.
    set /p install="Open Ollama download page? (y/n): "
    if /i "%install%"=="y" (
        start https://ollama.com/download/windows
        echo Please install Ollama and run this script again.
        pause
        exit /b 1
    ) else (
        echo Please install Ollama before running the application.
        pause
        exit /b 1
    )
)

REM Check UV
echo.
echo Checking UV package manager...
uv --version >nul 2>&1
if %errorlevel% == 0 (
    echo [OK] UV found
) else (
    echo [WARNING] UV not found.
    echo You can install UV using PowerShell or pip.
    echo.
    echo Option 1: Open PowerShell as Administrator and run:
    echo   powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
    echo.
    echo Option 2: Install with pip:
    echo   pip install uv
    echo.
    set /p install="Try installing UV with pip? (y/n): "
    if /i "%install%"=="y" (
        pip install uv
        if %errorlevel% neq 0 (
            echo Failed to install UV. Please install manually.
            pause
            exit /b 1
        )
    ) else (
        echo Please install UV before continuing.
        pause
        exit /b 1
    )
)

REM Check for tinyllama model
echo.
echo Checking for tinyllama model...
ollama list | findstr "tinyllama" >nul 2>&1
if %errorlevel% == 0 (
    echo [OK] tinyllama model found
) else (
    echo [WARNING] tinyllama model not found
    set /p install="Download tinyllama model? (~600MB) (y/n): "
    if /i "%install%"=="y" (
        echo Downloading tinyllama model...
        ollama pull tinyllama
        echo [OK] Model downloaded
    )
)

REM Create virtual environment
echo.
echo Setting up Python virtual environment...
if exist .venv (
    echo [OK] Virtual environment already exists
) else (
    echo Creating virtual environment...
    uv venv
    if %errorlevel% == 0 (
        echo [OK] Virtual environment created
    ) else (
        echo [ERROR] Failed to create virtual environment
        pause
        exit /b 1
    )
)

REM Activate and install dependencies
echo.
echo Installing dependencies...
call .venv\Scripts\activate.bat
uv pip install -r requirements.txt
if %errorlevel% == 0 (
    echo [OK] Dependencies installed
) else (
    echo [ERROR] Failed to install dependencies
    pause
    exit /b 1
)

REM Create .env file if not exists
echo.
if not exist .env (
    echo Creating .env file...
    copy .env.example .env >nul
    echo [OK] .env file created from template
    echo Note: Edit .env if you need to change the model or add an API key
) else (
    echo [OK] .env file already exists
)

REM Check Ollama service
echo.
echo Checking Ollama service...
curl -s http://localhost:11434/api/tags >nul 2>&1
if %errorlevel% == 0 (
    echo [OK] Ollama service is running
) else (
    echo Starting Ollama service...
    start /min ollama serve
    timeout /t 3 >nul
    curl -s http://localhost:11434/api/tags >nul 2>&1
    if %errorlevel% == 0 (
        echo [OK] Ollama service started
    ) else (
        echo [WARNING] Could not start Ollama automatically.
        echo Please ensure Ollama is running (check system tray)
    )
)

echo.
echo ================================
echo Setup Complete!
echo ================================
echo.
echo To run the application:
echo   1. Activate virtual environment: .venv\Scripts\activate.bat
echo   2. Run the application: python main.py
echo.
echo Or use the run.bat file to start the application
echo.
echo To run tests:
echo   python test_main.py
echo.
pause

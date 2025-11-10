# Ollama Chat Application Setup Script
# For Windows systems (PowerShell)

Write-Host "================================" -ForegroundColor Cyan
Write-Host "Ollama Chat Application Setup" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

# Function to check if command exists
function Test-Command {
    param($Command)
    try {
        Get-Command $Command -ErrorAction Stop | Out-Null
        return $true
    } catch {
        return $false
    }
}

# Function to check if URL is accessible
function Test-URL {
    param($URL)
    try {
        $response = Invoke-WebRequest -Uri $URL -UseBasicParsing -TimeoutSec 5 -ErrorAction Stop
        return $true
    } catch {
        return $false
    }
}

# Check Python
Write-Host "Checking Python installation..." -ForegroundColor Yellow
if (Test-Command python) {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ $pythonVersion found" -ForegroundColor Green
} else {
    Write-Host "✗ Python not found. Please install Python 3.8 or higher from python.org" -ForegroundColor Red
    Write-Host "  Download from: https://www.python.org/downloads/" -ForegroundColor Yellow
    exit 1
}

# Check Ollama
Write-Host "Checking Ollama installation..." -ForegroundColor Yellow
if (Test-Command ollama) {
    Write-Host "✓ Ollama found" -ForegroundColor Green
    Write-Host "  Available models:" -ForegroundColor Cyan
    try {
        ollama list | Select-Object -First 5
    } catch {
        Write-Host "  (Could not list models)" -ForegroundColor Yellow
    }
} else {
    Write-Host "✗ Ollama not found." -ForegroundColor Red
    Write-Host "  Please download and install from: https://ollama.com/download/windows" -ForegroundColor Yellow
    $install = Read-Host "Open Ollama download page? (y/n)"
    if ($install -eq 'y') {
        Start-Process "https://ollama.com/download/windows"
        Write-Host "Please install Ollama and run this script again." -ForegroundColor Yellow
        exit 1
    } else {
        Write-Host "Please install Ollama before running the application." -ForegroundColor Red
        exit 1
    }
}

# Check UV
Write-Host "Checking UV package manager..." -ForegroundColor Yellow
if (Test-Command uv) {
    Write-Host "✓ UV found" -ForegroundColor Green
} else {
    Write-Host "✗ UV not found." -ForegroundColor Red
    Write-Host "  Install with: powershell -c `"irm https://astral.sh/uv/install.ps1 | iex`"" -ForegroundColor Yellow
    $install = Read-Host "Do you want to install UV now? (y/n)"
    if ($install -eq 'y') {
        try {
            # Download and execute UV installer
            irm https://astral.sh/uv/install.ps1 | iex
            Write-Host "✓ UV installed successfully" -ForegroundColor Green
        } catch {
            Write-Host "Failed to install UV. You can also install with: pip install uv" -ForegroundColor Red
            $pipInstall = Read-Host "Try installing with pip? (y/n)"
            if ($pipInstall -eq 'y') {
                pip install uv
            } else {
                exit 1
            }
        }
    } else {
        Write-Host "Please install UV before continuing." -ForegroundColor Red
        exit 1
    }
}

# Pull tinyllama model if not present
Write-Host "Checking for tinyllama model..." -ForegroundColor Yellow
$models = ollama list 2>$null
if ($models -match "tinyllama") {
    Write-Host "✓ tinyllama model found" -ForegroundColor Green
} else {
    Write-Host "✗ tinyllama model not found" -ForegroundColor Red
    $install = Read-Host "Do you want to download tinyllama model? (~600MB) (y/n)"
    if ($install -eq 'y') {
        Write-Host "Downloading tinyllama model..." -ForegroundColor Yellow
        ollama pull tinyllama
        Write-Host "✓ Model downloaded" -ForegroundColor Green
    }
}

# Create virtual environment
Write-Host "Creating virtual environment..." -ForegroundColor Yellow
if (Test-Path ".venv") {
    Write-Host "✓ Virtual environment already exists" -ForegroundColor Green
} else {
    uv venv
    Write-Host "✓ Virtual environment created" -ForegroundColor Green
}

# Activate virtual environment and install dependencies
Write-Host "Installing dependencies..." -ForegroundColor Yellow
& .\.venv\Scripts\Activate.ps1
uv pip install -r requirements.txt
Write-Host "✓ Dependencies installed" -ForegroundColor Green

# Create .env file if not exists
if (!(Test-Path ".env")) {
    Write-Host "Creating .env file..." -ForegroundColor Yellow
    Copy-Item ".env.example" ".env"
    Write-Host "✓ .env file created from template" -ForegroundColor Green
    Write-Host "  Note: Edit .env if you need to change the model or add an API key" -ForegroundColor Cyan
} else {
    Write-Host "✓ .env file already exists" -ForegroundColor Green
}

# Check if Ollama service is running
Write-Host "Checking Ollama service..." -ForegroundColor Yellow
if (Test-URL "http://localhost:11434/api/tags") {
    Write-Host "✓ Ollama service is running" -ForegroundColor Green
} else {
    Write-Host "Starting Ollama service..." -ForegroundColor Yellow
    Start-Process ollama -ArgumentList "serve" -WindowStyle Hidden
    Start-Sleep -Seconds 3
    if (Test-URL "http://localhost:11434/api/tags") {
        Write-Host "✓ Ollama service started" -ForegroundColor Green
    } else {
        Write-Host "⚠ Could not start Ollama automatically." -ForegroundColor Yellow
        Write-Host "  Please ensure Ollama is running (check system tray)" -ForegroundColor Yellow
    }
}

Write-Host ""
Write-Host "================================" -ForegroundColor Cyan
Write-Host "Setup Complete!" -ForegroundColor Green
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "To run the application:" -ForegroundColor Yellow
Write-Host "  1. Activate virtual environment: .\.venv\Scripts\activate" -ForegroundColor White
Write-Host "  2. Run the application: python main.py" -ForegroundColor White
Write-Host ""
Write-Host "Or run this one-liner:" -ForegroundColor Yellow
Write-Host "  .\.venv\Scripts\activate; python main.py" -ForegroundColor White
Write-Host ""
Write-Host "To run tests:" -ForegroundColor Yellow
Write-Host "  python test_main.py" -ForegroundColor White
Write-Host ""
Write-Host "Press any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")

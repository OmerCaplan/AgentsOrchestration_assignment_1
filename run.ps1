# Quick run script for Ollama Chat Application (PowerShell)

Write-Host "Starting Ollama Chat Application..." -ForegroundColor Cyan
Write-Host ""

# Check if virtual environment exists
if (!(Test-Path ".venv")) {
    Write-Host "Virtual environment not found!" -ForegroundColor Red
    Write-Host "Please run setup.ps1 first." -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

# Function to check if URL is accessible
function Test-URL {
    param($URL)
    try {
        Invoke-WebRequest -Uri $URL -UseBasicParsing -TimeoutSec 5 -ErrorAction Stop | Out-Null
        return $true
    } catch {
        return $false
    }
}

# Check if Ollama is running
if (!(Test-URL "http://localhost:11434/api/tags")) {
    Write-Host "Starting Ollama service..." -ForegroundColor Yellow
    Start-Process ollama -ArgumentList "serve" -WindowStyle Hidden
    Start-Sleep -Seconds 3
}

# Activate virtual environment and run app
& .\.venv\Scripts\Activate.ps1
python main.py

Write-Host ""
Write-Host "Application closed." -ForegroundColor Cyan
Read-Host "Press Enter to exit"

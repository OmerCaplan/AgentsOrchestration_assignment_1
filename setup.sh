#!/bin/bash

# Ollama Chat Application Setup Script
# For macOS/Linux systems

set -e  # Exit on error

echo "================================"
echo "Ollama Chat Application Setup"
echo "================================"
echo ""

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check Python
echo "Checking Python installation..."
if command_exists python3; then
    PYTHON_VERSION=$(python3 --version 2>&1 | grep -oE '[0-9]+\.[0-9]+')
    echo "✓ Python $PYTHON_VERSION found"
else
    echo "✗ Python not found. Please install Python 3.8 or higher."
    exit 1
fi

# Check Ollama
echo "Checking Ollama installation..."
if command_exists ollama; then
    echo "✓ Ollama found"
    echo "  Available models:"
    ollama list 2>/dev/null | head -5 || echo "  (Could not list models)"
else
    echo "✗ Ollama not found."
    echo "  Install with: curl -fsSL https://ollama.com/install.sh | sh"
    read -p "Do you want to install Ollama now? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        curl -fsSL https://ollama.com/install.sh | sh
    else
        echo "Please install Ollama before running the application."
        exit 1
    fi
fi

# Check UV
echo "Checking UV package manager..."
if command_exists uv; then
    echo "✓ UV found"
else
    echo "✗ UV not found."
    echo "  Install with: curl -LsSf https://astral.sh/uv/install.sh | sh"
    read -p "Do you want to install UV now? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        curl -LsSf https://astral.sh/uv/install.sh | sh
        export PATH="$HOME/.cargo/bin:$PATH"
    else
        echo "Please install UV before continuing."
        exit 1
    fi
fi

# Pull tinyllama model if not present
echo "Checking for tinyllama model..."
if ollama list 2>/dev/null | grep -q "tinyllama"; then
    echo "✓ tinyllama model found"
else
    echo "✗ tinyllama model not found"
    read -p "Do you want to download tinyllama model? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        ollama pull tinyllama
    fi
fi

# Create virtual environment
echo "Creating virtual environment..."
if [ -d ".venv" ]; then
    echo "✓ Virtual environment already exists"
else
    uv venv
    echo "✓ Virtual environment created"
fi

# Activate virtual environment and install dependencies
echo "Installing dependencies..."
source .venv/bin/activate
uv pip install -r requirements.txt
echo "✓ Dependencies installed"

# Create .env file if not exists
if [ ! -f ".env" ]; then
    echo "Creating .env file..."
    cp .env.example .env
    echo "✓ .env file created from template"
    echo "  Note: Edit .env if you need to change the model or add an API key"
else
    echo "✓ .env file already exists"
fi

# Start Ollama if not running
echo "Checking Ollama service..."
if curl -s http://localhost:11434/api/tags >/dev/null 2>&1; then
    echo "✓ Ollama service is running"
else
    echo "Starting Ollama service..."
    ollama serve >/dev/null 2>&1 &
    sleep 3
    if curl -s http://localhost:11434/api/tags >/dev/null 2>&1; then
        echo "✓ Ollama service started"
    else
        echo "⚠ Could not start Ollama automatically. Please run 'ollama serve' in another terminal."
    fi
fi

echo ""
echo "================================"
echo "Setup Complete!"
echo "================================"
echo ""
echo "To run the application:"
echo "  1. Activate the virtual environment: source .venv/bin/activate"
echo "  2. Run the application: python main.py"
echo ""
echo "Or run this one-liner:"
echo "  source .venv/bin/activate && python main.py"
echo ""
echo "To run tests:"
echo "  python test_main.py"
echo ""

#!/bin/bash
# Setup script for CMS AI Resume Screening Pilot (macOS/Linux)
# Creates virtual environment and installs dependencies

echo "============================================"
echo "CMS AI Resume Screening Pilot - Setup"
echo "============================================"
echo ""

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8+ from https://www.python.org"
    echo ""
    echo "On macOS with Homebrew:"
    echo "  brew install python3"
    echo ""
    echo "On Ubuntu/Debian:"
    echo "  sudo apt-get install python3 python3-venv"
    echo ""
    exit 1
fi

echo "Python found:"
python3 --version
echo ""

# Create virtual environment
if [ -d "venv" ]; then
    echo "Virtual environment already exists at: venv/"
    echo ""
    read -p "Do you want to recreate it? (y/n): " -n 1 -r
    echo ""
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "Removing existing virtual environment..."
        rm -rf venv
        echo "Creating new virtual environment..."
        python3 -m venv venv
        if [ $? -ne 0 ]; then
            echo "ERROR: Failed to create virtual environment"
            exit 1
        fi
        echo "Virtual environment created successfully."
    else
        echo "Skipping virtual environment creation."
    fi
else
    echo "Creating virtual environment..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "ERROR: Failed to create virtual environment"
        exit 1
    fi
    echo "Virtual environment created successfully."
fi

echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to activate virtual environment"
    exit 1
fi
echo "Virtual environment activated."
echo ""

# Upgrade pip
echo "Upgrading pip..."
python -m pip install --upgrade pip
if [ $? -ne 0 ]; then
    echo "WARNING: Failed to upgrade pip (continuing anyway)"
fi
echo ""

# Install requirements
echo "Installing dependencies from requirements.txt..."
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install dependencies"
    exit 1
fi
echo ""
echo "Dependencies installed successfully."
echo ""

# Verify installation
echo "Verifying installation..."
python -c "import streamlit; print('✓ Streamlit installed')" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "WARNING: Streamlit not verified"
else
    echo "✓ Core dependencies verified"
fi
echo ""

echo "============================================"
echo "Setup Complete!"
echo "============================================"
echo ""
echo "Next steps:"
echo "  1. Run the application: bash run_app.sh"
echo "  2. Or run demo: python -m src.main --demo"
echo ""
echo "The virtual environment is now active."
echo "You can work in the project, and use:"
echo "  deactivate  - to deactivate the virtual environment"
echo "  bash run_app.sh - to start the Streamlit dashboard"
echo ""

read -p "Press Enter to continue..."

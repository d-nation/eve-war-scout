#!/bin/bash
# Eve War Scout - Simplified macOS Setup (No Homebrew Required)

set -e

echo "======================================"
echo "Eve War Scout - Simple macOS Setup"
echo "======================================"
echo ""

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed."
    echo "Please install Python from: https://www.python.org/downloads/"
    echo "Download the macOS installer and run it."
    exit 1
fi

echo "✓ Python 3 found: $(python3 --version)"

# Check if Tesseract is installed
if ! command -v tesseract &> /dev/null; then
    echo ""
    echo "⚠️  Tesseract OCR is not installed."
    echo ""
    echo "Installation options:"
    echo ""
    echo "Option 1 - Install via Homebrew (Recommended):"
    echo "  brew install tesseract"
    echo ""
    echo "Option 2 - Install via MacPorts:"
    echo "  sudo port install tesseract"
    echo ""
    echo "For detailed instructions, see: INSTALL_TESSERACT.md"
    echo ""
    echo "After installing Tesseract, run this script again."
    echo ""
    read -p "Press Enter to continue anyway (you can install Tesseract later)..."
else
    echo "✓ Tesseract OCR found: $(tesseract --version 2>&1 | head -n1)"
fi

# Create virtual environment
echo ""
echo "Creating Python virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip --quiet

# Install dependencies
echo "Installing Python dependencies..."
pip install -r requirements.txt --quiet

echo ""
echo "======================================"
echo "✓ Setup Complete!"
echo "======================================"
echo ""
echo "To run Eve War Scout:"
echo "  ./run.sh"
echo ""
if ! command -v tesseract &> /dev/null; then
    echo "⚠️  REMEMBER: Install Tesseract OCR before running!"
    echo ""
fi

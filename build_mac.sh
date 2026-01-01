#!/bin/bash
# Build standalone macOS application using PyInstaller

set -e

echo "======================================"
echo "Building Eve War Scout for macOS"
echo "======================================"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Error: Virtual environment not found."
    echo "Please run setup_mac.sh first."
    exit 1
fi

# Activate virtual environment
source venv/bin/activate

# Build with PyInstaller
echo "Building standalone application..."
pyinstaller --clean \
    --onefile \
    --windowed \
    --name "EveWarScout" \
    --add-data "config.json:." \
    --hidden-import PIL._tkinter_finder \
    --paths . \
    src/main.py

echo ""
echo "======================================"
echo "✓ Build Complete!"
echo "======================================"
echo ""
echo "Standalone application created at:"
echo "  dist/EveWarScout"
echo ""
echo "Note: Tesseract OCR must still be installed on the system to run."
echo ""

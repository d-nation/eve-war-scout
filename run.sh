#!/bin/bash
# Eve War Scout - macOS/Linux Launcher

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Error: Virtual environment not found."
    echo "Please run setup_mac.sh first to install dependencies."
    exit 1
fi

# Activate virtual environment
source venv/bin/activate

# Run the application as a module
python -m src.main

# Deactivate when done
deactivate

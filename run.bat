@echo off
REM Eve War Scout - Windows Launcher

REM Check if virtual environment exists
if not exist "venv\Scripts\activate.bat" (
    echo Error: Virtual environment not found.
    echo Please run setup_windows.bat first to install dependencies.
    pause
    exit /b 1
)

REM Activate virtual environment and run
call venv\Scripts\activate.bat
python -m src.main

@echo off
REM Eve War Scout - Windows Installation Script

echo ======================================
echo Eve War Scout - Windows Setup
echo ======================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed.
    echo Please install Python 3.9 or higher from: https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation!
    pause
    exit /b 1
)

echo [OK] Python found

REM Check if Tesseract is installed
tesseract --version >nul 2>&1
if errorlevel 1 (
    echo.
    echo Warning: Tesseract OCR is not installed.
    echo Please download and install Tesseract from:
    echo https://github.com/UB-Mannheim/tesseract/wiki
    echo.
    echo After installation, add Tesseract to your PATH or install it to:
    echo C:\Program Files\Tesseract-OCR
    echo.
    echo Press any key to continue anyway (you can install Tesseract later)...
    pause >nul
) else (
    echo [OK] Tesseract OCR found
)

REM Create virtual environment
echo.
echo Creating Python virtual environment...
python -m venv venv

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install dependencies
echo Installing Python dependencies...
pip install -r requirements.txt

echo.
echo ======================================
echo [OK] Installation Complete!
echo ======================================
echo.
echo To run Eve War Scout:
echo   run.bat
echo.
echo Or manually:
echo   venv\Scripts\activate.bat
echo   python src\main.py
echo.
pause

@echo off
REM Build standalone Windows application using PyInstaller

echo ======================================
echo Building Eve War Scout for Windows
echo ======================================
echo.

REM Check if virtual environment exists
if not exist "venv\Scripts\activate.bat" (
    echo Error: Virtual environment not found.
    echo Please run setup_windows.bat first.
    pause
    exit /b 1
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Build with PyInstaller
echo Building standalone application...
pyinstaller --clean ^
    --onefile ^
    --windowed ^
    --name "EveWarScout" ^
    --add-data "config.json;." ^
    --hidden-import PIL._tkinter_finder ^
    --paths . ^
    src\main.py

echo.
echo ======================================
echo [OK] Build Complete!
echo ======================================
echo.
echo Standalone application created at:
echo   dist\EveWarScout.exe
echo.
echo Note: Tesseract OCR must still be installed on the system to run.
echo.
pause

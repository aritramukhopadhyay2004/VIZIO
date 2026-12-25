@echo off
REM Attendance Management Dashboard - Quick Start Script
REM This script will install dependencies and start the Flask application

echo.
echo ========================================
echo Attendance Management Dashboard
echo Quick Start Script
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/
    pause
    exit /b 1
)

echo Step 1: Installing Python dependencies...
echo.
pip install -r requirements.txt

if errorlevel 1 (
    echo Error: Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.

REM Check if database exists
if exist attendance.db (
    echo Database already exists.
    echo Starting Flask application...
    echo.
    echo Open your browser and go to: http://localhost:5000
    echo.
    python app.py
) else (
    echo Database not found. Running migration...
    echo.
    python migrate_data.py
    
    if errorlevel 1 (
        echo Error: Migration failed
        pause
        exit /b 1
    )
    
    echo.
    echo ========================================
    echo Migration Complete!
    echo ========================================
    echo.
    echo Starting Flask application...
    echo.
    echo Open your browser and go to: http://localhost:5000
    echo.
    python app.py
)

pause

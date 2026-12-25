#!/bin/bash

# Attendance Management Dashboard - Quick Start Script
# This script will install dependencies and start the Flask application

echo ""
echo "========================================"
echo "Attendance Management Dashboard"
echo "Quick Start Script"
echo "========================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    echo "Please install Python 3.8+ from https://www.python.org/"
    exit 1
fi

echo "Step 1: Installing Python dependencies..."
echo ""

pip3 install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "Error: Failed to install dependencies"
    exit 1
fi

echo ""
echo "========================================"
echo "Setup Complete!"
echo "========================================"
echo ""

# Check if database exists
if [ -f "attendance.db" ]; then
    echo "Database already exists."
    echo "Starting Flask application..."
    echo ""
    echo "Open your browser and go to: http://localhost:5000"
    echo ""
    python3 app.py
else
    echo "Database not found. Running migration..."
    echo ""
    python3 migrate_data.py
    
    if [ $? -ne 0 ]; then
        echo "Error: Migration failed"
        exit 1
    fi
    
    echo ""
    echo "========================================"
    echo "Migration Complete!"
    echo "========================================"
    echo ""
    echo "Starting Flask application..."
    echo ""
    echo "Open your browser and go to: http://localhost:5000"
    echo ""
    python3 app.py
fi

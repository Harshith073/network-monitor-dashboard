#!/bin/bash

# Network Monitor Dashboard Start Script

echo "========================================"
echo "Network Monitor Dashboard"
echo "========================================"
echo ""

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    echo "ERROR: This script must be run with sudo/root privileges"
    echo "Please run: sudo ./start.sh"
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Creating one..."
    python3 -m venv venv
    source venv/bin/activate
    echo "Installing dependencies..."
    pip install -r requirements.txt
else
    source venv/bin/activate
fi

# Start the application
echo ""
echo "Starting Network Monitor Dashboard..."
echo ""
python3 app.py

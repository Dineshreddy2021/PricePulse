#!/bin/bash

# PricePulse Startup Script

echo "Starting PricePulse..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r backend/requirements.txt

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "Warning: .env file not found!"
    echo "Please create a .env file with your SERPAPI_KEY and other configuration."
    echo "See README.md for details."
fi

# Initialize database
echo "Initializing database..."
python3 -c "from backend.models import init_db; init_db()"

# Start the Flask server
echo "Starting Flask server..."
echo "Backend will run on http://localhost:5001"
echo "Open frontend/index.html in your browser or use a local web server"
echo ""
python3 run.py


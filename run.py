#!/usr/bin/env python3
"""
Run script for PricePulse Flask application
Run this from the project root directory
"""
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backend.app import app
from backend.models import init_db

if __name__ == '__main__':
    # Initialize database if needed
    init_db()
    
    # Run the app
    port = int(os.getenv('PORT', 5001))
    debug = os.getenv('DEBUG', 'True').lower() == 'true'
    
    print(f"Starting PricePulse server on http://localhost:{port}")
    print(f"Debug mode: {debug}")
    
    app.run(host='0.0.0.0', port=port, debug=debug)


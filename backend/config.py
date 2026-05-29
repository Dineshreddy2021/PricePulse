import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Base directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Database configuration
DATABASE_PATH = os.getenv('DATABASE_PATH', str(BASE_DIR / 'database' / 'pricepulse.db'))

# Flask configuration
SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'

# SerpAPI configuration
SERPAPI_KEY = os.getenv('SERPAPI_KEY', 'e17aeb87ad7a3f5dadaf9615135e56ec8cdf514d75c7bfc0cb27c1a9e555633c')

# Gemini API configuration
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')

# JWT configuration
JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', SECRET_KEY)
JWT_ACCESS_TOKEN_EXPIRES = 86400  # 24 hours

# CORS configuration - Allow all origins for development
# In production, set CORS_ORIGINS environment variable to specific origins
_cors_origins_env = os.getenv('CORS_ORIGINS', '')
if not _cors_origins_env:
    # Default to allowing localhost:3000 (Next.js dev server) for development
    CORS_ORIGINS = ['http://localhost:3000', 'http://127.0.0.1:3000']
else:
    # Parse comma-separated list of origins
    CORS_ORIGINS = [origin.strip() for origin in _cors_origins_env.split(',')]

# Target platforms for filtering
TARGET_PLATFORMS = ['Meesho', 'Flipkart', 'Amazon']


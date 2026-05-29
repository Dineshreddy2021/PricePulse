# Quick Setup Guide

## Prerequisites
1. Python 3.8+
2. SerpAPI account and API key

## Quick Start

### Option 1: Using the startup script (Recommended)
```bash
./start.sh
```

### Option 2: Manual setup

1. **Create virtual environment:**
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. **Install dependencies:**
```bash
pip install -r backend/requirements.txt
```

3. **Create .env file:**
Create a `.env` file in the project root with:
```
SERPAPI_KEY=your_key_here
SECRET_KEY=your_secret_key
JWT_SECRET_KEY=your_jwt_secret
DEBUG=True
PORT=5001
```

4. **Initialize database:**
```bash
python3 -c "from backend.models import init_db; init_db()"
```

5. **Run the application:**
```bash
# From project root
python3 run.py

# Or directly
cd backend
python3 app.py
```

6. **Open frontend:**
- Option A: Open `frontend/index.html` directly in browser
- Option B: Use a local server:
```bash
cd frontend
python3 -m http.server 8000
# Then visit http://localhost:8000
```

## Important Notes

- The backend runs on `http://localhost:5001`
- Make sure port 5001 is free before starting
- The frontend API calls are configured for `http://localhost:5001/api`
- If you change the backend port, update `API_BASE_URL` in `frontend/js/api.js`

## Troubleshooting

**Import errors:**
- Make sure you're running from the project root directory
- Use `python3 run.py` from the root, not from the backend directory

**Port already in use:**
```bash
# Find process using port 5001
lsof -i :5001
# Kill it
kill -9 <PID>
```

**Database errors:**
- Delete `database/pricepulse.db` and reinitialize
- Make sure the `database/` directory exists


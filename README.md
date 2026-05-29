# PricePulse - Price Comparison Application

PricePulse is a modern web application that allows users to compare product prices, reviews, and availability across Meesho, Flipkart, and Amazon using SerpAPI's Google Shopping API.

## Features

- 🔐 User Authentication (Login/Signup)
- 🔍 Product Search by name or URL
- 📊 Side-by-side price comparison
- ⭐ Product ratings and reviews
- 📱 Responsive modern UI with Tailwind CSS
- 💾 Search history tracking
- 🎯 Filtered results from Meesho, Flipkart, and Amazon

## Technology Stack

- **Backend**: Python Flask
- **Frontend**: HTML, CSS, JavaScript with Tailwind CSS
- **Database**: SQLite
- **API**: SerpAPI Google Shopping API
- **Authentication**: JWT (JSON Web Tokens)

## Project Structure

```
PricePulse/
├── backend/
│   ├── app.py                 # Main Flask application
│   ├── models.py              # Database models
│   ├── auth.py                # Authentication utilities
│   ├── api_service.py         # SerpAPI integration
│   ├── config.py              # Configuration
│   └── requirements.txt       # Python dependencies
├── frontend/
│   ├── index.html             # Main page
│   ├── login.html             # Login page
│   ├── signup.html            # Signup page
│   ├── compare.html           # Product comparison page
│   ├── dashboard.html         # User dashboard
│   ├── css/
│   │   └── styles.css         # Custom styles
│   └── js/
│       ├── api.js             # API calls
│       ├── auth.js            # Authentication logic
│       └── compare.js         # Comparison logic
├── database/
│   └── pricepulse.db         # SQLite database (created automatically)
└── README.md
```

## Setup Instructions

### 1. Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- SerpAPI account and API key ([Get one here](https://serpapi.com/))

### 2. Backend Setup

1. Navigate to the project directory:
```bash
cd PricePulse
```

2. Create a virtual environment (recommended):
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install Python dependencies:
```bash
cd backend
pip install -r requirements.txt
```

4. Create a `.env` file in the project root:
```bash
# SerpAPI Configuration
SERPAPI_KEY=your_serpapi_key_here

# Flask Configuration
SECRET_KEY=your_secret_key_here
JWT_SECRET_KEY=your_jwt_secret_key_here
DEBUG=True
PORT=5001

# Database Configuration
DATABASE_PATH=database/pricepulse.db

# CORS Configuration
CORS_ORIGINS=http://localhost:5001,http://127.0.0.1:5001
```

5. Initialize the database:
```bash
python -c "from backend.models import init_db; init_db()"
```

### 3. Running the Application

1. Start the Flask backend server:
```bash
cd backend
python app.py
```

The backend will run on `http://localhost:5001`

2. Open the frontend:
   - Simply open `frontend/index.html` in your web browser, or
   - Use a local web server (recommended):
```bash
# Using Python's built-in server
cd frontend
python3 -m http.server 8000
```

Then navigate to `http://localhost:8000` in your browser.

### 4. Using the Application

1. **Sign Up**: Create a new account at `/signup.html`
2. **Login**: Sign in at `/login.html`
3. **Search**: Enter a product name or paste a product URL on the home page
4. **Compare**: View side-by-side comparison of prices across platforms
5. **Dashboard**: Check your search history in the dashboard

## API Endpoints

### Authentication
- `POST /api/auth/signup` - Register new user
- `POST /api/auth/login` - User login
- `GET /api/auth/me` - Get current user info (protected)

### Products
- `POST /api/products/search` - Search products (protected)
- `GET /api/products/comparison/:query` - Get comparison for query (protected)
- `POST /api/products/save` - Save search (protected)
- `GET /api/products/history` - Get user search history (protected)

## Environment Variables

- `SERPAPI_KEY` - Your SerpAPI authentication key (required)
- `SECRET_KEY` - Flask secret key for sessions
- `JWT_SECRET_KEY` - JWT token secret key
- `DEBUG` - Enable/disable debug mode (True/False)
- `PORT` - Port number for Flask server (default: 5001)
- `DATABASE_PATH` - Path to SQLite database file
- `CORS_ORIGINS` - Allowed CORS origins (comma-separated)

## Database Schema

### Users
- id, username, email, password_hash, created_at

### Searches
- id, user_id, query, created_at

### Products
- id, search_id, title, price, source, rating, reviews, availability, product_link, thumbnail, created_at

### Comparisons
- id, user_id, product_name, created_at

## Troubleshooting

### Port Already in Use
If port 5001 is already in use:
```bash
# Find and kill the process
lsof -ti:5001 | xargs kill -9

# Or change the PORT in .env file
```

### API Key Issues
- Make sure your SerpAPI key is valid and has credits
- Check the `.env` file has the correct key

### Database Issues
- Delete `database/pricepulse.db` and reinitialize:
```bash
rm database/pricepulse.db
python -c "from backend.models import init_db; init_db()"
```

## Development

### Running in Development Mode
Set `DEBUG=True` in your `.env` file for detailed error messages and auto-reload.

### Testing
Test the API endpoints using tools like Postman or curl:
```bash
# Health check
curl http://localhost:5001/api/health

# Login
curl -X POST http://localhost:5001/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","password":"testpass"}'
```

## License

This project is for educational purposes.

## Support

For issues or questions, please check:
- SerpAPI Documentation: https://serpapi.com/google-shopping-api
- Flask Documentation: https://flask.palletsprojects.com/


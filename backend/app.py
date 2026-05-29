from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager, get_jwt_identity
from flask_jwt_extended.exceptions import JWTDecodeError, NoAuthorizationError, InvalidHeaderError
from backend.config import SECRET_KEY, JWT_SECRET_KEY, CORS_ORIGINS, DATABASE_PATH
from backend.models import init_db, User, Search, Product, Comparison
from backend.auth import login_user, register_user, jwt_required, get_current_user
from backend.api_service import search_products, get_product_comparison, extract_product_name_from_url
from backend.ai_service import get_ai_insights
import os
import logging

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = SECRET_KEY
app.config['JWT_SECRET_KEY'] = JWT_SECRET_KEY
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = 86400  # 24 hours

# Initialize extensions
# Configure CORS to allow requests from frontend
# Note: supports_credentials=False because we use JWT tokens in headers, not cookies
CORS(app, 
     origins=CORS_ORIGINS,
     methods=['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'],
     allow_headers=['Content-Type', 'Authorization'],
     supports_credentials=False)
jwt = JWTManager(app)

# JWT error handlers
@jwt.expired_token_loader
def expired_token_callback(jwt_header, jwt_payload):
    logger.debug(f"Expired token - Header: {jwt_header}, Payload: {jwt_payload}")
    logger.debug(f"Request headers: {dict(request.headers)}")
    return jsonify({'error': 'Token has expired'}), 401

@jwt.invalid_token_loader
def invalid_token_callback(error):
    logger.debug(f"Invalid token error: {error}")
    logger.debug(f"Request headers: {dict(request.headers)}")
    logger.debug(f"Authorization header: {request.headers.get('Authorization', 'NOT FOUND')}")
    return jsonify({'error': 'Invalid token'}), 401

@jwt.unauthorized_loader
def missing_token_callback(error):
    logger.debug(f"Unauthorized - Missing token error: {error}")
    logger.debug(f"Request headers: {dict(request.headers)}")
    logger.debug(f"Authorization header: {request.headers.get('Authorization', 'NOT FOUND')}")
    logger.debug(f"Request method: {request.method}, Path: {request.path}")
    return jsonify({'error': 'Authorization header is missing or invalid'}), 401

# Request logging middleware
@app.before_request
def log_request_info():
    if request.path.startswith('/api/products/search'):
        logger.debug(f"=== Request to {request.path} ===")
        logger.debug(f"Method: {request.method}")
        logger.debug(f"Headers: {dict(request.headers)}")
        logger.debug(f"Authorization: {request.headers.get('Authorization', 'NOT FOUND')}")
        logger.debug(f"Content-Type: {request.headers.get('Content-Type', 'NOT FOUND')}")
        if request.is_json:
            logger.debug(f"JSON Body: {request.get_json()}")

# Initialize database
init_db()

# Health check endpoint
@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'message': 'PricePulse API is running'})

# Authentication endpoints
@app.route('/api/auth/signup', methods=['POST'])
def signup():
    try:
        data = request.get_json()
        username = data.get('username', '').strip()
        email = data.get('email', '').strip()
        password = data.get('password', '')
        
        if not username or not email or not password:
            return jsonify({'error': 'Username, email, and password are required'}), 400
        
        if len(password) < 6:
            return jsonify({'error': 'Password must be at least 6 characters'}), 400
        
        token, error = register_user(username, email, password)
        if error:
            return jsonify({'error': error}), 400
        
        user = User.get_by_username(username)
        return jsonify({
            'message': 'User created successfully',
            'token': token,
            'user': user.to_dict()
        }), 201
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/auth/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        username = data.get('username', '').strip()
        password = data.get('password', '')
        
        if not username or not password:
            return jsonify({'error': 'Username and password are required'}), 400
        
        token, error = login_user(username, password)
        if error:
            return jsonify({'error': error}), 401
        
        user = User.get_by_username(username)
        return jsonify({
            'message': 'Login successful',
            'token': token,
            'user': user.to_dict()
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/auth/me', methods=['GET'])
@jwt_required()
def get_current_user_info():
    try:
        user = get_current_user()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({'user': user.to_dict()}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Product endpoints
@app.route('/api/products/search', methods=['POST'])
@jwt_required()
def search_products_endpoint():
    try:
        logger.debug(f"Search endpoint called - Headers: {dict(request.headers)}")
        logger.debug(f"Authorization header: {request.headers.get('Authorization', 'NOT FOUND')}")
        user = get_current_user()
        logger.debug(f"Current user: {user.username if user else 'None'}")
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        data = request.get_json()
        query = data.get('query', '').strip()
        location = data.get('location', 'India')
        
        if not query:
            return jsonify({'error': 'Query is required'}), 400
        
        # Search products
        result = search_products(query, location=location, gl="in", hl="en")
        
        if not result['success']:
            return jsonify({'error': result.get('error', 'Search failed')}), 500
        
        # Save search to history
        search_id = Search.create(user.id, query)
        
        # Save products to database
        for product in result['data']:
            Product.create(
                search_id=search_id,
                title=product['title'],
                price=product.get('price', 0),
                source=product['source'],
                rating=product.get('rating'),
                reviews=product.get('reviews', 0),
                availability=product.get('availability'),
                product_link=product.get('product_link'),
                thumbnail=product.get('thumbnail')
            )
        
        return jsonify({
            'success': True,
            'query': query,
            'products': result['data'],
            'total_results': result['total_results']
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/products/comparison/<query>', methods=['GET'])
@jwt_required()
def get_comparison(query):
    try:
        user = get_current_user()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        location = request.args.get('location', 'India')
        
        # Get comparison data
        result = get_product_comparison(query, location=location, gl="in", hl="en")
        
        if not result['success']:
            return jsonify({'error': result.get('error', 'Comparison failed')}), 500
        
        # Save comparison
        Comparison.create(user.id, query)
        
        return jsonify(result), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/products/save', methods=['POST'])
@jwt_required()
def save_search():
    try:
        user = get_current_user()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        data = request.get_json()
        query = data.get('query', '').strip()
        
        if not query:
            return jsonify({'error': 'Query is required'}), 400
        
        search_id = Search.create(user.id, query)
        
        return jsonify({
            'message': 'Search saved successfully',
            'search_id': search_id
        }), 201
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/products/history', methods=['GET'])
@jwt_required()
def get_search_history():
    try:
        user = get_current_user()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        limit = request.args.get('limit', 20, type=int)
        history = Search.get_user_history(user.id, limit)
        
        return jsonify({
            'history': history,
            'total': len(history)
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/products/ai-insights', methods=['POST'])
@jwt_required()
def get_ai_insights_endpoint():
    try:
        logger.debug(f"=== AI Insights endpoint called ===")
        logger.debug(f"Method: {request.method}")
        logger.debug(f"Headers: {dict(request.headers)}")
        logger.debug(f"Authorization header: {request.headers.get('Authorization', 'NOT FOUND')}")
        
        user = get_current_user()
        logger.debug(f"Current user: {user.username if user else 'None'}")
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        data = request.get_json()
        query = data.get('query', '').strip()
        products = data.get('products', [])
        
        logger.debug(f"Query: {query}")
        logger.debug(f"Products count: {len(products) if products else 0}")
        if products:
            logger.debug(f"Product sources: {[p.get('source', 'Unknown') for p in products[:5]]}")  # Log first 5 sources
        
        if not query:
            logger.debug("Error: Query is required")
            return jsonify({'error': 'Query is required'}), 400
        
        if not products or len(products) == 0:
            logger.debug("Error: Products list is required")
            return jsonify({'error': 'Products list is required'}), 400
        
        # Get AI insights
        logger.debug("Calling get_ai_insights()...")
        result = get_ai_insights(query, products)
        
        logger.debug(f"AI insights result success: {result.get('success', False)}")
        if result.get('success'):
            logger.debug(f"Insight generated (length: {len(result.get('insight', ''))} chars)")
            logger.debug(f"Price range: ${result.get('lowest_price', 0):.2f} - ${result.get('highest_price', 0):.2f}")
        else:
            logger.debug(f"AI insights error: {result.get('error', 'Unknown error')}")
        
        if not result['success']:
            return jsonify({'error': result.get('error', 'Failed to generate insights')}), 500
        
        return jsonify(result), 200
    
    except Exception as e:
        logger.error(f"Exception in AI insights endpoint: {str(e)}", exc_info=True)
        return jsonify({'error': str(e)}), 500

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    # Initialize database
    init_db()
    
    port = int(os.getenv('PORT', 5001))
    debug = os.getenv('DEBUG', 'True').lower() == 'true'
    print(f"Starting PricePulse server on http://localhost:{port}")
    print(f"Debug mode: {debug}")
    app.run(host='0.0.0.0', port=port, debug=debug)


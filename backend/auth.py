import bcrypt
from flask import jsonify, request
from flask_jwt_extended import (
    create_access_token, 
    verify_jwt_in_request, 
    get_jwt_identity,
    jwt_required
)
from backend.models import User

def hash_password(password):
    """Hash a password using bcrypt"""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password, password_hash):
    """Verify a password against its hash"""
    return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))

def create_token(user):
    """Create JWT token for user"""
    # JWT identity must be a string
    return create_access_token(identity=str(user.id))

def login_user(username, password):
    """Authenticate user and return token"""
    user = User.get_by_username(username)
    if not user:
        return None, "User not found"
    
    if not verify_password(password, user.password_hash):
        return None, "Invalid password"
    
    token = create_token(user)
    return token, None

def register_user(username, email, password):
    """Register a new user"""
    # Check if user already exists
    if User.get_by_username(username):
        return None, "Username already exists"
    
    if User.get_by_email(email):
        return None, "Email already exists"
    
    # Hash password and create user
    password_hash = hash_password(password)
    try:
        user = User.create(username, email, password_hash)
        token = create_token(user)
        return token, None
    except ValueError as e:
        return None, str(e)

# jwt_required is imported from flask_jwt_extended above

def get_current_user():
    """Get current authenticated user"""
    try:
        verify_jwt_in_request()
        user_id_str = get_jwt_identity()
        
        # Ensure we have a valid string identity
        if not user_id_str:
            return None
        
        # Convert string back to integer for database query
        try:
            user_id = int(user_id_str)
        except (ValueError, TypeError):
            return None
        
        user = User.get_by_id(user_id)
        return user
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.debug(f"Error in get_current_user: {e}")
        return None


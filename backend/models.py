import sqlite3
from datetime import datetime
from pathlib import Path
from backend.config import DATABASE_PATH

def get_db_connection():
    """Create and return a database connection"""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize the database with all required tables"""
    # Ensure database directory exists
    Path(DATABASE_PATH).parent.mkdir(parents=True, exist_ok=True)
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Searches table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS searches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            query TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    ''')
    
    # Products table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            search_id INTEGER,
            title TEXT NOT NULL,
            price REAL,
            source TEXT,
            rating REAL,
            reviews INTEGER,
            availability TEXT,
            product_link TEXT,
            thumbnail TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (search_id) REFERENCES searches(id) ON DELETE CASCADE
        )
    ''')
    
    # Comparisons table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS comparisons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            product_name TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    ''')
    
    conn.commit()
    conn.close()
    print(f"Database initialized at {DATABASE_PATH}")

class User:
    def __init__(self, id=None, username=None, email=None, password_hash=None, created_at=None):
        self.id = id
        self.username = username
        self.email = email
        self.password_hash = password_hash
        self.created_at = created_at
    
    @staticmethod
    def create(username, email, password_hash):
        """Create a new user"""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO users (username, email, password_hash)
                VALUES (?, ?, ?)
            ''', (username, email, password_hash))
            conn.commit()
            user_id = cursor.lastrowid
            return User.get_by_id(user_id)
        except sqlite3.IntegrityError as e:
            raise ValueError(f"User already exists: {str(e)}")
        finally:
            conn.close()
    
    @staticmethod
    def get_by_id(user_id):
        """Get user by ID"""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return User(id=row['id'], username=row['username'], 
                       email=row['email'], password_hash=row['password_hash'],
                       created_at=row['created_at'])
        return None
    
    @staticmethod
    def get_by_username(username):
        """Get user by username"""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return User(id=row['id'], username=row['username'],
                       email=row['email'], password_hash=row['password_hash'],
                       created_at=row['created_at'])
        return None
    
    @staticmethod
    def get_by_email(email):
        """Get user by email"""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return User(id=row['id'], username=row['username'],
                       email=row['email'], password_hash=row['password_hash'],
                       created_at=row['created_at'])
        return None
    
    def to_dict(self):
        """Convert user to dictionary"""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'created_at': self.created_at
        }

class Search:
    @staticmethod
    def create(user_id, query):
        """Create a new search"""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO searches (user_id, query)
            VALUES (?, ?)
        ''', (user_id, query))
        conn.commit()
        search_id = cursor.lastrowid
        conn.close()
        return search_id
    
    @staticmethod
    def get_user_history(user_id, limit=20):
        """Get search history for a user"""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM searches
            WHERE user_id = ?
            ORDER BY created_at DESC
            LIMIT ?
        ''', (user_id, limit))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

class Product:
    @staticmethod
    def create(search_id, title, price, source, rating=None, reviews=None, 
               availability=None, product_link=None, thumbnail=None):
        """Create a new product"""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO products (search_id, title, price, source, rating, reviews,
                                availability, product_link, thumbnail)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (search_id, title, price, source, rating, reviews,
              availability, product_link, thumbnail))
        conn.commit()
        product_id = cursor.lastrowid
        conn.close()
        return product_id
    
    @staticmethod
    def get_by_search_id(search_id):
        """Get all products for a search"""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM products
            WHERE search_id = ?
            ORDER BY price ASC
        ''', (search_id,))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

class Comparison:
    @staticmethod
    def create(user_id, product_name):
        """Create a new comparison"""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO comparisons (user_id, product_name)
            VALUES (?, ?)
        ''', (user_id, product_name))
        conn.commit()
        comparison_id = cursor.lastrowid
        conn.close()
        return comparison_id
    
    @staticmethod
    def get_user_comparisons(user_id, limit=20):
        """Get comparison history for a user"""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM comparisons
            WHERE user_id = ?
            ORDER BY created_at DESC
            LIMIT ?
        ''', (user_id, limit))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]


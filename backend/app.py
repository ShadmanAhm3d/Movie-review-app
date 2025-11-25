from flask import Flask, request, jsonify, session
from flask_cors import CORS
import psycopg2
from psycopg2.extras import RealDictCursor
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import os
from functools import wraps

app = Flask(__name__)
app.secret_key = os.urandom(24)
CORS(app, supports_credentials=True)

# Database configuration
DB_CONFIG = {
    'dbname': 'movie_review_db',
    'user': 'postgres',
    'password': 'sa',  # Change this
    'host': 'localhost',
    'port': '5432'
}

def get_db_connection():
    conn = psycopg2.connect(**DB_CONFIG)
    return conn

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        return f(*args, **kwargs)
    return decorated_function

# Initialize database tables
def init_db():
    conn = get_db_connection()
    cur = conn.cursor()
    
    # Users table
    cur.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            username VARCHAR(50) UNIQUE NOT NULL,
            email VARCHAR(100) UNIQUE NOT NULL,
            password_hash VARCHAR(255) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Movies/Reviews table
    cur.execute('''
        CREATE TABLE IF NOT EXISTS reviews (
            id SERIAL PRIMARY KEY,
            user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
            movie_title VARCHAR(200) NOT NULL,
            director VARCHAR(100),
            release_date DATE,
            genre VARCHAR(50),
            rating INTEGER CHECK (rating >= 1 AND rating <= 5),
            theater_experience VARCHAR(20),
            review_text TEXT,
            watched_date DATE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    cur.close()
    conn.close()
    print("Database tables created successfully!")

# Routes
@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    
    if not username or not email or not password:
        return jsonify({'error': 'All fields are required'}), 400
    
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        password_hash = generate_password_hash(password)
        cur.execute(
            'INSERT INTO users (username, email, password_hash) VALUES (%s, %s, %s) RETURNING id',
            (username, email, password_hash)
        )
        user_id = cur.fetchone()[0]
        conn.commit()
        
        session['user_id'] = user_id
        session['username'] = username
        
        return jsonify({
            'message': 'Registration successful',
            'user': {'id': user_id, 'username': username, 'email': email}
        }), 201
    except psycopg2.IntegrityError:
        conn.rollback()
        return jsonify({'error': 'Username or email already exists'}), 400
    finally:
        cur.close()
        conn.close()

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({'error': 'Username and password required'}), 400
    
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    cur.execute('SELECT * FROM users WHERE username = %s', (username,))
    user = cur.fetchone()
    
    cur.close()
    conn.close()
    
    if user and check_password_hash(user['password_hash'], password):
        session['user_id'] = user['id']
        session['username'] = user['username']
        return jsonify({
            'message': 'Login successful',
            'user': {'id': user['id'], 'username': user['username'], 'email': user['email']}
        }), 200
    
    return jsonify({'error': 'Invalid credentials'}), 401

@app.route('/api/logout', methods=['POST'])
@login_required
def logout():
    session.clear()
    return jsonify({'message': 'Logout successful'}), 200

@app.route('/api/reviews', methods=['GET'])
@login_required
def get_reviews():
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    cur.execute('''
        SELECT r.*, u.username 
        FROM reviews r 
        JOIN users u ON r.user_id = u.id 
        WHERE r.user_id = %s 
        ORDER BY r.created_at DESC
    ''', (session['user_id'],))
    
    reviews = cur.fetchall()
    cur.close()
    conn.close()
    
    return jsonify(reviews), 200

@app.route('/api/reviews', methods=['POST'])
@login_required
def create_review():
    data = request.json
    
    required_fields = ['movie_title', 'rating']
    if not all(field in data for field in required_fields):
        return jsonify({'error': 'Movie title and rating are required'}), 400
    
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    cur.execute('''
        INSERT INTO reviews 
        (user_id, movie_title, director, release_date, genre, rating, 
         theater_experience, review_text, watched_date)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING *
    ''', (
        session['user_id'],
        data.get('movie_title'),
        data.get('director'),
        data.get('release_date'),
        data.get('genre'),
        data.get('rating'),
        data.get('theater_experience'),
        data.get('review_text'),
        data.get('watched_date')
    ))
    
    new_review = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()
    
    return jsonify(new_review), 201

@app.route('/api/reviews/<int:review_id>', methods=['DELETE'])
@login_required
def delete_review(review_id):
    conn = get_db_connection()
    cur = conn.cursor()
    
    cur.execute('DELETE FROM reviews WHERE id = %s AND user_id = %s', 
                (review_id, session['user_id']))
    conn.commit()
    
    if cur.rowcount == 0:
        cur.close()
        conn.close()
        return jsonify({'error': 'Review not found'}), 404
    
    cur.close()
    conn.close()
    return jsonify({'message': 'Review deleted'}), 200

@app.route('/api/user', methods=['GET'])
@login_required
def get_current_user():
    return jsonify({
        'id': session['user_id'],
        'username': session['username']
    }), 200

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)

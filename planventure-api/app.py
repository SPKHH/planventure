from flask import Flask, jsonify, request
from dotenv import load_dotenv
from sqlalchemy import text
from flask_cors import CORS
from flask_jwt_extended import (
    get_jwt_identity,
    jwt_required
)
from config import Config
from blueprints.trips import trips_bp
from extensions import db
from jwt_service import (
    init_jwt,
    generate_access_token,
    generate_tokens,
    revoke_token,
    get_current_user_id,
)

app = Flask(__name__)

# Load environment variables
load_dotenv() # was passiert damit?

# Load configuration from Config class
app.config.from_object(Config)

# Configure CORS
CORS(
    app,
    resources={
        r"/*": {
            "origins": app.config["CORS_ORIGINS"],
            "methods": app.config["CORS_METHODS"],
            "allow_headers": app.config["CORS_HEADERS"],
        }
    },
    supports_credentials=app.config["CORS_SUPPORTS_CREDENTIALS"],
)

# Configure SQLAlchemy
db.init_app(app)

# Configure JWT
init_jwt(app)

# Register blueprints
app.register_blueprint(trips_bp)

@app.route('/')
def home():
    return jsonify({"message": "Welcome to PlanVenture API"})

@app.route('/health')
def health_check():
    try:
        db.session.execute(text("SELECT 1"))
        db_status = "connected"
    except Exception as e:
        print(f"Error initializing database: {str(e)}")
        db_status = "disconnected"
    return jsonify({"status": "healthy", "database": db_status})

# db must be completely initialized before importing User
from models.user import User

@app.route('/register', methods=['POST'])
def register():
    """Register a new user account."""
    try:
        email = request.json.get('email')
        password = request.json.get('password')
        
        if not email or not password:
            return jsonify({'error': 'Email and password are required'}), 400
        
        # Check if user already exists
        if User.query.filter_by(email=email.strip().lower()).first():
            return jsonify({'error': 'User with this email already exists'}), 409
        
        # Create new user (validates email and password)
        new_user = User(email=email, password=password)
        db.session.add(new_user)
        db.session.commit()
        
        # Generate tokens for the new user
        access_token, refresh_token = generate_tokens(new_user.id)
        return jsonify({
            'id': new_user.id,
            'email': new_user.email,
            'access_token': access_token,
            'refresh_token': refresh_token
        }), 201
    except ValueError as e:
        # Validation errors from User model
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'An error occurred during registration'}), 500

@app.route('/login', methods=['POST'])
def login():
    email = request.json.get('email')
    password = request.json.get('password')
    
    user = User.query.filter_by(email=email).first()
    if user and user.check_password(password):
        access_token, refresh_token = generate_tokens(user.id)
        return jsonify({
            'message': 'Login successful',
            'access_token': access_token,
            'refresh_token': refresh_token
        }), 200
    return jsonify({'error': 'Invalid credentials'}), 401

# Protected route example
@app.route('/protected')
@jwt_required()
def protected():
    current_user_id = get_current_user_id()
    return jsonify({'user_id': current_user_id}), 200

# Logout route example
@app.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    revoke_token()
    return jsonify({'message': 'Successfully logged out'}), 200

# Refresh token route example
@app.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    current_user_id = get_jwt_identity()
    new_access_token = generate_access_token(current_user_id)
    return jsonify({'access_token': new_access_token}), 200


if __name__ == '__main__':
    app.run(debug=True)
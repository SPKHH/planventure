import os
from datetime import timedelta
from flask import Flask, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)

# Configure SQLAlchemy
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///planventure.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev')
app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'dev')
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=1)

# Configure CORS
CORS(app, resources={
    r"/*": {
        "origins": os.getenv('CORS_ORIGINS', 'http://localhost:3000').split(','),
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})

# Initialize SQLAlchemy
db = SQLAlchemy(app)

# Initialize JWT Manager
jwt = JWTManager(app)

# Import models after db initialization to avoid circular imports
# from models.user import User

@app.route('/')
def home():
    return jsonify({"message": "Welcome to PlanVenture API"})

@app.route('/health')
def health_check():
    try:
        db.engine.execute("SELECT 1")
        db_status = "connected"
    except Exception:
        db_status = "disconnected"
    return jsonify({
        "status": "healthy",
        "database": db_status
    })

# Create database tables
'''def init_db():
    with app.app_context():
        db.create_all()
'''
if __name__ == '__main__':
    # init_db()
    app.run(debug=True)

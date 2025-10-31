from os import environ
from datetime import timedelta
from flask import Flask, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from dotenv import load_dotenv
from sqlalchemy import text

# Load environment variables
load_dotenv()

# Initialize SQLAlchemy
db = SQLAlchemy()

def create_app():
    app = Flask(__name__)

    # Configure CORS
    # CORS(app, 
    #      resources={r"/*": {
    #          "origins": Config.CORS_ORIGINS,
    #          "methods": Config.CORS_METHODS,
    #          "allow_headers": Config.CORS_HEADERS,
    #          "supports_credentials": Config.CORS_SUPPORTS_CREDENTIALS
    #      }})

    # Configure SQLAlchemy
    app.config['SQLALCHEMY_DATABASE_URI'] = environ.get('DATABASE_URL', 'sqlite:///planventure.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
 
    # Initialize extensions
    db.init_app(app)

    @app.route('/')
    def home():
        return jsonify({"message": "Welcome to PlanVenture API"})

    @app.route('/health')
    def health_check():
        try:
            db.session.execute(text("SELECT 1"))
            db_status = "connected"
        except Exception as e:
            db_status = "disconnected"
            print(f"Error initializing database: {str(e)}")
        return jsonify({
            "status": "healthy",
            "database": db_status
        })
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
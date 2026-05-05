from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager

# Extension instances are created once and initialized with the app.
db = SQLAlchemy()
jwt = JWTManager()

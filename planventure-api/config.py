from datetime import timedelta
from os import environ


class Config:
    """Basic Flask application configuration."""

    SECRET_KEY = environ.get("SECRET_KEY", "dev-secret-key")
    SQLALCHEMY_DATABASE_URI = environ.get("DATABASE_URL", "sqlite:///planventure.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # JWT configuration
    JWT_SECRET_KEY = environ.get("JWT_SECRET_KEY", SECRET_KEY)
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)

    # CORS configuration
    CORS_ORIGINS = environ.get("CORS_ORIGINS", "*")
    CORS_SUPPORTS_CREDENTIALS = False

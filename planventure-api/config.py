from datetime import timedelta
from os import environ


def parse_csv_env(name, default):
    raw_value = environ.get(name)
    if raw_value is None:
        return default

    return [item.strip() for item in raw_value.split(",") if item.strip()]


def parse_bool_env(name, default=False):
    raw_value = environ.get(name)
    if raw_value is None:
        return default

    return raw_value.strip().lower() in {"1", "true", "yes", "on"}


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
    CORS_ORIGINS = parse_csv_env(
        "CORS_ORIGINS",
        [
            "http://localhost:3000",
            "http://127.0.0.1:3000",
            "http://localhost:5173",
            "http://127.0.0.1:5173",
        ],
    )
    CORS_METHODS = parse_csv_env(
        "CORS_METHODS",
        ["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    )
    CORS_HEADERS = parse_csv_env(
        "CORS_HEADERS",
        ["Content-Type", "Authorization"],
    )
    CORS_SUPPORTS_CREDENTIALS = parse_bool_env("CORS_SUPPORTS_CREDENTIALS", False)

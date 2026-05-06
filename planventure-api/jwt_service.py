from flask import current_app, jsonify
from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    get_jwt,
    get_jwt_identity,
    verify_jwt_in_request,
)

from extensions import jwt

# In-memory token blocklist.
# Note: This resets when the app restarts.
jwt_blocklist = set()


def init_jwt(app):
    """Initialize JWT extension and register callbacks."""
    jwt.init_app(app)


@jwt.token_in_blocklist_loader
def check_if_token_in_blocklist(jwt_header, jwt_payload):
    """Check if a token has been blocklisted."""
    jti = jwt_payload["jti"]
    return jti in jwt_blocklist


@jwt.expired_token_loader
def expired_token_callback(jwt_header, jwt_payload):
    """Handle expired tokens."""
    return jsonify(
        {
            "status": "error",
            "message": "The token has expired",
            "code": "token_expired",
        }
    ), 401


@jwt.invalid_token_loader
def invalid_token_callback(error):
    """Handle invalid tokens."""
    if current_app.debug:
        current_app.logger.warning("Invalid JWT token: %s", error)

    return jsonify(
        {
            "status": "error",
            "message": "Invalid token",
            "code": "invalid_token",
        }
    ), 401


@jwt.unauthorized_loader
def missing_token_callback(error):
    """Handle missing tokens."""
    return jsonify(
        {
            "status": "error",
            "message": "Authorization token is missing",
            "code": "authorization_required",
        }
    ), 401


def generate_tokens(user_id):
    """Generate access and refresh tokens for a user."""
    access_token = create_access_token(
        identity=str(user_id),
        additional_claims={"type": "access"},
    )
    refresh_token = create_refresh_token(
        identity=str(user_id),
        additional_claims={"type": "refresh"},
    )
    return access_token, refresh_token


def generate_access_token(user_id):
    """Generate a new access token for a user."""
    return create_access_token(identity=str(user_id))


def revoke_token():
    """Revoke the current user's token by adding it to the blocklist."""
    try:
        verify_jwt_in_request()
        jti = get_jwt()["jti"]
        jwt_blocklist.add(jti)
        return True
    except Exception:
        return False


def get_current_user_id():
    """Get the current user's ID from the JWT token."""
    try:
        verify_jwt_in_request()
        identity = get_jwt_identity()
        return identity
    except Exception:
        return None

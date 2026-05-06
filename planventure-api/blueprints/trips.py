from datetime import date

from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from extensions import db
from models.trip import Trip

trips_bp = Blueprint("trips", __name__, url_prefix="/trips")


def parse_iso_date(value, field_name):
    """Parse a date value in YYYY-MM-DD format."""
    if value is None:
        raise ValueError(f"{field_name} is required")

    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be a string in YYYY-MM-DD format")

    try:
        return date.fromisoformat(value)
    except ValueError as error:
        raise ValueError(f"{field_name} must be a valid date in YYYY-MM-DD format") from error


def validate_date_range(start_date, end_date):
    if end_date < start_date:
        raise ValueError("end_date must be on or after start_date")


@trips_bp.route("", methods=["GET"])
@jwt_required()
def list_trips():
    current_user_id = int(get_jwt_identity())
    trips = Trip.query.filter_by(user_id=current_user_id).order_by(Trip.created_at.desc()).all()
    return jsonify([trip.to_dict() for trip in trips]), 200


@trips_bp.route("/<int:trip_id>", methods=["GET"])
@jwt_required()
def get_trip(trip_id):
    current_user_id = int(get_jwt_identity())
    trip = Trip.query.filter_by(id=trip_id, user_id=current_user_id).first()

    if not trip:
        return jsonify({"error": "Trip not found"}), 404

    return jsonify(trip.to_dict()), 200


@trips_bp.route("", methods=["POST"])
@jwt_required()
def create_trip():
    current_user_id = int(get_jwt_identity())
    payload = request.get_json(silent=True) or {}

    try:
        destination = payload.get("destination")
        if not isinstance(destination, str) or not destination.strip():
            return jsonify({"error": "destination is required"}), 400

        start_date = parse_iso_date(payload.get("start_date"), "start_date")
        end_date = parse_iso_date(payload.get("end_date"), "end_date")
        validate_date_range(start_date, end_date)

        trip = Trip(
            destination=destination.strip(),
            start_date=start_date,
            end_date=end_date,
            user_id=current_user_id,
            latitude=payload.get("latitude"),
            longitude=payload.get("longitude"),
            itinerary=payload.get("itinerary"),
        )

        db.session.add(trip)
        db.session.commit()
        return jsonify(trip.to_dict()), 201
    except ValueError as error:
        return jsonify({"error": str(error)}), 400
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Unable to create trip"}), 500


@trips_bp.route("/<int:trip_id>", methods=["PUT"])
@jwt_required()
def update_trip(trip_id):
    current_user_id = int(get_jwt_identity())
    payload = request.get_json(silent=True) or {}

    trip = Trip.query.filter_by(id=trip_id, user_id=current_user_id).first()
    if not trip:
        return jsonify({"error": "Trip not found"}), 404

    try:
        if "destination" in payload:
            destination = payload.get("destination")
            if not isinstance(destination, str) or not destination.strip():
                return jsonify({"error": "destination cannot be empty"}), 400
            trip.destination = destination.strip()

        if "start_date" in payload:
            trip.start_date = parse_iso_date(payload.get("start_date"), "start_date")

        if "end_date" in payload:
            trip.end_date = parse_iso_date(payload.get("end_date"), "end_date")

        validate_date_range(trip.start_date, trip.end_date)

        if "latitude" in payload:
            trip.latitude = payload.get("latitude")

        if "longitude" in payload:
            trip.longitude = payload.get("longitude")

        if "itinerary" in payload:
            trip.itinerary = payload.get("itinerary")

        db.session.commit()
        return jsonify(trip.to_dict()), 200
    except ValueError as error:
        db.session.rollback()
        return jsonify({"error": str(error)}), 400
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Unable to update trip"}), 500


@trips_bp.route("/<int:trip_id>", methods=["DELETE"])
@jwt_required()
def delete_trip(trip_id):
    current_user_id = int(get_jwt_identity())
    trip = Trip.query.filter_by(id=trip_id, user_id=current_user_id).first()

    if not trip:
        return jsonify({"error": "Trip not found"}), 404

    try:
        db.session.delete(trip)
        db.session.commit()
        return jsonify({"message": "Trip deleted successfully"}), 200
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Unable to delete trip"}), 500

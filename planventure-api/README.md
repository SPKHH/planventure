# Planventure API

Planventure API is a Flask-based backend for user authentication and trip management. It provides JWT-protected endpoints for registering users, logging in, managing trips, checking API health, and refreshing authentication tokens.

## Overview

The API currently includes:

- User registration with email validation
- Password hashing with bcrypt
- JWT-based authentication with access and refresh tokens
- Protected trip CRUD endpoints per authenticated user
- SQLAlchemy models for users and trips
- CORS configuration for React frontends
- Database bootstrap script with sample data

## Tech Stack

- Python 3.8+
- Flask
- Flask-SQLAlchemy
- Flask-JWT-Extended
- Flask-CORS
- python-dotenv
- bcrypt
- SQLite by default, PostgreSQL-compatible via `DATABASE_URL`

## Project Structure

```text
planventure-api/
├── app.py
├── blueprints/
│   ├── __init__.py
│   └── trips.py
├── config.py
├── extensions.py
├── init_db.py
├── jwt_service.py
├── models/
│   ├── __init__.py
│   ├── trip.py
│   └── user.py
├── requirements.txt
├── .sample.env
└── instance/
```

## Core Components

### Application Entry

`app.py` creates the Flask app, loads configuration, initializes SQLAlchemy and JWT, applies CORS, registers the trip blueprint, and exposes auth and health routes.

### Configuration

`config.py` defines runtime settings from environment variables, including:

- `SECRET_KEY`
- `JWT_SECRET_KEY`
- `DATABASE_URL`
- `CORS_ORIGINS`
- `CORS_METHODS`
- `CORS_HEADERS`
- `CORS_SUPPORTS_CREDENTIALS`

### Extensions

`extensions.py` contains shared Flask extension instances:

- `db = SQLAlchemy()`
- `jwt = JWTManager()`

### JWT Service

`jwt_service.py` centralizes:

- JWT initialization
- token generation
- token revocation using an in-memory blocklist
- invalid, missing, and expired token handlers
- optional debug logging for invalid tokens in development mode

### Models

#### User

`models/user.py` defines a user with:

- `id`
- `email`
- `password_hash`
- `created_at`
- `updated_at`

Behavior includes:

- email normalization and validation
- bcrypt password hashing
- password verification
- relationship to trips

#### Trip

`models/trip.py` defines a trip with:

- `id`
- `destination`
- `start_date`
- `end_date`
- `latitude`
- `longitude`
- `itinerary`
- `user_id`
- `created_at`
- `updated_at`

Each trip belongs to one user.

## Setup

### 1. Create a virtual environment

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```powershell
pip install -r requirements.txt
```

### 3. Create environment file

Copy `.sample.env` to `.env` and update the values.

Example `.env`:

```env
SECRET_KEY=change-this-secret
JWT_SECRET_KEY=change-this-jwt-secret
DATABASE_URL=sqlite:///planventure.db
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000,http://localhost:5173,http://127.0.0.1:5173
CORS_METHODS=GET,POST,PUT,PATCH,DELETE,OPTIONS
CORS_HEADERS=Content-Type,Authorization
CORS_SUPPORTS_CREDENTIALS=false
```

### 4. Initialize the database

```powershell
python init_db.py
```

This creates the tables and inserts:

- one admin user: `admin_4@planventure.com`
- three example trips for that user

### 5. Run the API

```powershell
flask --app app run --debug
```

By default, Flask runs on:

- `http://127.0.0.1:5000`

## Authentication Flow

The API uses two JWTs:

- access token: used for protected API calls
- refresh token: used to request a new access token

Typical flow:

1. Register or log in
2. Store the returned `access_token` and `refresh_token`
3. Send the access token in the `Authorization` header
4. Use the refresh token only with the refresh endpoint

Required header format:

```http
Authorization: Bearer <token>
```

## API Endpoints

### Base Routes

#### `GET /`

Returns a welcome message.

Response:

```json
{
  "message": "Welcome to PlanVenture API"
}
```

#### `GET /health`

Checks whether the API can talk to the database.

Response:

```json
{
  "status": "healthy",
  "database": "connected"
}
```

## Auth Endpoints

### `POST /register`

Creates a new user account and returns tokens.

Request body:

```json
{
  "email": "user@example.com",
  "password": "test1234"
}
```

Success response:

```json
{
  "id": 2,
  "email": "user@example.com",
  "access_token": "...",
  "refresh_token": "..."
}
```

Possible responses:

- `201 Created`
- `400 Bad Request` for invalid input
- `409 Conflict` if the email already exists
- `500 Internal Server Error` on unexpected failure

### `POST /login`

Authenticates an existing user and returns JWT tokens.

Request body:

```json
{
  "email": "user@example.com",
  "password": "test1234"
}
```

Success response:

```json
{
  "message": "Login successful",
  "access_token": "...",
  "refresh_token": "..."
}
```

Possible responses:

- `200 OK`
- `401 Unauthorized`

### `GET /protected`

Verifies the current access token and returns the authenticated user id.

Headers:

```http
Authorization: Bearer <access_token>
```

Success response:

```json
{
  "user_id": "1"
}
```

### `POST /logout`

Revokes the current token by adding its JTI to the in-memory blocklist.

Important:

- revocation only lasts while the process stays running
- restarting the Flask server clears the blocklist

### `POST /refresh`

Generates a new access token from a valid refresh token.

Headers:

```http
Authorization: Bearer <refresh_token>
```

Success response:

```json
{
  "access_token": "..."
}
```

## Trip Endpoints

All trip routes require a valid access token.

Base path:

- `/trips`

### `GET /trips`

Returns all trips owned by the authenticated user.

Success response:

```json
[
  {
    "id": 1,
    "destination": "Paris, France",
    "start_date": "2026-06-15",
    "end_date": "2026-06-25",
    "latitude": 48.8566,
    "longitude": 2.3522,
    "itinerary": "Day 1: Eiffel Tower\nDay 2: Louvre Museum\nDay 3: Palace of Versailles",
    "user_id": 1,
    "created_at": "2026-05-05T10:00:00+00:00",
    "updated_at": "2026-05-05T10:00:00+00:00"
  }
]
```

### `GET /trips/<trip_id>`

Returns a single trip owned by the authenticated user.

Possible responses:

- `200 OK`
- `404 Not Found`

### `POST /trips`

Creates a new trip for the authenticated user.

Request body:

```json
{
  "destination": "Lisbon, Portugal",
  "start_date": "2026-07-10",
  "end_date": "2026-07-18",
  "latitude": 38.7223,
  "longitude": -9.1393,
  "itinerary": "Day 1: Alfama\nDay 2: Belem"
}
```

Validation rules:

- `destination` is required and must be non-empty
- `start_date` must be a valid ISO date
- `end_date` must be a valid ISO date
- `end_date` cannot be before `start_date`

Possible responses:

- `201 Created`
- `400 Bad Request`
- `500 Internal Server Error`

### `PUT /trips/<trip_id>`

Updates one or more trip fields.

Request body can include any of:

- `destination`
- `start_date`
- `end_date`
- `latitude`
- `longitude`
- `itinerary`

Possible responses:

- `200 OK`
- `400 Bad Request`
- `404 Not Found`
- `500 Internal Server Error`

### `DELETE /trips/<trip_id>`

Deletes a trip owned by the authenticated user.

Success response:

```json
{
  "message": "Trip deleted successfully"
}
```

## Example Requests

### Register

```bash
curl -X POST http://127.0.0.1:5000/register \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","password":"test1234"}'
```

### Login

```bash
curl -X POST http://127.0.0.1:5000/login \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","password":"test1234"}'
```

### Create a trip

```bash
curl -X POST http://127.0.0.1:5000/trips \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <access_token>" \
  -d '{"destination":"Lisbon, Portugal","start_date":"2026-07-10","end_date":"2026-07-18","latitude":38.7223,"longitude":-9.1393,"itinerary":"Day 1: Alfama"}'
```

### Refresh an access token

```bash
curl -X POST http://127.0.0.1:5000/refresh \
  -H "Authorization: Bearer <refresh_token>"
```

## Validation and Error Behavior

### User validation

User creation validates:

- email type and format
- empty email values
- password presence
- minimum password length of 8 characters

### Trip validation

Trip creation and update validate:

- required destination
- valid ISO dates
- valid trip date range
- ownership by authenticated user

### JWT error responses

The JWT layer returns structured `401` responses for:

- missing token
- invalid token
- expired token

In debug mode, invalid token reasons are logged to the Flask logger.

## Database Notes

- The default database is SQLite through `sqlite:///planventure.db`
- PostgreSQL can be used by setting `DATABASE_URL`
- There is currently no migration tool configured
- Schema creation is handled directly by `db.create_all()` inside `init_db.py`

## CORS Notes

The API is configured for common React development origins by default:

- `http://localhost:3000`
- `http://127.0.0.1:3000`
- `http://localhost:5173`
- `http://127.0.0.1:5173`

These can be overridden through `.env`.

## Known Limitations

- token revocation is in-memory only and does not survive restarts
- no migration workflow is configured yet
- no automated test suite is included yet
- `itinerary` is currently a text field, not a structured JSON schema
- auth routes live in `app.py` rather than a dedicated auth blueprint

## Suggested Next Improvements

- add Flask-Migrate and Alembic for schema migrations
- persist revoked tokens in the database or Redis
- move auth routes into a dedicated blueprint
- add request schema validation with Marshmallow or Pydantic
- add automated API tests
- add pagination and filtering for trip queries

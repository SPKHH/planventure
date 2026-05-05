from app import app, db
from models.user import User
from models.trip import Trip

from datetime import date

def init_db():
    """Initialize the database and create all tables with sample data."""
    with app.app_context():
        # Create all tables
        db.create_all()
        print("Database tables created successfully!")

        # Check if admin user exists
        admin_email = "admin_4@planventure.com"
        if not User.query.filter_by(email=admin_email).first():
            # Create admin user
            admin = User(
                email=admin_email,
                password="change_me_immediately"  # Should be changed after first login
            )
            db.session.add(admin)
            db.session.commit()
            print(f"Created admin user: {admin_email}")

            # Add sample trips for admin user
            sample_trips = [
                {
                    "destination": "Paris, France",
                    "start_date": date(2026, 6, 15),
                    "end_date": date(2026, 6, 25),
                    "latitude": 48.8566,
                    "longitude": 2.3522,
                    "itinerary": "Day 1: Eiffel Tower\nDay 2: Louvre Museum\nDay 3: Palace of Versailles"
                },
                {
                    "destination": "Tokyo, Japan",
                    "start_date": date(2026, 9, 1),
                    "end_date": date(2026, 9, 12),
                    "latitude": 35.6762,
                    "longitude": 139.6503,
                    "itinerary": "Day 1: Shibuya Crossing\nDay 2: Senso-ji Temple\nDay 3: Mount Fuji Tour"
                },
                {
                    "destination": "New York City, USA",
                    "start_date": date(2026, 12, 20),
                    "end_date": date(2026, 12, 27),
                    "latitude": 40.7128,
                    "longitude": -74.0060,
                    "itinerary": "Day 1: Times Square\nDay 2: Central Park\nDay 3: Statue of Liberty"
                }
            ]

            # Add sample trips to database
            for trip_data in sample_trips:
                trip = Trip(
                    destination=trip_data["destination"],
                    start_date=trip_data["start_date"],
                    end_date=trip_data["end_date"],
                    latitude=trip_data["latitude"],
                    longitude=trip_data["longitude"],
                    itinerary=trip_data["itinerary"],
                    user_id=admin.id
                )
                db.session.add(trip)
            
            db.session.commit()
            print(f"Added {len(sample_trips)} sample trips for admin user")
        
        # List all tables created
        table_names = db.inspect(db.engine).get_table_names()
        print("\nCreated tables:")
        for table in table_names:
            print(f"- {table}")

if __name__ == '__main__':
    try:
        init_db()
    except Exception as e:
        print(f"Error initializing database: {str(e)}")

from datetime import datetime, timezone
import re
import bcrypt
from extensions import db

class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    
    # Relationship with Trip model
    trips = db.relationship('Trip', back_populates='user', cascade='all, delete-orphan')
    
    @staticmethod
    def validate_email(email):
        """
        Validate and normalize an email address.

        Args:
            email (str): Email address to validate

        Returns:
            str: Normalized email address

        Raises:
            ValueError: If email is missing or invalid
        """
        if not isinstance(email, str):
            raise ValueError("Email must be a string")

        normalized_email = email.strip().lower()
        if not normalized_email:
            raise ValueError("Email cannot be empty")

        email_pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
        if not re.match(email_pattern, normalized_email):
            raise ValueError("Invalid email format")

        return normalized_email

    @staticmethod
    def generate_salt(rounds=12):
        """
        Generate a random salt for password hashing.
        
        Args:
            rounds (int): Number of rounds for bcrypt (default=12)
                         Higher values are more secure but slower
        
        Returns:
            bytes: A random salt suitable for password hashing
        """
        return bcrypt.gensalt(rounds=rounds)

    @staticmethod
    def hash_password(password, salt=None):
        """
        Hash a password with an optional salt.
        
        Args:
            password (str): The plain-text password to hash
            salt (bytes, optional): A salt to use for hashing
                                  If None, a new salt will be generated
        
        Returns:
            tuple: (hashed_password: str, salt: bytes)
        """
        if not isinstance(password, str):
            raise ValueError("Password must be a string")

        if not password:
            raise ValueError("Password cannot be empty")

        # Convert password to bytes if it's not already
        password_bytes = password.encode('utf-8')
        
        # Generate salt if not provided
        if salt is None:
            salt = User.generate_salt()
        
        # Hash the password with the salt
        hashed = bcrypt.hashpw(password_bytes, salt)
        
        return hashed.decode('utf-8'), salt

    def __init__(self, email, password):
        """
        Initialize a new user with email and password.
        
        Args:
            email (str): User's email address
            password (str): User's plain-text password (will be hashed)
        
        Raises:
            ValueError: If email or password is invalid
        """
        if not password:
            raise ValueError("Password cannot be empty")
        
        self.email = self.validate_email(email)
        self.set_password(password)

    def set_password(self, password):
        """
        Set a new password for the user.
        
        Args:
            password (str): The new plain-text password
        
        Raises:
            ValueError: If password is invalid
        """
        if len(password) < 8:
            raise ValueError("Password must be at least 8 characters long")
            
        self.password_hash, _ = self.hash_password(password)

    def check_password(self, password):
        """
        Verify a password against the stored hash.
        
        Args:
            password (str): The plain-text password to verify
        
        Returns:
            bool: True if password matches, False otherwise
        
        Raises:
            ValueError: If password is invalid
        """
        if not password:
            raise ValueError("Password cannot be empty")
            
        try:
            password_bytes = password.encode('utf-8')
            hash_bytes = self.password_hash.encode('utf-8')
            return bcrypt.checkpw(password_bytes, hash_bytes)
        except Exception as e:
            # Log the error here if you have logging configured
            return False

    def to_dict(self):
        """Convert user object to dictionary."""
        return {
            'id': self.id,
            'email': self.email,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

    def __repr__(self):
        return f'<User {self.email}>'
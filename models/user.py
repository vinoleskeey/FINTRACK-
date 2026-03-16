from extensions import db
from datetime import datetime

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), default="user")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Profile fields
    phone = db.Column(db.String(20), nullable=True)
    address = db.Column(db.Text, nullable=True)
    bio = db.Column(db.Text, nullable=True)
    profile_picture = db.Column(db.String(200), nullable=True)
    date_of_birth = db.Column(db.Date, nullable=True)
    occupation = db.Column(db.String(100), nullable=True)
    
    # Password reset fields
    reset_pin = db.Column(db.String(6), nullable=True)
    reset_pin_expires = db.Column(db.DateTime, nullable=True)

    def __repr__(self):
        return f"<User {self.email}>"
    
    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "role": self.role,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "phone": self.phone,
            "address": self.address,
            "bio": self.bio,
            "profile_picture": self.profile_picture,
            "date_of_birth": self.date_of_birth.isoformat() if self.date_of_birth else None,
            "occupation": self.occupation
        }
    
    @property
    def is_admin(self):
        return self.role == "admin"

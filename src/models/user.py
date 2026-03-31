# user model
from src.extensions import db
import bcrypt
from datetime import datetime

class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), nullable=False, unique=True)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum("admin","doctor","receptionist","user"), default="user")
    specialty = db.Column(db.String(100), default="")
    phone = db.Column(db.String(20), default="")
    experience = db.Column(db.String(50), default="")
    qualification = db.Column(db.String(200), default="")
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # setting password with bcrypt hashing
    def set_password(self, plain):
        salt = bcrypt.gensalt()
        self.password = bcrypt.hashpw(plain.encode("utf-8"), salt).decode("utf-8")

    # checking if password matches
    def check_password(self, plain):
        return bcrypt.checkpw(plain.encode("utf-8"), self.password.encode("utf-8"))

    # converting to dictionary for json response
    def to_dict(self):
        data = {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "role": self.role,
            "specialty": self.specialty,
            "phone": self.phone,
            "experience": self.experience,
            "qualification": self.qualification,
        }
        return data

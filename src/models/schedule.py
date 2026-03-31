# schedule model
from src.extensions import db
from datetime import datetime

class Schedule(db.Model):
    __tablename__ = "schedules"

    id = db.Column(db.Integer, primary_key=True)
    doctor_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    doctor_name = db.Column(db.String(100), nullable=False)
    day = db.Column(db.Enum("Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"), nullable=False)
    start_time = db.Column(db.String(10), nullable=False)
    end_time = db.Column(db.String(10), nullable=False)
    mode = db.Column(db.String(20), default="OPD")
    is_available = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        data = {
            "id": self.id,
            "doctor_id": self.doctor_id,
            "doctor_name": self.doctor_name,
            "day": self.day,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "mode": self.mode,
            "is_available": self.is_available
        }
        return data

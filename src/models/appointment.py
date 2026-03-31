# appointment model
from src.extensions import db
from datetime import datetime

class Appointment(db.Model):
    __tablename__ = "appointments"

    id = db.Column(db.Integer, primary_key=True)
    patient_name = db.Column(db.String(100), nullable=False)
    patient_email = db.Column(db.String(150), default="")
    patient_mobile = db.Column(db.String(20), default="")
    patient_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    doctor = db.Column(db.String(100), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    specialty = db.Column(db.String(100), default="")
    date = db.Column(db.String(20), nullable=False)
    time = db.Column(db.String(20), nullable=False)
    reason = db.Column(db.Text, default="")
    status = db.Column(db.Enum("Pending","Confirmed","Rejected","Completed"), default="Pending")
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        data = {}
        data["id"] = self.id
        data["patient_name"] = self.patient_name
        data["patient_email"] = self.patient_email
        data["patient_mobile"] = self.patient_mobile
        data["patient_id"] = self.patient_id
        data["doctor"] = self.doctor
        data["doctor_id"] = self.doctor_id
        data["specialty"] = self.specialty
        data["date"] = self.date
        data["time"] = self.time
        data["reason"] = self.reason
        data["status"] = self.status
        data["created_at"] = str(self.created_at)
        return data

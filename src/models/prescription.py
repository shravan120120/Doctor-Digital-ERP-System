# prescription model
from src.extensions import db
from datetime import datetime

class Prescription(db.Model):
    __tablename__ = "prescriptions"

    id = db.Column(db.Integer, primary_key=True)
    patient_name = db.Column(db.String(100), nullable=False)
    patient_age = db.Column(db.String(10), default="")
    patient_contact = db.Column(db.String(20), default="")
    patient_id = db.Column(db.Integer, db.ForeignKey("patients.id"), nullable=True)
    doctor_name = db.Column(db.String(100), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    diagnosis = db.Column(db.Text, default="")
    instructions = db.Column(db.Text, default="")
    appointment_id = db.Column(db.Integer, db.ForeignKey("appointments.id"), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    medicines = db.relationship("PrescriptionMedicine", backref="prescription", lazy=True, cascade="all, delete")

    def to_dict(self):
        # getting medicines list
        med_list = []
        for m in self.medicines:
            med_list.append(m.to_dict())
        
        data = {
            "id": self.id,
            "patient_name": self.patient_name,
            "patient_age": self.patient_age,
            "patient_contact": self.patient_contact,
            "doctor_name": self.doctor_name,
            "doctor_id": self.doctor_id,
            "diagnosis": self.diagnosis,
            "instructions": self.instructions,
            "medicines": med_list,
            "created_at": str(self.created_at)
        }
        return data

# medicine model for prescription
class PrescriptionMedicine(db.Model):
    __tablename__ = "prescription_medicines"

    id = db.Column(db.Integer, primary_key=True)
    prescription_id = db.Column(db.Integer, db.ForeignKey("prescriptions.id"), nullable=False)
    name = db.Column(db.String(100))
    dose = db.Column(db.String(100))
    morning = db.Column(db.Boolean, default=False)
    day = db.Column(db.Boolean, default=False)
    night = db.Column(db.Boolean, default=False)
    meal = db.Column(db.String(50), default="Before Meal")

    def to_dict(self):
        data = {
            "name": self.name,
            "dose": self.dose,
            "morning": self.morning,
            "day": self.day,
            "night": self.night,
            "meal": self.meal
        }
        return data

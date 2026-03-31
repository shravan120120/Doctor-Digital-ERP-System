# patient model
from src.extensions import db
from datetime import datetime

class Patient(db.Model):
    __tablename__ = "patients"

    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.String(20), unique=True)
    name = db.Column(db.String(100), nullable=False)
    contact = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(150), default="")
    age = db.Column(db.Integer)
    gender = db.Column(db.Enum("Male","Female","Other"))
    blood = db.Column(db.String(5), default="")
    weight = db.Column(db.String(20), default="")
    heart = db.Column(db.String(20), default="")
    address = db.Column(db.Text, default="")
    notes = db.Column(db.Text, default="")
    added_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    history = db.relationship("PatientHistory", backref="patient", lazy=True, cascade="all, delete")
    reports = db.relationship("PatientReport", backref="patient", lazy=True, cascade="all, delete")

    def to_dict(self):
        # getting history list
        hist_list = []
        for h in self.history:
            hist_list.append(h.to_dict())
        
        # getting reports list
        report_list = []
        for r in self.reports:
            report_list.append(r.to_dict())

        data = {
            "id": self.id,
            "patient_id": self.patient_id,
            "name": self.name,
            "contact": self.contact,
            "email": self.email,
            "age": self.age,
            "gender": self.gender,
            "blood": self.blood,
            "weight": self.weight,
            "heart": self.heart,
            "address": self.address,
            "notes": self.notes,
            "history": hist_list,
            "reports": report_list
        }
        return data

# patient history model
class PatientHistory(db.Model):
    __tablename__ = "patient_history"

    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("patients.id"), nullable=False)
    date = db.Column(db.String(20))
    issue = db.Column(db.String(200))
    prescription = db.Column(db.String(200))
    notes = db.Column(db.Text)
    doctor = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        data = {
            "date": self.date,
            "issue": self.issue,
            "prescription": self.prescription,
            "notes": self.notes,
            "doctor": self.doctor
        }
        return data

# patient report / scan model
class PatientReport(db.Model):
    __tablename__ = "patient_reports"

    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("patients.id"), nullable=False)
    report_type = db.Column(db.String(100))
    file_url = db.Column(db.String(255), nullable=False)
    notes = db.Column(db.Text)
    doctor = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "report_type": self.report_type,
            "file_url": self.file_url,
            "notes": self.notes,
            "doctor": self.doctor,
            "created_at": str(self.created_at)
        }

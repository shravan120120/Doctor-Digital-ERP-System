# dashboard routes
from flask import Blueprint, jsonify
from flask_jwt_extended import get_jwt_identity
from datetime import datetime, timedelta
from src.extensions import db
from src.models.user import User
from src.models.appointment import Appointment
from src.models.patient import Patient
from src.models.prescription import Prescription, PrescriptionMedicine
from src.models.message import Message
from src.middleware.auth import protect

dashboard_bp = Blueprint("dashboard", __name__)

# get dashboard stats
@dashboard_bp.route("/stats", methods=["GET"])
@protect
def get_stats():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)

    total_patients = Patient.query.count()
    total_appointments = Appointment.query.count()
    total_prescriptions = Prescription.query.count()
    total_messages = Message.query.count()

    pending = Appointment.query.filter_by(status="Pending").count()
    confirmed = Appointment.query.filter_by(status="Confirmed").count()
    rejected = Appointment.query.filter_by(status="Rejected").count()
    completed = Appointment.query.filter_by(status="Completed").count()

    # getting daily appointment data
    daily_appointments = []
    i = 6
    while i >= 0:
        day = datetime.utcnow().date() - timedelta(days=i)
        count = Appointment.query.filter(db.func.date(Appointment.created_at) == day).count()
        daily_appointments.append({"date": str(day), "count": count})
        i = i - 1

    # getting daily patient data
    daily_patients = []
    i = 6
    while i >= 0:
        day = datetime.utcnow().date() - timedelta(days=i)
        count = Patient.query.filter(db.func.date(Patient.created_at) == day).count()
        daily_patients.append({"date": str(day), "count": count})
        i = i - 1

    # --- medicine timing distribution ---
    morning_count = PrescriptionMedicine.query.filter_by(morning=True).count()
    day_count     = PrescriptionMedicine.query.filter_by(day=True).count()
    night_count   = PrescriptionMedicine.query.filter_by(night=True).count()
    before_meal   = PrescriptionMedicine.query.filter_by(meal="Before Meal").count()
    after_meal    = PrescriptionMedicine.query.filter_by(meal="After Meal").count()

    # --- doctor availability ---
    total_doctors   = User.query.filter_by(role="doctor").count()
    active_doctors  = User.query.filter_by(role="doctor", is_active=True).count()
    inactive_doctors = total_doctors - active_doctors

    result = {
        "patients": total_patients,
        "appointments": total_appointments,
        "prescriptions": total_prescriptions,
        "messages": total_messages,
        "appointment_status": {
            "pending": pending,
            "confirmed": confirmed,
            "rejected": rejected,
            "completed": completed,
        },
        "daily_appointments": daily_appointments,
        "daily_patients": daily_patients,
        "medicine_timing": {
            "morning": morning_count,
            "day": day_count,
            "night": night_count,
            "before_meal": before_meal,
            "after_meal": after_meal,
        },
        "doctor_availability": {
            "available": active_doctors,
            "unavailable": inactive_doctors,
        },
        "user": user.to_dict()
    }
    return jsonify(result), 200

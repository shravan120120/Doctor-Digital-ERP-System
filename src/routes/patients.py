# patients routes
from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity
from src.extensions import db
from src.models.patient import Patient, PatientHistory, PatientReport
from src.models.appointment import Appointment
from src.models.prescription import Prescription, PrescriptionMedicine
from src.models.user import User
from src.middleware.auth import protect
import os
from werkzeug.utils import secure_filename

patients_bp = Blueprint("patients", __name__)

# generating patient id
def next_patient_id():
    last = Patient.query.order_by(Patient.id.desc()).first()
    if last:
        num = last.id + 1
    else:
        num = 1
    return "PAT-" + str(10000 + num)

# get all patients with optional search
@patients_bp.route("/", methods=["GET"])
@protect
def get_patients():
    search = (request.args.get("search") or "").strip()
    q = Patient.query
    if search:
        q = q.filter(db.or_(
            Patient.name.ilike("%" + search + "%"),
            Patient.contact.ilike("%" + search + "%"),
            Patient.patient_id.ilike("%" + search + "%")
        ))
    patients = q.order_by(Patient.created_at.desc()).all()
    result = []
    for p in patients:
        result.append(p.to_dict())
    return jsonify(result), 200

# get logged in patient's own profile
@patients_bp.route("/me", methods=["GET"])
@protect
def get_my_patient_profile():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    
    # finding patient by email or phone
    patient = Patient.query.filter(db.or_(
        Patient.email == user.email,
        Patient.contact == user.phone if user.phone else False
    )).first()

    if not patient:
         return jsonify({"error": "No patient profile found. Book an appointment first to generate a profile."}), 404
         
    return jsonify(patient.to_dict()), 200

# get single patient by id
@patients_bp.route("/<int:id>", methods=["GET"])
@protect
def get_patient(id):
    return jsonify(Patient.query.get_or_404(id).to_dict()), 200

# add new patient
@patients_bp.route("/", methods=["POST"])
@protect
def add_patient():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    if user.role not in ("admin", "doctor", "receptionist"):
        return jsonify({"error": "Not authorized"}), 403

    data = request.get_json()
    if not data.get("name") or not data.get("contact"):
        return jsonify({"error": "Name and contact are required"}), 400

    patient = Patient(
        patient_id=next_patient_id(),
        name=data["name"],
        contact=data["contact"],
        email=data.get("email", ""),
        age=data.get("age"),
        gender=data.get("gender"),
        blood=data.get("blood", ""),
        weight=data.get("weight", ""),
        heart=data.get("heart", ""),
        address=data.get("address", ""),
        notes=data.get("notes", ""),
        added_by=user_id
    )
    db.session.add(patient)
    db.session.commit()
    return jsonify({"message": "Patient added", "patient": patient.to_dict()}), 201

# update patient details
@patients_bp.route("/<int:id>", methods=["PUT"])
@protect
def update_patient(id):
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    if user.role not in ("admin", "doctor", "receptionist"):
        return jsonify({"error": "Not authorized"}), 403

    patient = Patient.query.get_or_404(id)
    data = request.get_json()
    
    # updating each field if it exists in data
    if "name" in data:
        patient.name = data["name"]
    if "contact" in data:
        patient.contact = data["contact"]
    if "email" in data:
        patient.email = data["email"]
    if "age" in data:
        patient.age = data["age"]
    if "gender" in data:
        patient.gender = data["gender"]
    if "blood" in data:
        patient.blood = data["blood"]
    if "weight" in data:
        patient.weight = data["weight"]
    if "heart" in data:
        patient.heart = data["heart"]
    if "address" in data:
        patient.address = data["address"]
    if "notes" in data:
        patient.notes = data["notes"]

    db.session.commit()
    return jsonify({"message": "Patient updated", "patient": patient.to_dict()}), 200

# add history to patient
@patients_bp.route("/<int:id>/history", methods=["POST"])
@protect
def add_history(id):
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    if user.role not in ("admin", "doctor"):
        return jsonify({"error": "Only doctors can add history"}), 403

    patient = Patient.query.get_or_404(id)
    data = request.get_json()
    h = PatientHistory(
        patient_id=patient.id,
        date=data.get("date"),
        issue=data.get("issue"),
        prescription=data.get("prescription"),
        notes=data.get("notes"),
        doctor=user.name
    )
    db.session.add(h)
    db.session.commit()
    return jsonify({"message": "History added", "patient": patient.to_dict()}), 201

# delete patient
@patients_bp.route("/<int:id>", methods=["DELETE"])
@protect
def delete_patient(id):
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    if user.role != "admin":
        return jsonify({"error": "Only admin can delete patients"}), 403

    patient = Patient.query.get_or_404(id)
    db.session.delete(patient)
    db.session.commit()
    return jsonify({"message": "Patient deleted"}), 200

# add report/scan to patient
@patients_bp.route("/<int:id>/reports", methods=["POST"])
@protect
def add_report(id):
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    if user.role not in ("admin", "doctor"):
        return jsonify({"error": "Only doctors can upload reports"}), 403

    patient = Patient.query.get_or_404(id)
    
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
        
    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "No selected file"}), 400
        
    report_type = request.form.get("report_type") or "General Report"
    notes = request.form.get("notes") or ""
    
    # ensure upload folder exists
    upload_folder = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "public", "uploads")
    if not os.path.exists(upload_folder):
        os.makedirs(upload_folder)
        
    filename = secure_filename(str(patient.id) + "_" + file.filename)
    file_path = os.path.join(upload_folder, filename)
    file.save(file_path)
    
    r = PatientReport(
        patient_id=patient.id,
        report_type=report_type,
        file_url="/uploads/" + filename,
        notes=notes,
        doctor=user.name
    )
    db.session.add(r)
    db.session.commit()
    
    return jsonify({"message": "Report uploaded", "patient": patient.to_dict()}), 201

# get full patient info with appointments and prescriptions
@patients_bp.route("/<int:id>/full", methods=["GET"])
@protect
def get_patient_full(id):
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    
    # only admin, doctor and receptionist can access this
    if user.role not in ("admin", "doctor", "receptionist"):
        return jsonify({"error": "Not authorized"}), 403

    patient = Patient.query.get_or_404(id)
    
    # getting basic patient info
    info = patient.to_dict()
    
    # getting all appointments for this patient
    # matching by patient name and mobile number
    appt_list = []
    if patient.contact:
        appts = Appointment.query.filter(
            db.or_(
                Appointment.patient_mobile == patient.contact,
                Appointment.patient_name == patient.name
            )
        ).order_by(Appointment.created_at.desc()).all()
    else:
        appts = Appointment.query.filter_by(
            patient_name=patient.name
        ).order_by(Appointment.created_at.desc()).all()
    
    for a in appts:
        appt_data = {}
        appt_data["id"] = a.id
        appt_data["date"] = a.date
        appt_data["time"] = a.time
        appt_data["doctor"] = a.doctor
        appt_data["specialty"] = a.specialty
        appt_data["reason"] = a.reason
        appt_data["status"] = a.status
        appt_data["created_at"] = str(a.created_at)
        appt_list.append(appt_data)
    
    # getting all prescriptions for this patient
    presc_list = []
    prescs = Prescription.query.filter_by(patient_id=patient.id).order_by(Prescription.created_at.desc()).all()
    
    for p in prescs:
        # getting medicines for this prescription
        med_list = []
        for m in p.medicines:
            med_data = {}
            med_data["name"] = m.name
            med_data["dose"] = m.dose
            med_data["morning"] = m.morning
            med_data["day"] = m.day
            med_data["night"] = m.night
            med_data["meal"] = m.meal
            med_list.append(med_data)
        
        presc_data = {}
        presc_data["id"] = p.id
        presc_data["doctor_name"] = p.doctor_name
        presc_data["diagnosis"] = p.diagnosis
        presc_data["instructions"] = p.instructions
        presc_data["medicines"] = med_list
        presc_data["created_at"] = str(p.created_at)
        presc_list.append(presc_data)
        
    # getting all uploaded reports for this patient
    report_list = []
    reports = PatientReport.query.filter_by(patient_id=patient.id).order_by(PatientReport.created_at.desc()).all()
    for r in reports:
        report_list.append(r.to_dict())
    
    # putting everything together
    info["appointments"] = appt_list
    info["prescriptions"] = presc_list
    info["reports"] = report_list
    
    return jsonify(info), 200

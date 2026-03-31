# prescriptions routes
from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity
from src.extensions import db, socketio
from src.models.prescription import Prescription, PrescriptionMedicine
from src.models.patient import Patient, PatientHistory
from src.models.notification import Notification
from src.models.user import User
from src.middleware.auth import protect

presc_bp = Blueprint("prescriptions", __name__)

# get all prescriptions
@presc_bp.route("/", methods=["GET"])
@protect
def get_prescriptions():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)

    if user.role in ("admin", "receptionist"):
        prescs = Prescription.query.order_by(Prescription.created_at.desc()).all()
    elif user.role == "doctor":
        prescs = Prescription.query.filter_by(doctor_id=user_id).order_by(Prescription.created_at.desc()).all()
    else:
        # for patient - matching combinations of ids, names, and contact details
        patient_query = Patient.query.filter(db.or_(
            Patient.email == user.email,
            Patient.contact == user.phone if user.phone else False
        )).first()

        conditions = [
            Prescription.patient_name == user.name,
            Prescription.patient_contact == user.email
        ]
        if user.phone:
            conditions.append(Prescription.patient_contact == user.phone)
        if patient_query:
            conditions.append(Prescription.patient_id == patient_query.id)
            
        prescs = Prescription.query.filter(db.or_(*conditions)).order_by(Prescription.created_at.desc()).all()

    result = []
    for p in prescs:
        result.append(p.to_dict())
    return jsonify(result), 200

# create new prescription
@presc_bp.route("/", methods=["POST"])
@protect
def add_prescription():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)

    if user.role != "doctor":
        return jsonify({"error": "Only doctors can create prescriptions"}), 403

    data = request.get_json()
    if not data.get("patient_name"):
        return jsonify({"error": "Patient name is required"}), 400

    # trying to find existing patient
    patient = None
    if data.get("patient_id"):
        patient = Patient.query.get(data["patient_id"])
    
    if not patient:    
        patient = Patient.query.filter_by(name=data["patient_name"], contact=data.get("patient_contact", "")).first()
    
    if not patient:
        # creating new patient if not found
        last = Patient.query.order_by(Patient.id.desc()).first()
        if last:
            num = last.id + 1
        else:
            num = 1
        new_patient_id = "PAT-" + str(10000 + num)
        
        patient = Patient(
            patient_id=new_patient_id,
            name=data["patient_name"],
            contact=data.get("patient_contact", ""),
            age=data.get("patient_age"),
            added_by=user_id
        )
        db.session.add(patient)
        db.session.flush()

    presc = Prescription(
        patient_name=data["patient_name"],
        patient_age=data.get("patient_age", ""),
        patient_contact=data.get("patient_contact", ""),
        patient_id=patient.id if patient else None,
        doctor_name=user.name,
        doctor_id=user_id,
        diagnosis=data.get("diagnosis", ""),
        instructions=data.get("instructions", ""),
        appointment_id=data.get("appointment_id")
    )
    db.session.add(presc)
    db.session.flush()
    
    # adding medicines
    prescribed_meds = []
    medicines_data = data.get("medicines") or []
    
    for med in medicines_data:
        if not med.get("name"):
            continue
        m = PrescriptionMedicine(
            prescription_id=presc.id,
            name=med["name"],
            dose=med.get("dose", ""),
            morning=med.get("morning", False),
            day=med.get("day", False),
            night=med.get("night", False),
            meal=med.get("meal", "Before Meal")
        )
        db.session.add(m)
        med_str = med["name"] + " (" + med.get("dose", "") + ")"
        prescribed_meds.append(med_str.strip("() "))
        
    # saving to patient history too
    if patient:
        from datetime import datetime
        history = PatientHistory(
            patient_id=patient.id,
            date=datetime.utcnow().strftime("%Y-%m-%d"),
            issue=data.get("diagnosis", "Prescription Visit"),
            prescription=", ".join(prescribed_meds),
            notes=data.get("instructions", ""),
            doctor=user.name
        )
        db.session.add(history)

    # creating notification for admin and receptionist
    notif_admin = Notification(
        title="New Prescription",
        message="Dr. " + user.name + " created a prescription for " + data["patient_name"],
        icon="fa-prescription",
        to_user=None,
        to_role="admin"
    )
    db.session.add(notif_admin)
    
    notif_recep = Notification(
        title="New Prescription",
        message="Dr. " + user.name + " created a prescription for " + data["patient_name"],
        icon="fa-prescription",
        to_user=None,
        to_role="receptionist"
    )
    db.session.add(notif_recep)

    db.session.commit()

    # sending realtime update to admin and receptionist dashboards
    socketio.emit("prescriptionUpdate", presc.to_dict(), room="admin")
    socketio.emit("prescriptionUpdate", presc.to_dict(), room="receptionist")
    socketio.emit("dashboardRefresh", {}, room="admin")
    socketio.emit("dashboardRefresh", {}, room="receptionist")

    # sending email notification if patient's email exists
    if patient and patient.email:
        try:
            from src.extensions import mail
            from flask_mail import Message
            subject = "New Prescription - Vanshi Care"
            body = f"Hello {patient.name},\n\nDr. {user.name} has created a new prescription for your recent visit.\nDiagnosis: {data.get('diagnosis', 'N/A')}\n\nYou can log into your account to view and download it as a PDF.\n\nThank you,\nVanshi Care Team"
            email_msg = Message(subject, recipients=[patient.email], body=body)
            mail.send(email_msg)
        except Exception as e:
            print("Failed to send prescription email:", str(e))

    return jsonify({"message": "Prescription created", "prescription": presc.to_dict()}), 201

# delete prescription
@presc_bp.route("/<int:id>", methods=["DELETE"])
@protect
def delete_prescription(id):
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    presc = Prescription.query.get_or_404(id)

    if user.role not in ("admin", "doctor"):
        return jsonify({"error": "Not authorized"}), 403
    if user.role == "doctor" and presc.doctor_id != user_id:
        return jsonify({"error": "You can only delete your own prescriptions"}), 403

    db.session.delete(presc)
    db.session.commit()
    return jsonify({"message": "Prescription deleted"}), 200

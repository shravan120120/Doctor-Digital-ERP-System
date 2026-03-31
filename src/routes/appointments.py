# appointments routes
from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity
from src.extensions import db, socketio   
from src.models.appointment import Appointment
from src.models.notification import Notification
from src.models.user import User
from src.middleware.auth import protect
from src.utils.sms import send_sms

appt_bp = Blueprint("appointments", __name__)

# get all appointments
@appt_bp.route("/", methods=["GET"])
@protect
def get_appointments():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)

    if user.role in ("admin", "receptionist"):
        appts = Appointment.query.order_by(Appointment.created_at.desc()).all()
    elif user.role == "doctor":
        appts = Appointment.query.filter_by(doctor_id=user_id).order_by(Appointment.created_at.desc()).all()
    else:
        appts = Appointment.query.filter_by(patient_id=user_id).order_by(Appointment.created_at.desc()).all()

    result = []
    for a in appts:
        result.append(a.to_dict())
    return jsonify(result), 200

# book new appointment
@appt_bp.route("/", methods=["POST"])
@protect
def book_appointment():
    user_id = int(get_jwt_identity())
    data = request.get_json()

    appt = Appointment(
        patient_name=data.get("patient_name"),
        patient_email=data.get("patient_email", ""),
        patient_mobile=data.get("patient_mobile", ""),
        patient_id=user_id,
        doctor=data.get("doctor"),
        doctor_id=data.get("doctor_id"),
        specialty=data.get("specialty", ""),
        date=data.get("date"),
        time=data.get("time"),
        reason=data.get("reason", ""),
        created_by=user_id
    )
    db.session.add(appt)
    db.session.commit()

    # sending realtime update to receptionist and admin
    socketio.emit("appointmentUpdate", appt.to_dict(), room="receptionist")
    socketio.emit("appointmentUpdate", appt.to_dict(), room="admin")
    if appt.doctor_id:
        socketio.emit("appointmentUpdate", appt.to_dict(), room="doctor_" + str(appt.doctor_id))

    # send sms if mobile number is there
    if appt.patient_mobile:
        assigned_doctor = None
        if appt.doctor_id:
            assigned_doctor = User.query.get(appt.doctor_id)
        
        dr_specialty = ""
        if assigned_doctor and assigned_doctor.specialty:
            dr_specialty = assigned_doctor.specialty
        else:
            dr_specialty = appt.specialty

        msg = "Vanshi Care: Your appointment has been booked!\n"
        msg = msg + "Date: " + str(appt.date) + "\n"
        msg = msg + "Time: " + str(appt.time) + "\n"
        msg = msg + "Doctor: Dr. " + str(appt.doctor) + "\n"
        msg = msg + "Specialty: " + (dr_specialty or "General") + "\n"
        msg = msg + "Thank you!"
        send_sms(appt.patient_mobile, msg)

    # creating notification for doctor
    if appt.doctor_id:
        notif = Notification(
            title="New Appointment",
            message=appt.patient_name + " booked an appointment on " + str(appt.date) + " at " + str(appt.time),
            icon="fa-calendar-check",
            to_user=appt.doctor_id,
            to_role=None
        )
        db.session.add(notif)
    
    # creating notification for admin and receptionist
    notif_admin = Notification(
        title="New Appointment Booked",
        message=appt.patient_name + " booked appointment with Dr. " + str(appt.doctor) + " on " + str(appt.date),
        icon="fa-calendar-plus",
        to_user=None,
        to_role="admin"
    )
    db.session.add(notif_admin)
    
    notif_recep = Notification(
        title="New Appointment Booked",
        message=appt.patient_name + " booked appointment with Dr. " + str(appt.doctor) + " on " + str(appt.date),
        icon="fa-calendar-plus",
        to_user=None,
        to_role="receptionist"
    )
    db.session.add(notif_recep)
    db.session.commit()

    # sending email if patient_email is present
    if appt.patient_email:
        try:
            from src.extensions import mail
            from flask_mail import Message
            subject = "Appointment Confirmation - Vanshi Care"
            body = f"Hello {appt.patient_name},\n\nYour appointment with Dr. {appt.doctor} has been successfully booked.\nDate: {appt.date}\nTime: {appt.time}\n\nThank you for choosing Vanshi Care!"
            email_msg = Message(subject, recipients=[appt.patient_email], body=body)
            mail.send(email_msg)
        except Exception as e:
            print("Failed to send appointment email:", str(e))

    return jsonify({"message": "Appointment booked", "appointment": appt.to_dict()}), 201

# update appointment status
@appt_bp.route("/<int:id>/status", methods=["PUT"])
@protect
def update_status(id):
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)

    if user.role not in ("admin", "doctor", "receptionist"):
        return jsonify({"error": "Not authorized to update status"}), 403

    appt = Appointment.query.get_or_404(id)
    data = request.get_json()
    status = data.get("status")

    if status not in ("Pending", "Confirmed", "Rejected", "Completed"):
        return jsonify({"error": "Invalid status value"}), 400

    appt.status = status
    db.session.commit()

    socketio.emit("appointmentUpdate", appt.to_dict(), room="receptionist")
    socketio.emit("appointmentUpdate", appt.to_dict(), room="admin")
    if appt.patient_id:
        socketio.emit("appointmentUpdate", appt.to_dict(), room="user_" + str(appt.patient_id))
    if appt.doctor_id:
        socketio.emit("appointmentUpdate", appt.to_dict(), room="doctor_" + str(appt.doctor_id))

    # creating notification for patient about status change
    if appt.patient_id:
        notif = Notification(
            title="Appointment " + status,
            message="Your appointment with Dr. " + str(appt.doctor) + " on " + str(appt.date) + " has been " + status.lower(),
            icon="fa-calendar-check",
            to_user=appt.patient_id,
            to_role=None
        )
        db.session.add(notif)
        db.session.commit()

    return jsonify({"message": "Status updated", "appointment": appt.to_dict()}), 200

# delete appointment
@appt_bp.route("/<int:id>", methods=["DELETE"])
@protect
def delete_appointment(id):
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    appt = Appointment.query.get_or_404(id)

    if user.role not in ("admin", "receptionist") and appt.patient_id != user_id:
        return jsonify({"error": "Not authorized to delete this appointment"}), 403

    db.session.delete(appt)
    db.session.commit()
    return jsonify({"message": "Appointment deleted"}), 200

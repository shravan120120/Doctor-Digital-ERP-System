# main app file
from flask import Flask, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
import os
from dotenv import dotenv_values
import urllib.parse

# loading environment variables from .env file
env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
config = dotenv_values(env_path)

app = Flask(__name__, static_folder="../public", static_url_path="/")

# database connection settings
DB_USER = config.get("DB_USER", "root").strip() if isinstance(config.get("DB_USER", "root"), str) else "root"
DB_PASSWORD = config.get("DB_PASSWORD", "root").strip() if isinstance(config.get("DB_PASSWORD", "root"), str) else "root"
DB_HOST = "127.0.0.1"   # using localhost ip
DB_PORT = int(config.get("DB_PORT", 3306))
DB_NAME = config.get("DB_NAME", "vanshi care").strip() if isinstance(config.get("DB_NAME", "vanshi care"), str) else "vanshi care"

encoded_password = urllib.parse.quote_plus(DB_PASSWORD)
app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+pymysql://" + DB_USER + ":" + encoded_password + "@" + DB_HOST + ":" + str(DB_PORT) + "/" + DB_NAME
print("STARTING TEST: ", app.config["SQLALCHEMY_DATABASE_URI"])
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "Vanshi Care_secret_key_2026")
app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY", "Vanshi Care_jwt_key_2026")
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = int(os.getenv("JWT_ACCESS_TOKEN_EXPIRES", 604800))

# cors setup so frontend can talk to backend
CORS(app, resources={r"/api/*": {"origins": "*"}})

# setting up database, jwt and socketio
from src.extensions import db, jwt, socketio, mail, limiter

app.config["MAIL_SERVER"] = os.getenv("MAIL_SERVER", "smtp.gmail.com")
app.config["MAIL_PORT"] = int(os.getenv("MAIL_PORT", 587))
app.config["MAIL_USE_TLS"] = os.getenv("MAIL_USE_TLS", "True").lower() in ["true", "1", "yes"]
app.config["MAIL_USERNAME"] = os.getenv("MAIL_USERNAME", "your_email@gmail.com")
app.config["MAIL_PASSWORD"] = os.getenv("MAIL_PASSWORD", "your_password")
app.config["MAIL_DEFAULT_SENDER"] = os.getenv("MAIL_DEFAULT_SENDER", "your_email@gmail.com")

db.init_app(app)
jwt.init_app(app)
socketio.init_app(app, cors_allowed_origins="*")
mail.init_app(app)
limiter.init_app(app)

# importing all the models
from src.models.user import User
from src.models.appointment import Appointment
from src.models.patient import Patient, PatientHistory, PatientReport
from src.models.prescription import Prescription, PrescriptionMedicine
from src.models.message import Message
from src.models.schedule import Schedule
from src.models.notification import Notification
from src.models.review import Review
from src.models.registration_code import RegistrationCode

# importing all blueprints (routes)
from src.routes.auth import auth_bp
from src.routes.appointments import appt_bp
from src.routes.patients import patients_bp
from src.routes.prescriptions import presc_bp
from src.routes.messages import msg_bp
from src.routes.schedule import schedule_bp
from src.routes.notifications import notif_bp
from src.routes.dashboard import dashboard_bp
from src.routes.reviews import reviews_bp
from src.routes.codes import codes_bp
from src.routes.chatbot import chatbot_bp
# registering blueprints
app.register_blueprint(auth_bp, url_prefix="/api/auth")
app.register_blueprint(appt_bp, url_prefix="/api/appointments")
app.register_blueprint(patients_bp, url_prefix="/api/patients")
app.register_blueprint(presc_bp, url_prefix="/api/prescriptions")
app.register_blueprint(msg_bp, url_prefix="/api/messages")
app.register_blueprint(schedule_bp, url_prefix="/api/schedule")
app.register_blueprint(notif_bp, url_prefix="/api/notifications")
app.register_blueprint(dashboard_bp, url_prefix="/api/dashboard")
app.register_blueprint(reviews_bp, url_prefix="/api/reviews")
app.register_blueprint(codes_bp, url_prefix="/api/codes")
app.register_blueprint(chatbot_bp, url_prefix="/api/chatbot")

# socketio events for realtime
@socketio.on("connect")
def on_connect():
    print("Client connected")

@socketio.on("joinRoom")
def on_join_room(role):
    from flask_socketio import join_room
    join_room(role)

# new join event - takes data object with room key
@socketio.on("join")
def on_join(data):
    from flask_socketio import join_room
    room = data.get("room") if isinstance(data, dict) else data
    if room:
        join_room(room)
        print("Client joined room: " + str(room))

@socketio.on("sendMessage")
def on_message(data):
    socketio.emit("receiveMessage", data, room=data.get("toRoom"))

@socketio.on("disconnect")
def on_disconnect():
    print("Client disconnected")

# public doctors api - no login needed
@app.route("/api/doctors/public", methods=["GET"])
def get_public_doctors():
    from src.models.user import User
    doctors = User.query.filter_by(role="doctor", is_active=True).all()
    result = []
    for d in doctors:
        doc = {
            "id": d.id,
            "name": d.name,
            "specialty": d.specialty or "General",
            "experience": d.experience or "",
            "qualification": d.qualification or "",
            "phone": d.phone or "",
        }
        result.append(doc)
    return jsonify(result), 200

# serving the html pages
@app.route("/")
def serve_index():
    return app.send_static_file("index.html")

@app.route("/<path:filename>")
def serve_static(filename):
    return app.send_static_file(filename)

# creating all tables in database
with app.app_context():
    db.create_all()
    print("Database tables created")

    # seed or update default admin account
    admin_email = "admin@gmail.com"
    admin = User.query.filter_by(email=admin_email).first()
    if not admin:
        admin = User(
            name="Admin",
            email=admin_email,
            role="admin",
            specialty="",
            experience="",
            qualification=""
        )
        admin.set_password("admin@2005")
        db.session.add(admin)
        print("Default admin account created: admin@gmail.com")
    else:
        # User already exists, but we want to ensure the password is known for testing
        admin.set_password("admin@2005")
        print("Admin account password reset to default: admin@2005")
    
    db.session.commit()

if __name__ == "__main__":
    print("Starting Vanshi Care at http://localhost:5000")
    socketio.run(app, host="0.0.0.0", port=5000, debug=True)

# Vanshi Care - Intelligent Healthcare Management

Vanshi Care is a comprehensive, modern healthcare management system designed for hospitals and clinics. It provides dedicated interfaces and seamless workflows for Admins, Doctors, Receptionists, and Patients.

## Features

- **Multi-Role Authentication**: Secure login and role-based access for `admin`, `doctor`, `receptionist`, and `user` (patient).
- **Appointment Booking**: Patients can schedule, view, and manage their appointments.
- **Prescription Management**: Doctors can create digital prescriptions, which patients can download as PDFs or receive via SMS (Twilio).
- **Medical Profile & History**: Centralized tracking of patient medical history and past diagnoses.
- **Real-Time Capabilities**: 
  - Live Dashboard statistics and charts
  - Real-time chat/messaging
  - Real-time review updates and notifications
- **Public Directory**: Browse available doctors and real-time public reviews without needing to log in.

## Tech Stack

**Backend:**
- Python 3
- Flask (Web Framework)
- Flask-SQLAlchemy & PyMySQL (Database ORM & Driver)
- Flask-JWT-Extended (Authentication)
- Flask-SocketIO & Eventlet (Real-Time WebSockets)
- Twilio (SMS capabilities)

**Frontend:**
- HTML5, CSS3, JavaScript (Vanilla)
- Fully responsive modern UI with a polished Dark/Light mode theme.

**Database:**
- MySQL

## Prerequisites

- [Python 3.8+](https://www.python.org/)
- [MySQL Server](https://dev.mysql.com/downloads/mysql/) running and accessible.

## Setup Instructions

1. **Clone or Download the Repository**
   Ensure you are in the project root folder (`chanakya-final`).

2. **Create a Virtual Environment**
   ```bash
   python -m venv venv
   ```
   *Activate it:*
   - Windows: `.\venv\Scripts\activate`
   - Mac/Linux: `source venv/bin/activate`

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```
   *(Note: ensure `twilio` is installed if not present in the requirements list)*

4. **Environment Variables Config**
   Create a `.env` file in the root directory (alongside `run.py`) and configure your database and secret keys. Example:
   ```env
   DB_USER=root
   DB_PASSWORD=root
   DB_HOST=127.0.0.1
   DB_PORT=3306
   DB_NAME=vanshi_care
   SECRET_KEY=your_super_secret_key
   JWT_SECRET_KEY=your_jwt_secret_key
   JWT_ACCESS_TOKEN_EXPIRES=604800
   TWILIO_ACCOUNT_SID=your_twilio_sid
   TWILIO_AUTH_TOKEN=your_twilio_auth_token
   TWILIO_PHONE_NUMBER=your_twilio_phone
   ```

5. **Start the Application**
   ```bash
   python run.py
   ```
   The backend automatically initializes the database tables if they do not exist.

6. **Access the Application**
   Open your browser and navigate to: [http://localhost:5000](http://localhost:5000)

## Project Structure

- `src/` - Contains the Flask backend (Models, Routes/Blueprints, App configuration).
- `public/` - Contains all frontend static views, stylesheets, and scripts. The backend serves these at the root URL.
- `database/` - Stores raw SQL backups and structure files.
- `run.py` - Main entry point to launch the server.

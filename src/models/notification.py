# notification model
from src.extensions import db
from datetime import datetime

class Notification(db.Model):
    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    icon = db.Column(db.String(50), default="fa-bell")
    to_user = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    to_role = db.Column(db.String(50), nullable=True)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        data = {
            "id": self.id,
            "title": self.title,
            "message": self.message,
            "icon": self.icon,
            "to_user": self.to_user,
            "to_role": self.to_role,
            "is_read": self.is_read,
            "created_at": str(self.created_at)
        }
        return data

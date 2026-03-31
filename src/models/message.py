# message model
from src.extensions import db
from datetime import datetime

class Message(db.Model):
    __tablename__ = "messages"

    id = db.Column(db.Integer, primary_key=True)
    from_user = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    from_name = db.Column(db.String(100))
    from_role = db.Column(db.String(50))
    to_user = db.Column(db.Integer, nullable=True)
    to_room = db.Column(db.String(50), nullable=True)
    text = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        data = {
            "id": self.id,
            "from_user": self.from_user,
            "from_name": self.from_name,
            "from_role": self.from_role,
            "to_user": self.to_user,
            "to_room": self.to_room,
            "text": self.text,
            "is_read": self.is_read,
            "created_at": str(self.created_at)
        }
        return data

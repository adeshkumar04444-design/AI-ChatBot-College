
from app.extensions import db


class ChatHistory(db.Model):
    __tablename__ = "chat_history"

    is_deleted = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )

    id = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    user_message = db.Column(
        db.Text,
        nullable=False
    )

    bot_response = db.Column(
        db.Text,
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp()
    )

    def __repr__(self):
        return f"<ChatHistory {self.id}>"

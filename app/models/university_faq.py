
from app.extensions import db


class UniversityFAQ(db.Model):

    __tablename__ = "university_faq"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)

    category = db.Column(db.String(100), nullable=False)

    question = db.Column(db.Text, nullable=False)

    answer = db.Column(db.Text, nullable=False)

    keywords = db.Column(db.String(500))

    is_active = db.Column(db.Boolean, nullable=False, default=True)

    created_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp()
    )

    updated_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp(),
        onupdate=db.func.current_timestamp()
    )

    def __repr__(self):
        return f"<UniversityFAQ {self.id}>"

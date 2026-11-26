
from flask import Flask, render_template, redirect, session

from app.config import Config
from app.extensions import db

from app.routes.chat import chat_bp
from app.routes.university import university_bp
from app.routes.admin import admin_bp

from app.models.chat import ChatHistory
from app.models.university_faq import UniversityFAQ
from app.models.admin import Admin


def create_app():

    app = Flask(__name__)

    app.config.from_object(Config)

    db.init_app(app)

    # Register Blueprints
    app.register_blueprint(chat_bp)
    app.register_blueprint(university_bp)
    app.register_blueprint(admin_bp)

    # Student Chatbot Home Page
    @app.route("/")
    def home():
        return render_template("index.html")

    # Admin Login Page
    @app.route("/admin/login")
    def admin_login_page():
        return render_template("admin_login.html")

    # Protected Admin Dashboard
    @app.route("/admin")
    def admin_dashboard():

        admin_id = session.get("admin_id")

        if not admin_id:
            return redirect("/admin/login")

        admin = Admin.query.filter_by(
            id=admin_id,
            is_active=True
        ).first()

        if admin is None:
            session.clear()
            return redirect("/admin/login")

        return render_template("admin.html")

    return app

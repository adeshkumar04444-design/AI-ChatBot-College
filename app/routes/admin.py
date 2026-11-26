
from flask import Blueprint, request, jsonify, session

from werkzeug.security import check_password_hash

from app.models.admin import Admin


admin_bp = Blueprint("admin", __name__)


# ==================================
# 1. ADMIN LOGIN API
# ==================================

@admin_bp.route("/api/admin/login", methods=["POST"])
def admin_login():

    data = request.get_json(silent=True) or {}

    username = data.get("username", "")
    password = data.get("password", "")

    if not isinstance(username, str) or not isinstance(password, str):
        return jsonify({
            "status": "error",
            "message": "Invalid login details."
        }), 400

    username = username.strip()

    if not username or not password:

        return jsonify({
            "status": "error",
            "message": "Username and password are required."
        }), 400

    admin = Admin.query.filter_by(
        username=username,
        is_active=True
    ).first()

    if admin is None or not check_password_hash(
        admin.password_hash,
        password
    ):

        return jsonify({
            "status": "error",
            "message": "Invalid username or password."
        }), 401

    # Clear previous session
    session.clear()

    # Store authenticated admin information
    session["admin_id"] = admin.id
    session["admin_username"] = admin.username

    session.permanent = True

    return jsonify({
        "status": "success",
        "message": "Login successful.",
        "username": admin.username
    }), 200


# ==================================
# 2. ADMIN LOGOUT API
# ==================================

@admin_bp.route("/api/admin/logout", methods=["POST"])
def admin_logout():

    session.clear()

    return jsonify({
        "status": "success",
        "message": "Logout successful."
    }), 200


# ==================================
# 3. CHECK ADMIN SESSION
# ==================================

@admin_bp.route("/api/admin/session", methods=["GET"])
def check_admin_session():

    admin_id = session.get("admin_id")

    if not admin_id:

        return jsonify({
            "status": "error",
            "authenticated": False
        }), 401

    admin = Admin.query.filter_by(
        id=admin_id,
        is_active=True
    ).first()

    if admin is None:

        session.clear()

        return jsonify({
            "status": "error",
            "authenticated": False
        }), 401

    return jsonify({
        "status": "success",
        "authenticated": True,
        "username": admin.username
    }), 200

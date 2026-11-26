
from functools import wraps

from flask import session, jsonify

from app.models.admin import Admin


def admin_required(function):

    @wraps(function)
    def decorated_function(*args, **kwargs):

        admin_id = session.get("admin_id")

        if not admin_id:

            return jsonify({
                "status": "error",
                "message": "Admin login required."
            }), 401

        admin = Admin.query.filter_by(
            id=admin_id,
            is_active=True
        ).first()

        if admin is None:

            session.clear()

            return jsonify({
                "status": "error",
                "message": "Invalid admin session."
            }), 401

        return function(*args, **kwargs)

    return decorated_function

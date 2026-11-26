
from flask import Blueprint, jsonify, request

from app.extensions import db
from app.models.university_faq import UniversityFAQ
from app.decorators import admin_required


university_bp = Blueprint("university", __name__)


# ==================================
# 1. GET ACTIVE UNIVERSITY FAQs
# PUBLIC API - STUDENTS
# ==================================

@university_bp.route("/api/university/faqs", methods=["GET"])
def get_university_faqs():

    faqs = UniversityFAQ.query.filter_by(
        is_active=True
    ).order_by(UniversityFAQ.id.asc()).all()

    faq_list = []

    for faq in faqs:

        faq_list.append({
            "id": faq.id,
            "category": faq.category,
            "question": faq.question,
            "answer": faq.answer,
            "keywords": faq.keywords
        })

    return jsonify({
        "status": "success",
        "total": len(faq_list),
        "faqs": faq_list
    })


# ==================================
# 2. ADMIN API: GET ALL FAQs
# PROTECTED
# ==================================

@university_bp.route("/api/admin/faqs", methods=["GET"])
@admin_required
def get_all_admin_faqs():

    faqs = UniversityFAQ.query.order_by(
        UniversityFAQ.id.asc()
    ).all()

    faq_list = []

    for faq in faqs:

        faq_list.append({
            "id": faq.id,
            "category": faq.category,
            "question": faq.question,
            "answer": faq.answer,
            "keywords": faq.keywords,
            "is_active": faq.is_active
        })

    return jsonify({
        "status": "success",
        "total": len(faq_list),
        "faqs": faq_list
    })


# ==================================
# 3. ADMIN API: ADD NEW FAQ
# PROTECTED
# ==================================

@university_bp.route("/api/admin/faqs", methods=["POST"])
@admin_required
def add_admin_faq():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "status": "error",
            "message": "Invalid JSON data."
        }), 400

    category = data.get("category", "").strip()
    question = data.get("question", "").strip()
    answer = data.get("answer", "").strip()
    keywords = data.get("keywords", "").strip()

    allowed_categories = [
        "Admission",
        "Courses",
        "Examination",
        "Fees",
        "Results"
    ]

    if not category or not question or not answer:
        return jsonify({
            "status": "error",
            "message": "Category, question and answer are required."
        }), 400

    if category not in allowed_categories:
        return jsonify({
            "status": "error",
            "message": "Invalid FAQ category."
        }), 400

    new_faq = UniversityFAQ(
        category=category,
        question=question,
        answer=answer,
        keywords=keywords,
        is_active=True
    )

    try:

        db.session.add(new_faq)
        db.session.commit()

        return jsonify({
            "status": "success",
            "message": "FAQ added successfully.",
            "faq": {
                "id": new_faq.id,
                "category": new_faq.category,
                "question": new_faq.question,
                "answer": new_faq.answer,
                "keywords": new_faq.keywords,
                "is_active": new_faq.is_active
            }
        }), 201

    except Exception as error:

        db.session.rollback()

        print("FAQ Add Error:", error)

        return jsonify({
            "status": "error",
            "message": "Unable to save FAQ."
        }), 500


# ==================================
# 4. ADMIN API: UPDATE FAQ
# PROTECTED
# ==================================

@university_bp.route("/api/admin/faqs/<int:faq_id>", methods=["PUT"])
@admin_required
def update_admin_faq(faq_id):

    faq = db.session.get(UniversityFAQ, faq_id)

    if faq is None:
        return jsonify({
            "status": "error",
            "message": "FAQ not found."
        }), 404

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "status": "error",
            "message": "Invalid JSON data."
        }), 400

    category = data.get("category", "").strip()
    question = data.get("question", "").strip()
    answer = data.get("answer", "").strip()
    keywords = data.get("keywords", "").strip()

    allowed_categories = [
        "Admission",
        "Courses",
        "Examination",
        "Fees",
        "Results"
    ]

    if not category or not question or not answer:
        return jsonify({
            "status": "error",
            "message": "Category, question and answer are required."
        }), 400

    if category not in allowed_categories:
        return jsonify({
            "status": "error",
            "message": "Invalid FAQ category."
        }), 400

    faq.category = category
    faq.question = question
    faq.answer = answer
    faq.keywords = keywords

    try:

        db.session.commit()

        return jsonify({
            "status": "success",
            "message": "FAQ updated successfully.",
            "faq": {
                "id": faq.id,
                "category": faq.category,
                "question": faq.question,
                "answer": faq.answer,
                "keywords": faq.keywords,
                "is_active": faq.is_active
            }
        }), 200

    except Exception as error:

        db.session.rollback()

        print("FAQ Update Error:", error)

        return jsonify({
            "status": "error",
            "message": "Unable to update FAQ."
        }), 500


# ==================================
# 5. ADMIN API: DELETE FAQ
# PROTECTED
# ==================================

@university_bp.route("/api/admin/faqs/<int:faq_id>", methods=["DELETE"])
@admin_required
def delete_admin_faq(faq_id):

    faq = db.session.get(UniversityFAQ, faq_id)

    if faq is None:
        return jsonify({
            "status": "error",
            "message": "FAQ not found."
        }), 404

    try:

        db.session.delete(faq)
        db.session.commit()

        return jsonify({
            "status": "success",
            "message": "FAQ deleted successfully."
        }), 200

    except Exception as error:

        db.session.rollback()

        print("FAQ Delete Error:", error)

        return jsonify({
            "status": "error",
            "message": "Unable to delete FAQ."
        }), 500


# ==================================
# 6. ADMIN API: TOGGLE FAQ STATUS
# PROTECTED
# ==================================

@university_bp.route("/api/admin/faqs/<int:faq_id>/status", methods=["PATCH"])
@admin_required
def toggle_faq_status(faq_id):

    faq = db.session.get(UniversityFAQ, faq_id)

    if faq is None:
        return jsonify({
            "status": "error",
            "message": "FAQ not found."
        }), 404

    data = request.get_json(silent=True)

    if (
        not isinstance(data, dict)
        or not isinstance(data.get("is_active"), bool)
    ):
        return jsonify({
            "status": "error",
            "message": "Valid is_active value is required."
        }), 400

    try:

        faq.is_active = data["is_active"]

        db.session.commit()

        return jsonify({
            "status": "success",
            "message": "FAQ status updated successfully.",
            "faq": {
                "id": faq.id,
                "is_active": faq.is_active
            }
        }), 200

    except Exception as error:

        db.session.rollback()

        print("FAQ Status Error:", error)

        return jsonify({
            "status": "error",
            "message": "Unable to update FAQ status."
        }), 500

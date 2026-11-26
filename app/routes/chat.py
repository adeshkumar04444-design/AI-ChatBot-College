
from flask import Blueprint, request, jsonify
from app.services.ai_service import generate_reply
from app.extensions import db
from app.models.chat import ChatHistory
from app.decorators import admin_required
from sqlalchemy import desc
from sqlalchemy.exc import SQLAlchemyError

chat_bp = Blueprint("chat", __name__, url_prefix="/api")


# Student Chat API - Public
@chat_bp.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    message = str(data.get("message") or "").strip()

    if not message:
        return jsonify({"error": "Message cannot be empty"}), 400

    reply = generate_reply(message)

    try:
        chat_record = ChatHistory(
            user_message=message,
            bot_response=reply
        )

        db.session.add(chat_record)
        db.session.commit()

        return jsonify({
            "reply": reply,
            "status": "success"
        }), 200

    except SQLAlchemyError as error:
        db.session.rollback()
        print("Database Error:", error)

        return jsonify({
            "error": "Unable to save chat history"
        }), 500


# Get Chat History - Admin Only
@chat_bp.route("/history", methods=["GET"])
@admin_required
def get_chat_history():
    try:
        chats = ChatHistory.query.filter_by(
            is_deleted=False
        ).order_by(desc(ChatHistory.created_at)).all()

        history = []

        for chat in chats:
            history.append({
                "id": chat.id,
                "user_message": chat.user_message,
                "bot_response": chat.bot_response,
                "created_at": chat.created_at.isoformat()
            })

        return jsonify({
            "status": "success",
            "total": len(history),
            "history": history
        }), 200

    except SQLAlchemyError as error:
        print("History API Error:", error)

        return jsonify({
            "error": "Unable to fetch chat history"
        }), 500


# Delete Single Chat - Admin Only
@chat_bp.route("/history/<int:chat_id>", methods=["DELETE"])
@admin_required
def delete_chat_history(chat_id):
    try:
        chat = ChatHistory.query.get(chat_id)

        if not chat:
            return jsonify({
                "error": "Chat history not found"
            }), 404

        chat.is_deleted = True
        db.session.commit()

        return jsonify({
            "status": "success",
            "message": "Chat history hidden successfully"
        }), 200

    except SQLAlchemyError as error:
        db.session.rollback()
        print("Delete History Error:", error)

        return jsonify({
            "error": "Unable to delete chat history"
        }), 500


# Clear All Chat History - Admin Only
@chat_bp.route("/history/clear", methods=["DELETE"])
@admin_required
def clear_chat_history():
    try:
        ChatHistory.query.update({
            ChatHistory.is_deleted: True
        })

        db.session.commit()

        return jsonify({
            "status": "success",
            "message": "All chat history hidden successfully"
        }), 200

    except SQLAlchemyError as error:
        db.session.rollback()
        print("Clear History Error:", error)

        return jsonify({
            "error": "Unable to clear chat history"
        }), 500

from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from models import db

profile_bp = Blueprint("profile", __name__)


@profile_bp.route("/profile")
@login_required
def index():
    return render_template("profile.html")


@profile_bp.route("/api/profile", methods=["GET"])
@login_required
def get_profile():
    return jsonify({
        "username": current_user.username,
        "email": current_user.email,
        "income": current_user.income or 0,
        "member_since": current_user.created_at.strftime("%B %d, %Y") if current_user.created_at else "N/A",
    })


@profile_bp.route("/api/profile", methods=["PUT"])
@login_required
def update_profile():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400

    try:
        if data.get("email"):
            current_user.email = data["email"]
        if data.get("income") is not None:
            current_user.income = float(data["income"])
        db.session.commit()
        return jsonify({"message": "Profile updated"})
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@profile_bp.route("/api/profile/password", methods=["PUT"])
@login_required
def change_password():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400

    current_pass = data.get("current_password", "")
    new_pass = data.get("new_password", "")

    if not current_user.check_password(current_pass):
        return jsonify({"error": "Current password is incorrect"}), 400

    if len(new_pass) < 6:
        return jsonify({"error": "New password must be at least 6 characters"}), 400

    current_user.set_password(new_pass)
    db.session.commit()
    return jsonify({"message": "Password changed successfully"})

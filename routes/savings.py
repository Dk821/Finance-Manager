from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from models import db, Saving
from datetime import datetime

savings_bp = Blueprint("savings", __name__)


@savings_bp.route("/savings")
@login_required
def index():
    return render_template("savings.html")


@savings_bp.route("/api/savings", methods=["GET"])
@login_required
def get_savings():
    goals = Saving.query.filter_by(user_id=current_user.id).order_by(Saving.created_at.desc()).all()
    return jsonify([
        {
            "id": s.id,
            "goal_name": s.goal_name,
            "target_amount": s.target_amount,
            "current_amount": s.current_amount,
            "deadline": s.deadline.isoformat() if s.deadline else None,
            "progress": round((s.current_amount / s.target_amount) * 100, 1) if s.target_amount > 0 else 0,
        }
        for s in goals
    ])


@savings_bp.route("/api/savings", methods=["POST"])
@login_required
def create_saving():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400

    try:
        deadline = None
        if data.get("deadline"):
            deadline = datetime.strptime(data["deadline"], "%Y-%m-%d").date()

        saving = Saving(
            user_id=current_user.id,
            goal_name=data.get("goal_name", "My Goal"),
            target_amount=float(data.get("target_amount", 0)),
            current_amount=float(data.get("current_amount", 0)),
            deadline=deadline,
        )
        db.session.add(saving)
        db.session.commit()
        return jsonify({"message": "Savings goal created", "id": saving.id}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@savings_bp.route("/api/savings/<int:saving_id>", methods=["PUT"])
@login_required
def update_saving(saving_id):
    saving = Saving.query.filter_by(id=saving_id, user_id=current_user.id).first()
    if not saving:
        return jsonify({"error": "Goal not found"}), 404

    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400

    try:
        saving.goal_name = data.get("goal_name", saving.goal_name)
        saving.target_amount = float(data.get("target_amount", saving.target_amount))
        saving.current_amount = float(data.get("current_amount", saving.current_amount))
        if data.get("deadline"):
            saving.deadline = datetime.strptime(data["deadline"], "%Y-%m-%d").date()
        db.session.commit()
        return jsonify({"message": "Goal updated"})
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@savings_bp.route("/api/savings/<int:saving_id>", methods=["DELETE"])
@login_required
def delete_saving(saving_id):
    saving = Saving.query.filter_by(id=saving_id, user_id=current_user.id).first()
    if not saving:
        return jsonify({"error": "Goal not found"}), 404

    db.session.delete(saving)
    db.session.commit()
    return jsonify({"message": "Goal deleted"})

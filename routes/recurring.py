from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from models import db, RecurringExpense
from datetime import datetime

recurring_bp = Blueprint("recurring", __name__)


@recurring_bp.route("/recurring")
@login_required
def index():
    return render_template("recurring.html")


@recurring_bp.route("/api/recurring", methods=["GET"])
@login_required
def get_recurring():
    items = RecurringExpense.query.filter_by(user_id=current_user.id).order_by(RecurringExpense.next_due).all()
    return jsonify([
        {
            "id": r.id,
            "name": r.name,
            "amount": r.amount,
            "category": r.category,
            "frequency": r.frequency,
            "next_due": r.next_due.isoformat(),
            "is_active": r.is_active,
        }
        for r in items
    ])


@recurring_bp.route("/api/recurring", methods=["POST"])
@login_required
def create_recurring():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400
    try:
        item = RecurringExpense(
            user_id=current_user.id,
            name=data.get("name", ""),
            amount=float(data.get("amount", 0)),
            category=data.get("category", "Bills"),
            frequency=data.get("frequency", "monthly"),
            next_due=datetime.strptime(data.get("next_due", ""), "%Y-%m-%d").date(),
            is_active=data.get("is_active", True),
        )
        db.session.add(item)
        db.session.commit()
        return jsonify({"message": "Recurring expense created", "id": item.id}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@recurring_bp.route("/api/recurring/<int:item_id>", methods=["PUT"])
@login_required
def update_recurring(item_id):
    item = RecurringExpense.query.filter_by(id=item_id, user_id=current_user.id).first()
    if not item:
        return jsonify({"error": "Not found"}), 404
    data = request.get_json()
    try:
        item.name = data.get("name", item.name)
        item.amount = float(data.get("amount", item.amount))
        item.category = data.get("category", item.category)
        item.frequency = data.get("frequency", item.frequency)
        if data.get("next_due"):
            item.next_due = datetime.strptime(data["next_due"], "%Y-%m-%d").date()
        item.is_active = data.get("is_active", item.is_active)
        db.session.commit()
        return jsonify({"message": "Updated"})
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@recurring_bp.route("/api/recurring/<int:item_id>", methods=["DELETE"])
@login_required
def delete_recurring(item_id):
    item = RecurringExpense.query.filter_by(id=item_id, user_id=current_user.id).first()
    if not item:
        return jsonify({"error": "Not found"}), 404
    db.session.delete(item)
    db.session.commit()
    return jsonify({"message": "Deleted"})

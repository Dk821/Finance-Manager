from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from models import db, BillReminder
from datetime import datetime, date

reminders_bp = Blueprint("reminders", __name__)


@reminders_bp.route("/reminders")
@login_required
def index():
    return render_template("reminders.html")


@reminders_bp.route("/api/reminders", methods=["GET"])
@login_required
def get_reminders():
    show = request.args.get("show", "all")  # all, upcoming, paid
    query = BillReminder.query.filter_by(user_id=current_user.id)

    if show == "upcoming":
        query = query.filter_by(is_paid=False).filter(BillReminder.due_date >= date.today())
    elif show == "paid":
        query = query.filter_by(is_paid=True)
    elif show == "overdue":
        query = query.filter_by(is_paid=False).filter(BillReminder.due_date < date.today())

    items = query.order_by(BillReminder.due_date).all()
    return jsonify([
        {
            "id": b.id,
            "title": b.title,
            "amount": b.amount,
            "due_date": b.due_date.isoformat(),
            "is_paid": b.is_paid,
            "category": b.category,
            "notes": b.notes or "",
            "is_overdue": not b.is_paid and b.due_date < date.today(),
        }
        for b in items
    ])


@reminders_bp.route("/api/reminders", methods=["POST"])
@login_required
def create_reminder():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400
    try:
        item = BillReminder(
            user_id=current_user.id,
            title=data.get("title", ""),
            amount=float(data.get("amount", 0)),
            due_date=datetime.strptime(data.get("due_date", ""), "%Y-%m-%d").date(),
            category=data.get("category", "Bills"),
            notes=data.get("notes", ""),
        )
        db.session.add(item)
        db.session.commit()
        return jsonify({"message": "Reminder created", "id": item.id}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@reminders_bp.route("/api/reminders/<int:item_id>/pay", methods=["PUT"])
@login_required
def mark_paid(item_id):
    item = BillReminder.query.filter_by(id=item_id, user_id=current_user.id).first()
    if not item:
        return jsonify({"error": "Not found"}), 404
    item.is_paid = True
    db.session.commit()
    return jsonify({"message": "Marked as paid"})


@reminders_bp.route("/api/reminders/<int:item_id>", methods=["DELETE"])
@login_required
def delete_reminder(item_id):
    item = BillReminder.query.filter_by(id=item_id, user_id=current_user.id).first()
    if not item:
        return jsonify({"error": "Not found"}), 404
    db.session.delete(item)
    db.session.commit()
    return jsonify({"message": "Deleted"})

from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from models import db, IncomeSource
from datetime import datetime

income_bp = Blueprint("income", __name__)


@income_bp.route("/income")
@login_required
def index():
    return render_template("income.html")


@income_bp.route("/api/income-sources", methods=["GET"])
@login_required
def get_sources():
    items = IncomeSource.query.filter_by(user_id=current_user.id).order_by(IncomeSource.created_at.desc()).all()
    total = sum(i.amount for i in items if i.is_active)
    return jsonify({
        "sources": [
            {
                "id": i.id,
                "source_name": i.source_name,
                "amount": i.amount,
                "frequency": i.frequency,
                "date_received": i.date_received.isoformat() if i.date_received else None,
                "is_active": i.is_active,
            }
            for i in items
        ],
        "total_monthly": total,
    })


@income_bp.route("/api/income-sources", methods=["POST"])
@login_required
def create_source():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400
    try:
        date_received = None
        if data.get("date_received"):
            date_received = datetime.strptime(data["date_received"], "%Y-%m-%d").date()

        item = IncomeSource(
            user_id=current_user.id,
            source_name=data.get("source_name", ""),
            amount=float(data.get("amount", 0)),
            frequency=data.get("frequency", "monthly"),
            date_received=date_received,
            is_active=data.get("is_active", True),
        )
        db.session.add(item)
        db.session.commit()

        # Update user total income
        _update_total_income()

        return jsonify({"message": "Income source added", "id": item.id}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@income_bp.route("/api/income-sources/<int:item_id>", methods=["PUT"])
@login_required
def update_source(item_id):
    item = IncomeSource.query.filter_by(id=item_id, user_id=current_user.id).first()
    if not item:
        return jsonify({"error": "Not found"}), 404
    data = request.get_json()
    try:
        item.source_name = data.get("source_name", item.source_name)
        item.amount = float(data.get("amount", item.amount))
        item.frequency = data.get("frequency", item.frequency)
        if data.get("date_received"):
            item.date_received = datetime.strptime(data["date_received"], "%Y-%m-%d").date()
        item.is_active = data.get("is_active", item.is_active)
        db.session.commit()
        _update_total_income()
        return jsonify({"message": "Updated"})
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@income_bp.route("/api/income-sources/<int:item_id>", methods=["DELETE"])
@login_required
def delete_source(item_id):
    item = IncomeSource.query.filter_by(id=item_id, user_id=current_user.id).first()
    if not item:
        return jsonify({"error": "Not found"}), 404
    db.session.delete(item)
    db.session.commit()
    _update_total_income()
    return jsonify({"message": "Deleted"})


def _update_total_income():
    """Sync user.income with sum of active income sources."""
    total = sum(
        i.amount for i in IncomeSource.query.filter_by(
            user_id=current_user.id, is_active=True
        ).all()
    )
    current_user.income = total
    db.session.commit()

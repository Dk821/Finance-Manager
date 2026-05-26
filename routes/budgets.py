from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from models import db, Budget
from datetime import date

budgets_bp = Blueprint("budgets", __name__)


@budgets_bp.route("/budgets")
@login_required
def index():
    return render_template("budgets.html")


@budgets_bp.route("/api/budgets", methods=["GET"])
@login_required
def get_budgets():
    month = request.args.get("month", date.today().month, type=int)
    year = request.args.get("year", date.today().year, type=int)

    budgets = Budget.query.filter_by(
        user_id=current_user.id, month=month, year=year
    ).all()

    return jsonify([
        {
            "id": b.id,
            "category": b.category,
            "limit_amount": b.limit_amount,
            "month": b.month,
            "year": b.year,
        }
        for b in budgets
    ])


@budgets_bp.route("/api/budgets", methods=["POST"])
@login_required
def create_budget():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400

    try:
        # Upsert: update if category+month+year exists
        existing = Budget.query.filter_by(
            user_id=current_user.id,
            category=data.get("category"),
            month=int(data.get("month", date.today().month)),
            year=int(data.get("year", date.today().year)),
        ).first()

        if existing:
            existing.limit_amount = float(data.get("limit_amount", 0))
            db.session.commit()
            return jsonify({"message": "Budget updated", "id": existing.id})

        budget = Budget(
            user_id=current_user.id,
            category=data.get("category", "Others"),
            limit_amount=float(data.get("limit_amount", 0)),
            month=int(data.get("month", date.today().month)),
            year=int(data.get("year", date.today().year)),
        )
        db.session.add(budget)
        db.session.commit()
        return jsonify({"message": "Budget created", "id": budget.id}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@budgets_bp.route("/api/budgets/<int:budget_id>", methods=["DELETE"])
@login_required
def delete_budget(budget_id):
    budget = Budget.query.filter_by(id=budget_id, user_id=current_user.id).first()
    if not budget:
        return jsonify({"error": "Budget not found"}), 404

    db.session.delete(budget)
    db.session.commit()
    return jsonify({"message": "Budget deleted"})

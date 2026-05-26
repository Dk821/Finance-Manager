from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from models import db, Expense
from datetime import datetime, date

expenses_bp = Blueprint("expenses", __name__)


@expenses_bp.route("/expenses")
@login_required
def index():
    return render_template("expenses.html")


@expenses_bp.route("/api/expenses", methods=["GET"])
@login_required
def get_expenses():
    """Return user expenses with optional filters."""
    category = request.args.get("category")
    start_date = request.args.get("start_date")
    end_date = request.args.get("end_date")

    query = Expense.query.filter_by(user_id=current_user.id)

    if category and category != "All":
        query = query.filter_by(category=category)
    if start_date:
        query = query.filter(Expense.date >= datetime.strptime(start_date, "%Y-%m-%d").date())
    if end_date:
        query = query.filter(Expense.date <= datetime.strptime(end_date, "%Y-%m-%d").date())

    expenses = query.order_by(Expense.date.desc()).all()

    return jsonify([
        {
            "id": e.id,
            "merchant": e.merchant,
            "amount": e.amount,
            "category": e.category,
            "date": e.date.isoformat(),
            "notes": e.notes or "",
        }
        for e in expenses
    ])


@expenses_bp.route("/api/expenses", methods=["POST"])
@login_required
def add_expense():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400

    try:
        expense = Expense(
            user_id=current_user.id,
            merchant=data.get("merchant", "Unknown"),
            amount=float(data.get("amount", 0)),
            category=data.get("category", "Others"),
            date=datetime.strptime(data.get("date", date.today().isoformat()), "%Y-%m-%d").date(),
            notes=data.get("notes", ""),
        )
        db.session.add(expense)
        db.session.commit()
        return jsonify({"message": "Expense added", "id": expense.id}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@expenses_bp.route("/api/expenses/<int:expense_id>", methods=["PUT"])
@login_required
def update_expense(expense_id):
    expense = Expense.query.filter_by(id=expense_id, user_id=current_user.id).first()
    if not expense:
        return jsonify({"error": "Expense not found"}), 404

    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400

    try:
        expense.merchant = data.get("merchant", expense.merchant)
        expense.amount = float(data.get("amount", expense.amount))
        expense.category = data.get("category", expense.category)
        expense.date = datetime.strptime(data.get("date", expense.date.isoformat()), "%Y-%m-%d").date()
        expense.notes = data.get("notes", expense.notes)
        db.session.commit()
        return jsonify({"message": "Expense updated"})
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@expenses_bp.route("/api/expenses/<int:expense_id>", methods=["DELETE"])
@login_required
def delete_expense(expense_id):
    expense = Expense.query.filter_by(id=expense_id, user_id=current_user.id).first()
    if not expense:
        return jsonify({"error": "Expense not found"}), 404

    db.session.delete(expense)
    db.session.commit()
    return jsonify({"message": "Expense deleted"})

from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from models import db, Expense, Budget, Saving, User
from sqlalchemy import func, extract
from datetime import date

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
@dashboard_bp.route("/dashboard")
@login_required
def index():
    return render_template("dashboard.html")


@dashboard_bp.route("/api/dashboard/summary")
@login_required
def summary():
    """Return monthly summary data for the dashboard."""
    month = request.args.get("month", date.today().month, type=int)
    year = request.args.get("year", date.today().year, type=int)

    # Total expenses this month
    total_expenses = (
        db.session.query(func.coalesce(func.sum(Expense.amount), 0))
        .filter(
            Expense.user_id == current_user.id,
            extract("month", Expense.date) == month,
            extract("year", Expense.date) == year,
        )
        .scalar()
    )

    # Category breakdown
    category_data = (
        db.session.query(Expense.category, func.sum(Expense.amount))
        .filter(
            Expense.user_id == current_user.id,
            extract("month", Expense.date) == month,
            extract("year", Expense.date) == year,
        )
        .group_by(Expense.category)
        .all()
    )

    # Daily spending for trend chart
    daily_data = (
        db.session.query(Expense.date, func.sum(Expense.amount))
        .filter(
            Expense.user_id == current_user.id,
            extract("month", Expense.date) == month,
            extract("year", Expense.date) == year,
        )
        .group_by(Expense.date)
        .order_by(Expense.date)
        .all()
    )

    # Savings total
    total_savings = (
        db.session.query(func.coalesce(func.sum(Saving.current_amount), 0))
        .filter(Saving.user_id == current_user.id)
        .scalar()
    )

    # Budgets for the month
    budgets = Budget.query.filter_by(
        user_id=current_user.id, month=month, year=year
    ).all()

    budget_summary = []
    overspent = []
    for b in budgets:
        spent = (
            db.session.query(func.coalesce(func.sum(Expense.amount), 0))
            .filter(
                Expense.user_id == current_user.id,
                Expense.category == b.category,
                extract("month", Expense.date) == month,
                extract("year", Expense.date) == year,
            )
            .scalar()
        )
        budget_summary.append({
            "category": b.category,
            "limit": b.limit_amount,
            "spent": float(spent),
            "remaining": b.limit_amount - float(spent),
        })
        if float(spent) > b.limit_amount:
            overspent.append(b.category)

    income = current_user.income or 0
    balance = income - float(total_expenses)

    return jsonify({
        "income": income,
        "total_expenses": float(total_expenses),
        "total_savings": float(total_savings),
        "balance": balance,
        "categories": {row[0]: float(row[1]) for row in category_data},
        "daily_spending": [
            {"date": row[0].isoformat(), "amount": float(row[1])} for row in daily_data
        ],
        "budgets": budget_summary,
        "overspent": overspent,
        "month": month,
        "year": year,
    })


@dashboard_bp.route("/api/user/income", methods=["PUT"])
@login_required
def update_income():
    data = request.get_json()
    if not data or "income" not in data:
        return jsonify({"error": "Income value required"}), 400
    try:
        current_user.income = float(data["income"])
        db.session.commit()
        return jsonify({"message": "Income updated", "income": current_user.income})
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from models import db, Expense, Budget, Saving
from sqlalchemy import func, extract
from datetime import date
import json
import gemini_service

ai_bp = Blueprint("ai", __name__)


@ai_bp.route("/api/ai/category", methods=["POST"])
@login_required
def category_suggest():
    """Smart category auto-suggest from merchant name."""
    data = request.get_json()
    merchant = data.get("merchant", "").strip() if data else ""
    if not merchant:
        return jsonify({"error": "Merchant name required"}), 400

    result = gemini_service.suggest_category(merchant)
    return jsonify({"category": result.strip()})


@ai_bp.route("/api/ai/insights")
@login_required
def spending_insights():
    """AI spending insights for the current month."""
    month = request.args.get("month", date.today().month, type=int)
    year = request.args.get("year", date.today().year, type=int)

    # Build monthly summary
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

    total = sum(float(row[1]) for row in category_data)
    summary = {
        "month": month,
        "year": year,
        "total_expenses": total,
        "income": current_user.income or 0,
        "categories": {row[0]: float(row[1]) for row in category_data},
    }

    if total == 0:
        return jsonify({"insights": "No expenses recorded this month yet. Start adding expenses to get AI insights!"})

    result = gemini_service.get_spending_insights(summary)
    return jsonify({"insights": result})


@ai_bp.route("/api/ai/health-score")
@login_required
def health_score():
    """AI-generated financial health score."""
    month = date.today().month
    year = date.today().year

    total_expenses = (
        db.session.query(func.coalesce(func.sum(Expense.amount), 0))
        .filter(
            Expense.user_id == current_user.id,
            extract("month", Expense.date) == month,
            extract("year", Expense.date) == year,
        )
        .scalar()
    )

    total_savings = (
        db.session.query(func.coalesce(func.sum(Saving.current_amount), 0))
        .filter(Saving.user_id == current_user.id)
        .scalar()
    )

    # Find overspent categories
    budgets = Budget.query.filter_by(user_id=current_user.id, month=month, year=year).all()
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
        if float(spent) > b.limit_amount:
            overspent.append(b.category)

    result = gemini_service.get_health_score(
        savings=float(total_savings),
        income=current_user.income or 0,
        expenses=float(total_expenses),
        overspent=overspent,
    )

    # Try to parse JSON response
    try:
        parsed = json.loads(result)
        return jsonify(parsed)
    except json.JSONDecodeError:
        return jsonify({"score": 50, "reason": result})


@ai_bp.route("/api/ai/prediction")
@login_required
def prediction():
    """End-of-month spending prediction."""
    month = date.today().month
    year = date.today().year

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

    if not daily_data:
        return jsonify({"prediction": "No spending data yet this month. Add some expenses to get predictions!"})

    daily_spending = [{"date": row[0].isoformat(), "amount": float(row[1])} for row in daily_data]
    result = gemini_service.predict_end_of_month(daily_spending)
    return jsonify({"prediction": result})


@ai_bp.route("/api/ai/budget-recommend", methods=["POST"])
@login_required
def budget_recommend():
    """AI budget recommendation based on income."""
    data = request.get_json()
    income = float(data.get("income", current_user.income or 0)) if data else (current_user.income or 0)

    if income <= 0:
        return jsonify({"error": "Please set your income first"}), 400

    result = gemini_service.recommend_budget(income)

    try:
        parsed = json.loads(result)
        return jsonify({"recommendation": parsed})
    except json.JSONDecodeError:
        return jsonify({"recommendation": result})


@ai_bp.route("/api/ai/receipt", methods=["POST"])
@login_required
def receipt_parse():
    """Parse receipt text into structured expense data."""
    data = request.get_json()
    text = data.get("text", "").strip() if data else ""

    if not text:
        return jsonify({"error": "Receipt text required"}), 400

    result = gemini_service.parse_receipt(text)

    try:
        parsed = json.loads(result)
        return jsonify(parsed)
    except json.JSONDecodeError:
        return jsonify({"raw": result})

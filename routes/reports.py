from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from models import db, Expense
from sqlalchemy import func, extract
from datetime import date
import csv
import io
from flask import Response

reports_bp = Blueprint("reports", __name__)


@reports_bp.route("/reports")
@login_required
def index():
    return render_template("reports.html")


@reports_bp.route("/api/reports/monthly")
@login_required
def monthly_report():
    """Detailed monthly report with category and daily breakdown."""
    month = request.args.get("month", date.today().month, type=int)
    year = request.args.get("year", date.today().year, type=int)

    # Category breakdown
    cat_data = (
        db.session.query(Expense.category, func.sum(Expense.amount), func.count(Expense.id))
        .filter(
            Expense.user_id == current_user.id,
            extract("month", Expense.date) == month,
            extract("year", Expense.date) == year,
        )
        .group_by(Expense.category)
        .all()
    )

    # Daily breakdown
    daily_data = (
        db.session.query(Expense.date, func.sum(Expense.amount), func.count(Expense.id))
        .filter(
            Expense.user_id == current_user.id,
            extract("month", Expense.date) == month,
            extract("year", Expense.date) == year,
        )
        .group_by(Expense.date)
        .order_by(Expense.date)
        .all()
    )

    # Top merchants
    top_merchants = (
        db.session.query(Expense.merchant, func.sum(Expense.amount), func.count(Expense.id))
        .filter(
            Expense.user_id == current_user.id,
            extract("month", Expense.date) == month,
            extract("year", Expense.date) == year,
        )
        .group_by(Expense.merchant)
        .order_by(func.sum(Expense.amount).desc())
        .limit(10)
        .all()
    )

    total = sum(float(r[1]) for r in cat_data)

    return jsonify({
        "month": month,
        "year": year,
        "total": total,
        "income": current_user.income or 0,
        "savings_rate": round(((current_user.income or 0) - total) / (current_user.income or 1) * 100, 1),
        "categories": [
            {"name": r[0], "amount": float(r[1]), "count": r[2], "percentage": round(float(r[1]) / total * 100, 1) if total > 0 else 0}
            for r in cat_data
        ],
        "daily": [
            {"date": r[0].isoformat(), "amount": float(r[1]), "count": r[2]}
            for r in daily_data
        ],
        "top_merchants": [
            {"name": r[0], "amount": float(r[1]), "count": r[2]}
            for r in top_merchants
        ],
    })


@reports_bp.route("/api/reports/yearly")
@login_required
def yearly_report():
    """Monthly totals across the year."""
    year = request.args.get("year", date.today().year, type=int)

    monthly_data = (
        db.session.query(extract("month", Expense.date), func.sum(Expense.amount), func.count(Expense.id))
        .filter(
            Expense.user_id == current_user.id,
            extract("year", Expense.date) == year,
        )
        .group_by(extract("month", Expense.date))
        .order_by(extract("month", Expense.date))
        .all()
    )

    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    monthly_map = {int(r[0]): {"amount": float(r[1]), "count": r[2]} for r in monthly_data}

    return jsonify({
        "year": year,
        "total": sum(float(r[1]) for r in monthly_data),
        "months": [
            {"month": months[i], "month_num": i + 1, "amount": monthly_map.get(i + 1, {}).get("amount", 0), "count": monthly_map.get(i + 1, {}).get("count", 0)}
            for i in range(12)
        ],
    })


@reports_bp.route("/api/export/csv")
@login_required
def export_csv():
    """Export all expenses as CSV."""
    expenses = Expense.query.filter_by(user_id=current_user.id).order_by(Expense.date.desc()).all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Date", "Merchant", "Category", "Amount", "Notes"])
    for e in expenses:
        writer.writerow([e.date.isoformat(), e.merchant, e.category, e.amount, e.notes or ""])

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment;filename=expenses_{date.today().isoformat()}.csv"},
    )

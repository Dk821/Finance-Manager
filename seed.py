"""
Seed script – creates a demo user with realistic sample data.

Usage:
    python seed.py

Demo credentials:
    Username: demo
    Password: demo123
"""

from app import create_app
from models import (
    db, User, Expense, Budget, Saving,
    RecurringExpense, BillReminder, IncomeSource,
)
from datetime import date, timedelta
import random

app = create_app()

# ── Sample data pools ──────────────────────────────────────
MERCHANTS = {
    "Food": ["Swiggy", "Zomato", "Dominos", "McDonald's", "Starbucks", "Haldirams", "Pizza Hut", "KFC"],
    "Travel": ["Uber", "Ola", "IRCTC", "MakeMyTrip", "RedBus"],
    "Fuel": ["HP Petrol Pump", "Indian Oil", "Shell Fuel Station"],
    "Shopping": ["Amazon", "Flipkart", "Myntra", "Ajio", "Reliance Digital"],
    "Bills": ["Jio Recharge", "Airtel", "Electricity Board", "Water Board", "Gas Agency"],
    "Entertainment": ["Netflix", "Spotify", "BookMyShow", "Hotstar", "Amazon Prime"],
    "Health": ["Apollo Pharmacy", "MedPlus", "Dr. Sharma Clinic", "Practo", "Cult.fit"],
    "Education": ["Udemy", "Coursera", "Amazon Books", "Notion", "ChatGPT Plus"],
    "Others": ["ATM Withdrawal", "Gift Shop", "Laundry Express", "Courier Service"],
}

AMOUNT_RANGES = {
    "Food": (80, 650), "Travel": (100, 2500), "Fuel": (500, 2000),
    "Shopping": (300, 5000), "Bills": (200, 3000), "Entertainment": (99, 699),
    "Health": (100, 2000), "Education": (400, 1500), "Others": (50, 1500),
}


def seed():
    with app.app_context():
        # ── Check if demo user exists ──
        if User.query.filter_by(username="demo").first():
            print("⚠️  Demo user already exists. Deleting old data...")
            u = User.query.filter_by(username="demo").first()
            db.session.delete(u)
            db.session.commit()

        # ── Create demo user ──
        user = User(username="demo", email="demo@financeai.com", income=75000)
        user.set_password("demo123")
        db.session.add(user)
        db.session.commit()
        uid = user.id
        print(f"✅ Demo user created (id={uid})")

        # ── Expenses: ~60 entries over last 60 days ──
        today = date.today()
        expenses = []
        for i in range(60):
            cat = random.choice(list(MERCHANTS.keys()))
            merchant = random.choice(MERCHANTS[cat])
            lo, hi = AMOUNT_RANGES[cat]
            amount = round(random.uniform(lo, hi), 2)
            d = today - timedelta(days=random.randint(0, 60))
            notes_options = ["", "", "", "Paid via UPI", "Card payment", "Cash", "Split with friend"]
            expenses.append(Expense(
                user_id=uid, merchant=merchant, amount=amount,
                category=cat, date=d, notes=random.choice(notes_options),
            ))
        db.session.bulk_save_objects(expenses)
        db.session.commit()
        print(f"✅ {len(expenses)} expenses added")

        # ── Budgets for current month ──
        month, year = today.month, today.year
        budget_data = [
            ("Food", 6000), ("Shopping", 4000), ("Travel", 3000),
            ("Bills", 5000), ("Entertainment", 1500), ("Health", 2000),
            ("Fuel", 3000), ("Education", 2000),
        ]
        for cat, limit in budget_data:
            db.session.add(Budget(
                user_id=uid, category=cat,
                limit_amount=limit, month=month, year=year,
            ))
        db.session.commit()
        print(f"✅ {len(budget_data)} budgets added")

        # ── Savings goals ──
        savings_data = [
            ("Emergency Fund", 200000, 85000, today + timedelta(days=365)),
            ("New Laptop", 80000, 32000, today + timedelta(days=180)),
            ("Vacation Trip", 50000, 12000, today + timedelta(days=120)),
            ("Online Course", 15000, 15000, today + timedelta(days=30)),
        ]
        for name, target, current, deadline in savings_data:
            db.session.add(Saving(
                user_id=uid, goal_name=name,
                target_amount=target, current_amount=current, deadline=deadline,
            ))
        db.session.commit()
        print(f"✅ {len(savings_data)} savings goals added")

        # ── Recurring expenses (subscriptions) ──
        subs = [
            ("Netflix", 649, "Entertainment", "monthly", today + timedelta(days=12)),
            ("Spotify Premium", 119, "Entertainment", "monthly", today + timedelta(days=5)),
            ("ChatGPT Plus", 1650, "Education", "monthly", today + timedelta(days=18)),
            ("Gym Membership", 1500, "Health", "monthly", today + timedelta(days=1)),
            ("Cloud Storage", 130, "Bills", "monthly", today + timedelta(days=22)),
            ("Domain Renewal", 800, "Bills", "yearly", today + timedelta(days=90)),
        ]
        for name, amt, cat, freq, due in subs:
            db.session.add(RecurringExpense(
                user_id=uid, name=name, amount=amt,
                category=cat, frequency=freq, next_due=due, is_active=True,
            ))
        db.session.commit()
        print(f"✅ {len(subs)} subscriptions added")

        # ── Bill reminders ──
        reminders = [
            ("Electricity Bill", 1800, today + timedelta(days=3), "Bills", False),
            ("Internet Bill", 999, today + timedelta(days=7), "Bills", False),
            ("Credit Card EMI", 5000, today + timedelta(days=10), "Bills", False),
            ("Insurance Premium", 3500, today + timedelta(days=15), "Health", False),
            ("Mobile Recharge", 599, today - timedelta(days=2), "Bills", True),
            ("Water Bill", 450, today - timedelta(days=5), "Bills", True),
            ("Gas Cylinder", 900, today - timedelta(days=10), "Bills", True),
        ]
        for title, amt, due, cat, paid in reminders:
            db.session.add(BillReminder(
                user_id=uid, title=title, amount=amt,
                due_date=due, category=cat, is_paid=paid,
            ))
        db.session.commit()
        print(f"✅ {len(reminders)} bill reminders added")

        # ── Income sources ──
        incomes = [
            ("Salary", 60000, "monthly", True),
            ("Freelance Projects", 12000, "monthly", True),
            ("Interest Income", 3000, "monthly", True),
        ]
        for name, amt, freq, active in incomes:
            db.session.add(IncomeSource(
                user_id=uid, source_name=name, amount=amt,
                frequency=freq, is_active=active,
            ))
        db.session.commit()
        print(f"✅ {len(incomes)} income sources added")

        print("\n🎉 Seed complete!")
        print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        print("   Login:    demo")
        print("   Password: demo123")
        print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")


if __name__ == "__main__":
    seed()

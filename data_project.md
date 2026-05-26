# 💰 AI-Powered Personal Finance Manager - Project Overview

## 🌟 Project Vision
A modern, intelligent personal finance assistant that goes beyond simple expense tracking. By leveraging **Google Gemini AI**, the application provides users with actionable insights, budget recommendations based on proven financial rules, and predictive analytics to help them achieve their savings goals and maintain financial health.

---

## 🛠 Technology Stack

### Backend
- **Framework:** [Flask](https://flask.palletsprojects.com/) (Python)
- **Database ORM:** [SQLAlchemy](https://www.sqlalchemy.org/)
- **Authentication:** [Flask-Login](https://flask-login.readthedocs.io/)
- **Configuration:** `python-dotenv` for environment management.

### AI Engine
- **Provider:** Google Generative AI (Gemini API)
- **Model:** `gemini-2.0-flash` (configurable via `.env`)
- **Key Features:** Smart categorization, spending insights, health scoring, and receipt parsing.

### Frontend
- **Structure/Styling:** HTML5, CSS3, [Bootstrap 5](https://getbootstrap.com/)
- **Interactivity:** Vanilla JavaScript
- **Visualizations:** [Chart.js](https://www.chartjs.org/) for dynamic spending trends and category breakdowns.

### Database
- **Primary:** MySQL (managed via PyMySQL/SQLAlchemy)
- **Development Fallback:** SQLite

---

## 🚀 Core Features & Functionality

### 1. 📝 Expense Management
- **Manual Entry:** Track merchant, amount, category, date, and personal notes.
- **Smart Categorization:** AI automatically suggests a category (Food, Travel, Bills, etc.) based on the merchant name.
- **Filtering:** View and manage expenses by category and date range.

### 2. 📊 Budgeting & Progress
- **Custom Budgets:** Set monthly limits for specific spending categories.
- **AI Recommendations:** Generate a personalized budget plan using the **50/30/20 rule** based on user income.
- **Visual Tracking:** Real-time progress bars showing "Spent" vs. "Limit" with color-coded warnings for overspending.

### 3. 🐷 Savings Goals
- **Goal Orientated:** Create specific goals (e.g., "Emergency Fund", "New Laptop") with target amounts and deadlines.
- **Progress Monitoring:** Track current savings against targets with percentage completion visualization.

### 4. 📅 Recurring Expenses & Reminders
- **Subscriptions:** Manage recurring bills (Netflix, Rent) with frequency settings (weekly, monthly, yearly).
- **Bill Reminders:** Automated reminders for upcoming bills to avoid late fees.
- **Income Sources:** Track various streams of income beyond the primary salary.

---

## 🧠 AI-Driven Capabilities (`gemini_service.py`)

The application uses a custom AI service layer to interact with Gemini:

- **Financial Health Score:** Analyzes savings, income, and overspending to generate a 0-100 score with a detailed "reasoning" explanation.
- **Spending Insights:** Provides qualitative analysis of spending patterns, identifying bad habits and offering improvement tips.
- **End-of-Month Predictions:** Analyzes daily spending trends to predict final savings and issue warnings if the user is on track to overspend.
- **OCR Receipt Parsing:** Extracted text from receipts can be sent to AI to be converted into structured expense data (Merchant, Amount, Date, Category).

---

## 🗄 Data Model (`models.py`)

| Entity | Description | Key Attributes |
| :--- | :--- | :--- |
| **User** | System users and their profile. | `username`, `email`, `password_hash`, `income` |
| **Expense** | Individual spending transactions. | `merchant`, `amount`, `category`, `date`, `notes` |
| **Budget** | Monthly spending limits per category. | `category`, `limit_amount`, `month`, `year` |
| **Saving** | Long-term financial goals. | `goal_name`, `target_amount`, `current_amount`, `deadline` |
| **Recurring** | Subscriptions and repeating bills. | `name`, `amount`, `frequency`, `next_due` |
| **BillReminder**| Notifications for upcoming payments. | `title`, `amount`, `due_date`, `is_paid` |
| **IncomeSource**| Various ways the user earns money. | `source_name`, `amount`, `frequency` |

---

## 📂 Project Structure

```text
├── app.py                # Application entry point & Blueprint registration
├── config.py             # App configuration & Environment loading
├── models.py             # SQLAlchemy Database models
├── gemini_service.py     # Core AI logic and Gemini API integration
├── routes/               # Modular route handlers
│   ├── auth.py           # Login, Register, Logout
│   ├── ai.py             # AI Feature endpoints (Insights, Predictions, etc.)
│   ├── dashboard.py      # Summary data for charts
│   ├── expenses.py       # CRUD for transactions
│   └── ...               # Routes for budgets, savings, recurring, labels
├── static/               # Frontend assets
│   ├── css/              # Custom styling
│   └── js/app.js         # Core frontend logic & API interactions
└── templates/            # Jinja2 HTML templates
```

---

## 🔗 Key API Endpoints

- `GET /api/dashboard/summary`: Fetches all data needed for the main dashboard charts.
- `POST /api/ai/category`: Returns an AI-suggested category for a merchant.
- `GET /api/ai/insights`: Generates personal spending analysis.
- `GET /api/ai/health-score`: Calculates the 0-100 financial health score.
- `POST /api/ai/budget-recommend`: Generates a 50/30/20 budget plan.

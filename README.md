# 🤖 AI-Powered Personal Finance Manager

An AI-powered personal finance manager using Flask and Google Gemini to provide smart insights, predictions, and automated financial guidance.

## 🛠 Tech Stack

- **Backend:** Python 3, Flask, SQLAlchemy, PyMySQL
- **AI:** Google Gemini API (`gemini-2.5-flash`)
- **Frontend:** HTML, CSS, JavaScript, Bootstrap 5, Chart.js
- **Database:** MySQL

## 🚀 Setup & Run

### 1. Prerequisites
- Python 3.9+
- MySQL Server running on localhost

### 2. Create MySQL Database
```sql
CREATE DATABASE finance_db;
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment
Edit the `.env` file:
```
SECRET_KEY=your_super_secret_key_here_change_me
GEMINI_API_KEY=your_gemini_api_key_here
DATABASE_URL=mysql+pymysql://root:@localhost/finance_db
```

### 5. Run the App
```bash
python app.py
```

Visit: **http://localhost:5000**

## 📊 Features

### Core
- User registration & login
- Expense tracking (add, edit, delete, filter)
- Budget management with progress tracking
- Savings goals with progress visualization
- Dashboard with Chart.js charts

### AI (Gemini)
- 🏷️ Smart category auto-suggest from merchant name
- 💡 AI spending insights & analysis
- ❤️ Financial health score (0-100)
- 🔮 End-of-month prediction
- 📊 AI budget recommendations (50/30/20 rule)
- 🧾 Receipt text → structured expense (OCR)

## 📁 Project Structure
```
├── app.py                  # Flask app entry point
├── config.py               # Configuration
├── models.py               # Database models
├── gemini_service.py       # Gemini AI service
├── requirements.txt
├── .env
├── routes/
│   ├── auth.py             # Authentication
│   ├── expenses.py         # Expense CRUD
│   ├── budgets.py          # Budget management
│   ├── savings.py          # Savings goals
│   ├── dashboard.py        # Dashboard & summary
│   └── ai.py               # AI endpoints
├── static/
│   ├── css/style.css
│   └── js/app.js
└── templates/
    ├── base.html
    ├── login.html
    ├── register.html
    ├── dashboard.html
    ├── expenses.html
    ├── budgets.html
    └── savings.html
```

## 🗄 Database Schema

| Table | Columns |
|-------|---------|
| **users** | id, username, email, password_hash, income, created_at |
| **expenses** | id, user_id, merchant, amount, category, date, notes, created_at |
| **budgets** | id, user_id, category, limit_amount, month, year, created_at |
| **savings** | id, user_id, goal_name, target_amount, current_amount, deadline, created_at |

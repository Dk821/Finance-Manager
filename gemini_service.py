import os
import json
import time
import google.generativeai as genai

# ---------------------------------------------------------------------------
# Gemini Configuration
# ---------------------------------------------------------------------------
_API_KEY = os.getenv("GEMINI_API_KEY", "")
_MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
_model = None

if _API_KEY:
    genai.configure(api_key=_API_KEY)
    _model = genai.GenerativeModel(_MODEL_NAME)

# ---------------------------------------------------------------------------
# Simple TTL cache  {key: (timestamp, value)}
# ---------------------------------------------------------------------------
_cache: dict[str, tuple[float, str]] = {}
_CACHE_TTL = 600  # 10 minutes


def _cache_get(key: str):
    if key in _cache:
        ts, val = _cache[key]
        if time.time() - ts < _CACHE_TTL:
            return val
        del _cache[key]
    return None


def _cache_set(key: str, value: str):
    _cache[key] = (time.time(), value)


# ---------------------------------------------------------------------------
# Core helper
# ---------------------------------------------------------------------------
def ask_gemini(prompt: str, use_cache: bool = True) -> str:
    """Send a prompt to Gemini and return the text response."""
    if not _model:
        return "⚠️ Gemini API key not configured. Please set GEMINI_API_KEY in your .env file."

    if use_cache:
        cached = _cache_get(prompt)
        if cached:
            return cached

    try:
        response = _model.generate_content(prompt)
        text = response.text
        if use_cache:
            _cache_set(prompt, text)
        return text
    except Exception as e:
        return f"⚠️ AI service temporarily unavailable. Error: {str(e)}"


# ---------------------------------------------------------------------------
# Feature-specific functions
# ---------------------------------------------------------------------------
def suggest_category(merchant_name: str) -> str:
    prompt = (
        "Classify this expense merchant into one category:\n"
        "Food, Travel, Fuel, Shopping, Bills, Entertainment, Health, Education, Others.\n\n"
        f"Merchant: {merchant_name}\n\n"
        "Return only the category name, nothing else."
    )
    return ask_gemini(prompt)


def get_spending_insights(monthly_summary: dict) -> str:
    prompt = (
        "You are a personal finance advisor.\n\n"
        "Analyze this monthly expense summary and provide:\n"
        "1. Spending pattern\n"
        "2. Bad spending habits\n"
        "3. Positive financial habits\n"
        "4. 3 improvement tips\n\n"
        f"Data:\n{json.dumps(monthly_summary, indent=2)}\n\n"
        "Respond in short bullet points."
    )
    return ask_gemini(prompt)


def get_health_score(savings: float, income: float, expenses: float, overspent: list) -> str:
    prompt = (
        "Generate a financial health score from 0-100 based on this data:\n"
        f"Savings: {savings}\n"
        f"Income: {income}\n"
        f"Expenses: {expenses}\n"
        f"Overspent categories: {', '.join(overspent) if overspent else 'None'}\n\n"
        "Return ONLY valid JSON (no markdown, no code fences):\n"
        '{ "score": number, "reason": "short explanation" }'
    )
    return ask_gemini(prompt, use_cache=False)


def predict_end_of_month(daily_spending: list) -> str:
    prompt = (
        "Based on current spending trend, predict end-of-month savings.\n\n"
        f"Data (daily spending so far):\n{json.dumps(daily_spending)}\n\n"
        "Return:\n"
        "- predicted savings\n"
        "- warning if overspending\n"
        "- short advice\n\n"
        "Keep response concise with bullet points."
    )
    return ask_gemini(prompt, use_cache=False)


def recommend_budget(income: float) -> str:
    prompt = (
        "Create a monthly budget allocation using the 50/30/20 rule.\n\n"
        f"Income: {income}\n\n"
        "Return ONLY valid JSON (no markdown, no code fences) as an object "
        "where keys are category names and values are amounts. "
        "Include categories: Needs, Wants, Savings, and subcategories like "
        "Rent, Food, Transport, Entertainment, Shopping, Emergency Fund, Investments."
    )
    return ask_gemini(prompt)


def parse_receipt(text: str) -> str:
    prompt = (
        "Extract structured expense details from this receipt text:\n\n"
        f"{text}\n\n"
        "Return ONLY valid JSON (no markdown, no code fences):\n"
        '{ "merchant": "name", "amount": number, "date": "YYYY-MM-DD", "category": "category" }'
    )
    return ask_gemini(prompt, use_cache=False)

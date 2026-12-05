"""Application tier: business logic (calculations, decisions, validation)."""
import math
import os
import re
from datetime import date, datetime

LATE_FEE_MONTHLY_PERCENT = float(os.environ.get("LATE_FEE_MONTHLY_PERCENT", "1.5"))
CURRENCIES = ["USD", "EUR", "GBP", "CAD", "AUD", "MXN"]
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def days_overdue(due_date_str, today=None):
    today = today or date.today()
    due = datetime.strptime(due_date_str, "%Y-%m-%d").date()
    return max((today - due).days, 0)


def aging_bucket(days):
    if days == 0:
        return "Current", "ok"
    if days <= 30:
        return "1-30 days late", "warn"
    if days <= 60:
        return "31-60 days late", "late"
    return "61+ days late", "severe"


def late_fee(amount, days):
    """Simple interest: monthly % prorated by days overdue."""
    return round(amount * (LATE_FEE_MONTHLY_PERCENT / 100) * (days / 30), 2)


def reminder_tone(days):
    """Decision logic: how firm should the reminder be?"""
    if days <= 30:
        return "friendly"
    if days <= 60:
        return "firm"
    return "final notice"


def enrich(inv):
    """Add calculated fields to an invoice dict."""
    if inv["status"] == "paid":
        inv.update(days_overdue=0, bucket="Paid", badge="paid", fee=0.0,
                   total_due=0.0, tone="friendly")
        return inv
    days = days_overdue(inv["due_date"])
    bucket, badge = aging_bucket(days)
    fee = late_fee(inv["amount"], days)
    inv.update(days_overdue=days, bucket=bucket, badge=badge, fee=fee,
               total_due=round(inv["amount"] + fee, 2), tone=reminder_tone(days))
    return inv


def summarize(invoices):
    s = {"outstanding": 0.0, "overdue": 0.0, "fees": 0.0,
         "unpaid_count": 0, "overdue_count": 0, "fx_missing": False}
    for inv in invoices:
        if inv["status"] != "unpaid":
            continue
        s["unpaid_count"] += 1
        if inv["days_overdue"] > 0:
            s["overdue_count"] += 1
        if inv["home_total"] is None:
            s["fx_missing"] = True
            continue
        s["outstanding"] += inv["home_total"]
        s["fees"] += inv["home_fee"]
        if inv["days_overdue"] > 0:
            s["overdue"] += inv["home_total"]
    return s


def validate_invoice(form):
    """Server-side validation. Returns (clean_data, errors_by_field)."""
    errors = {}
    name = form.get("client_name", "").strip()
    email = form.get("client_email", "").strip()
    number = form.get("invoice_number", "").strip()
    currency = form.get("currency", "USD").strip()
    due = form.get("due_date", "").strip()

    if not name or len(name) > 100:
        errors["client_name"] = "Client name is required (max 100 characters)."
    if email and (len(email) > 120 or not EMAIL_RE.match(email)):
        errors["client_email"] = "Enter a valid email address or leave it blank."
    if not number or len(number) > 30:
        errors["invoice_number"] = "Invoice number is required (max 30 characters)."
    if currency not in CURRENCIES:
        errors["currency"] = "Choose a currency from the list."

    amount = None
    try:
        amount = round(float(form.get("amount", "")), 2)
        if not math.isfinite(amount) or amount <= 0 or amount > 1_000_000:
            raise ValueError
    except ValueError:
        errors["amount"] = "Amount must be a number greater than 0 and at most 1,000,000."

    try:
        parsed = datetime.strptime(due, "%Y-%m-%d").date()
        if parsed.year < 2000:
            raise ValueError
    except ValueError:
        errors["due_date"] = "Enter a valid due date."

    clean = {"client_name": name, "client_email": email, "invoice_number": number,
             "amount": amount, "currency": currency, "due_date": due}
    return clean, errors

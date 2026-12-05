"""Presentation/application tier entry point: Flask routes."""
import csv
import io
import os
import secrets

from dotenv import load_dotenv

load_dotenv(override=True)  # must run before the modules below read os.environ

from flask import (Flask, Response, abort, flash, jsonify, redirect,
                   render_template, request, session, url_for)

import ai_service
import db
import fx_service
import logic

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY")
if not app.secret_key:
    raise RuntimeError("SECRET_KEY is not set. Copy .env.example to .env and fill it in.")

BUSINESS_NAME = os.environ.get("BUSINESS_NAME", "Your Business")
HOME_CURRENCY = os.environ.get("HOME_CURRENCY", "USD")
db.init_db()


@app.before_request
def csrf_protect():
    """Reject any POST that doesn't carry this session's CSRF token."""
    if "csrf" not in session:
        session["csrf"] = secrets.token_hex(16)
    if request.method == "POST":
        token = request.form.get("csrf_token") or request.headers.get("X-CSRF-Token", "")
        if not secrets.compare_digest(token, session["csrf"]):
            abort(400)


@app.context_processor
def inject_globals():
    return {"csrf_token": session.get("csrf", ""), "business_name": BUSINESS_NAME,
            "home_currency": HOME_CURRENCY}


@app.route("/")
def dashboard():
    invoices = [logic.enrich(dict(r)) for r in db.list_invoices()]
    rates = {}
    for inv in invoices:
        cur = inv["currency"]
        if cur not in rates:
            rates[cur] = fx_service.get_rate(cur, HOME_CURRENCY)
        rate = rates[cur]
        inv["home_total"] = round(inv["total_due"] * rate, 2) if rate else None
        inv["home_fee"] = round(inv["fee"] * rate, 2) if rate else None
    # unpaid first, most overdue at the top
    invoices.sort(key=lambda i: (i["status"] == "paid", -i["days_overdue"]))
    return render_template("dashboard.html", invoices=invoices,
                           summary=logic.summarize(invoices))


@app.route("/add", methods=["GET", "POST"])
def add_invoice():
    if request.method == "POST":
        clean, errors = logic.validate_invoice(request.form)
        if errors:
            flash("Please fix the highlighted fields.", "error")
            return render_template("add.html", form=request.form, errors=errors,
                                   currencies=logic.CURRENCIES), 400
        db.add_invoice(clean)
        flash(f"Invoice {clean['invoice_number']} for {clean['client_name']} saved.", "success")
        return redirect(url_for("dashboard"))
    return render_template("add.html", form={}, errors={}, currencies=logic.CURRENCIES)

@app.route("/invoices/<int:invoice_id>/edit", methods=["GET", "POST"])
def edit_invoice(invoice_id):
    row = db.get_invoice(invoice_id)
    if row is None:
        abort(404)
    if request.method == "POST":
        clean, errors = logic.validate_invoice(request.form)
        if errors:
            flash("Please fix the highlighted fields.", "error")
            return render_template("add.html", form=request.form, errors=errors,
                                   currencies=logic.CURRENCIES, editing=True), 400
        db.update_invoice(invoice_id, clean)
        flash(f"Invoice {clean['invoice_number']} updated.", "success")
        return redirect(url_for("dashboard"))
    return render_template("add.html", form=dict(row), errors={},
                           currencies=logic.CURRENCIES, editing=True)

@app.route("/invoices/<int:invoice_id>/paid", methods=["POST"])
def mark_paid(invoice_id):
    if db.get_invoice(invoice_id) is None:
        abort(404)
    db.mark_paid(invoice_id)
    flash("Invoice marked as paid.", "success")
    return redirect(url_for("dashboard"))


@app.route("/invoices/<int:invoice_id>/reminder", methods=["POST"])
def reminder(invoice_id):
    """Called by JavaScript (fetch). JS talks only to Flask; Flask talks to the AI."""
    row = db.get_invoice(invoice_id)
    if row is None:
        return jsonify(error="Invoice not found."), 404
    inv = logic.enrich(dict(row))
    if inv["status"] == "paid":
        return jsonify(error="This invoice is already paid."), 400
    try:
        text = ai_service.draft_reminder(inv, BUSINESS_NAME)
    except ai_service.AIError as exc:
        return jsonify(error=str(exc)), 502
    db.increment_reminders(invoice_id)
    return jsonify(reminder=text, tone=inv["tone"])


@app.route("/export.csv")
def export_csv():
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["Invoice", "Client", "Amount", "Currency", "Due date", "Status",
                     "Days overdue", "Late fee", "Total due"])
    for r in db.list_invoices():
        i = logic.enrich(dict(r))
        writer.writerow([i["invoice_number"], i["client_name"], i["amount"], i["currency"],
                         i["due_date"], i["status"], i["days_overdue"], i["fee"], i["total_due"]])
    return Response(out.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=invoices.csv"})


@app.errorhandler(400)
@app.errorhandler(404)
@app.errorhandler(500)
def friendly_error(err):
    code = getattr(err, "code", 500)
    msg = {400: "That request couldn't be processed. Please go back and try again.",
           404: "We couldn't find that page."}.get(code, "Something went wrong on our side.")
    return render_template("error.html", code=code, message=msg), code


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")

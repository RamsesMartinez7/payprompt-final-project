"""Data tier: all SQLite access lives here. Every query is parameterized."""
import os
import sqlite3

DB_PATH = os.environ.get("DATABASE_PATH", "invoices.db")


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_conn() as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_name TEXT NOT NULL,
                client_email TEXT,
                invoice_number TEXT NOT NULL,
                amount REAL NOT NULL,
                currency TEXT NOT NULL DEFAULT 'USD',
                due_date TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'unpaid',
                reminders_sent INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )"""
        )


def add_invoice(c):
    with get_conn() as conn:  # CREATE
        conn.execute(
            """INSERT INTO invoices
               (client_name, client_email, invoice_number, amount, currency, due_date)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (c["client_name"], c["client_email"], c["invoice_number"],
             c["amount"], c["currency"], c["due_date"]),
        )


def list_invoices():
    with get_conn() as conn:  # READ (all)
        return conn.execute("SELECT * FROM invoices").fetchall()


def get_invoice(invoice_id):
    with get_conn() as conn:  # READ (one)
        return conn.execute("SELECT * FROM invoices WHERE id = ?", (invoice_id,)).fetchone()


def mark_paid(invoice_id):
    with get_conn() as conn:  # UPDATE
        conn.execute("UPDATE invoices SET status = 'paid' WHERE id = ?", (invoice_id,))


def increment_reminders(invoice_id):
    with get_conn() as conn:  # UPDATE
        conn.execute(
            "UPDATE invoices SET reminders_sent = reminders_sent + 1 WHERE id = ?",
            (invoice_id,),
        )
def update_invoice(invoice_id, c):
    with get_conn() as conn:  # UPDATE
        conn.execute(
            """UPDATE invoices
               SET client_name = ?, client_email = ?, invoice_number = ?,
                   amount = ?, currency = ?, due_date = ?
               WHERE id = ?""",
            (c["client_name"], c["client_email"], c["invoice_number"],
             c["amount"], c["currency"], c["due_date"], invoice_id),
        )
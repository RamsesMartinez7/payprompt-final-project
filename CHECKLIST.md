# Requirements Checklist

## Presentation Tier
- [x] HTML via Flask/Jinja with shared base layout (templates/base.html)
- [x] Custom CSS, consistent colors and typography (static/style.css)
- [x] JavaScript: client-side form validation + fetch() reminder dialog (static/app.js)
- [x] Usable on computer and phone (responsive CSS, stacked cards under 720px)

## Application Tier
- [x] Flask app with 3+ routes, POST accepted (/, /add, /invoices/<id>/paid, /invoices/<id>/reminder, /export.csv)
- [x] Business logic in Python (logic.py: days overdue, late fee, aging, tone)
- [x] Input validation and friendly error handling

## Data Tier
- [x] SQLite saves and loads data between sessions (db.py)

## Configuration and Security
- [x] Secrets loaded from environment variables
- [x] .env used locally, listed in .gitignore, never committed
- [x] .env.example provided
- [x] No external calls from JavaScript; all go through Flask

## Integration
- [x] AI API (gpt-5.4-nano) drafts payment reminders
- [x] Public currency-exchange API (bonus)
- [x] CSV export

## GitHub and Documentation
- [x] New GitHub repository created for this project
- [x] Public (or instructor added as collaborator)
- [x] README.md with what it does, how to run it, and env vars

## Bonus
- [x] SQLite database with create, read, update (+5)
- [x] Third-party non-AI API: exchange rates (+5)

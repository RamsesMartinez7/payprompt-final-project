# PayPrompt

A web app for small service businesses (cleaners, contractors, tutors, freelancers) that tracks unpaid invoices, calculates late fees and aging, and uses AI to draft polite payment reminder emails.

## The problem
Small business owners chase late payments by hand using spreadsheets, memory, and awkward emails. PayPrompt shows who owes what and how late it is, calculates the late fee, and drafts a reminder with the right tone.

## Features
- Add invoices (validated in the browser with JavaScript and again on the server)
- Edit invoices to correct mistakes
- Dashboard with aging buckets (Current, 1-30, 31-60, 61+ days) and totals
- Late-fee calculation: monthly percentage prorated by days overdue
  (late fee = amount × monthly rate × days overdue ÷ 30)
- AI-drafted reminder emails; the tone (friendly / firm / final notice) is chosen by business logic based on how late the invoice is
- Foreign-currency invoices are converted to your home currency in the dashboard totals and shown as an estimate on each invoice row (public exchange-rate API)
- Mark invoices as paid
- Export all invoices to CSV
- Works on phone and desktop

## Tech
- Python, Flask/Jinja templates
- SQLite database
- Vanilla JavaScript and custom CSS
- Integrations: AI API (gpt-5.4-nano), Frankfurter exchange-rate API, CSV export

## Install and run
1. `git clone https://github.com/RamsesMartinez7/payprompt-final-project.git` and then `cd payprompt-final-project`
2. `python3 -m venv venv`, then activate it
   (Windows: `venv\Scripts\activate`; Mac/Linux: `source venv/bin/activate`)
3. `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and fill in the values
   (make a secret key with `python -c "import secrets; print(secrets.token_hex(32))"`)
5. Start the app with `flask --app app run --port 5001`, then open http://127.0.0.1:5001 in your browser
   (port 5001 is used because macOS reserves port 5000 for AirPlay Receiver)
6. Stop the server with `Ctrl + C`

The SQLite database file is created automatically the first time the app runs.

## Environment variables
Set these in your `.env` file (see `.env.example` for placeholders).

| Name | Purpose |
|---|---|
| SECRET_KEY | Signs Flask sessions and CSRF tokens (required) |
| OPENAI_API_KEY | AI API key (class key) |
| OPENAI_MODEL | AI model name (default `gpt-5.4-nano`) |
| BUSINESS_NAME | Business name used in reminder emails |
| HOME_CURRENCY | Currency used for dashboard totals (e.g. USD) |
| LATE_FEE_MONTHLY_PERCENT | Late fee rate per 30 days overdue (e.g. 1.5) |
| FX_API_URL | Exchange-rate endpoint (no key needed) |
| DATABASE_PATH | SQLite file location (e.g. invoices.db) |
| FLASK_DEBUG | Only used when starting with `python app.py`; keep at 0 |

## Project structure
- `app.py`: Flask routes (application tier entry point)
- `logic.py`: business logic (days overdue, late fees, aging, tone, validation)
- `db.py`: SQLite data access (create, read, update)
- `ai_service.py`: AI API integration
- `fx_service.py`: exchange-rate API integration
- `templates/`: Jinja HTML pages with a shared base layout
- `static/`: CSS and JavaScript

## Security
- Secrets live only in `.env`, which is listed in `.gitignore` and never committed
- All outside service calls are made by Flask on the server, never by browser JavaScript
- SQL queries are parameterized, and templates auto-escape output
- All POST requests require a CSRF token
- Input is validated in the browser and again on the server
- Errors show friendly messages instead of crashing, and debug mode is off by default
- Only the information needed for a reminder is sent to the AI (the client's email address is not sent)
# PayPrompt

A web app for small service businesses (cleaners, contractors, tutors, freelancers) that
tracks unpaid invoices, calculates late fees and aging, and uses AI to draft polite payment
reminder emails.

## The problem
Owners chase late payments by hand: spreadsheets, memory, and awkward emails. PayPrompt shows
who owes what and how late it is, calculates the late fee, and drafts the right-toned reminder.

## Features
- Add invoices (validated in the browser with JavaScript and again on the server)
- Dashboard with aging buckets (Current, 1-30, 31-60, 61+ days) and totals
- Late-fee calculation (monthly % prorated by days overdue)
- AI-drafted reminder emails; tone (friendly / firm / final notice) chosen by business logic
- Foreign-currency invoices are converted to your home currency in the dashboard totals (public exchange-rate API)
- Export all invoices to CSV
- Works on phone and desktop

## Tech
Python, Flask/Jinja, SQLite, vanilla JavaScript, custom CSS.
Integrations: AI API (gpt-5.4-nano), Frankfurter exchange-rate API, CSV export.

## Install and run
1. `git clone https://github.com/RamsesMartinez7/payprompt-final-project.git` and then `cd payprompt-final-project`
2. `python -m venv venv`, then activate it
   (Windows: `venv\Scripts\activate`; Mac/Linux: `source venv/bin/activate`)
3. `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and fill in the values
   (make a secret key with `python -c "import secrets; print(secrets.token_hex(32))"`)
5. Start the app with `flask --app app run --port 5001`, then open http://127.0.0.1:5001 in your browser
   (port 5001 is used because macOS reserves port 5000 for AirPlay Receiver)
6. Stop the server with `Ctrl + C`

## Environment variables
| Name | Purpose |
|---|---|
| SECRET_KEY | Signs Flask sessions / CSRF tokens (required) |
| OPENAI_API_KEY | AI API key (class key) |
| OPENAI_MODEL | AI model name (default gpt-5.4-nano) |
| BUSINESS_NAME | Name used in reminder emails |
| HOME_CURRENCY | Currency used for dashboard totals |
| LATE_FEE_MONTHLY_PERCENT | Late fee rate per 30 days |
| FX_API_URL | Exchange-rate endpoint (no key needed) |
| DATABASE_PATH | SQLite file location |
| FLASK_DEBUG | Set to 1 for debug mode locally |

## Security
Secrets live only in `.env` (git-ignored). All outside calls are made by Flask, never by
browser JavaScript. SQL is parameterized, templates auto-escape output, POSTs require a
CSRF token, and input is validated on both client and server.

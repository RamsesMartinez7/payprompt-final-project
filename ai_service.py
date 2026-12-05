"""Integration #1: AI API drafts payment-reminder emails. Called only from Flask."""
import os


class AIError(Exception):
    """Friendly, user-safe error message."""


def draft_reminder(inv, business_name):
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise AIError("AI drafting is not configured. Ask the administrator to set the API key.")

    from openai import OpenAI, OpenAIError  # imported here so the app still runs without it

    model = os.environ.get("OPENAI_MODEL", "gpt-5.4-nano")
    # Privacy: we send only what the email needs. The client's email address is NOT sent.
    facts = (
        f"Business: {business_name}\n"
        f"Client: {inv['client_name']}\n"
        f"Invoice number: {inv['invoice_number']}\n"
        f"Amount: {inv['amount']:.2f} {inv['currency']}\n"
        f"Due date: {inv['due_date']}\n"
        f"Days overdue: {inv['days_overdue']}\n"
        f"Late fee so far: {inv['fee']:.2f} {inv['currency']}\n"
        f"Total now due: {inv['total_due']:.2f} {inv['currency']}\n"
        f"Tone: {inv['tone']}"
    )
    system = (
        "You write short, professional payment-reminder emails for small businesses. "
        "Use only the facts provided; never invent dates, fees, or threats. "
        "Output a subject line followed by the email body in plain text."
    )
    try:
        client = OpenAI(api_key=api_key, timeout=20)
        resp = client.chat.completions.create(
            model=model,
            messages=[{"role": "system", "content": system},
                      {"role": "user", "content": facts}],
        )
        text = (resp.choices[0].message.content or "").strip()
    except OpenAIError as exc:
        print("AI ERROR:", type(exc) .__name__, exc)
        raise AIError("The AI service is unavailable right now. Please try again in a minute.")
    if not text:
        raise AIError("The AI service returned an empty draft. Please try again.")
    return text

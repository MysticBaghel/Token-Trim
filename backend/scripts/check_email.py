"""Offline configuration check. No secrets printed or email sent."""
from pathlib import Path

from dotenv import load_dotenv

from app.mail import gmail_enabled, missing, origin

if __name__ == "__main__":
    load_dotenv(Path(__file__).resolve().parents[2] / ".env")
    fields = missing()
    if fields:
        raise SystemExit("Missing or invalid settings: " + ", ".join(fields))
    if gmail_enabled():
        print("Gmail settings present. Offline check only.")
        if not origin():
            print("Summary only. Set PUBLIC_SITE_URL to include a public link.")
    else:
        print("Resend settings present. Offline check only.")

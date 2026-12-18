"""Offline configuration check. No secrets printed or email sent."""
from pathlib import Path

from dotenv import load_dotenv

from app.mail import missing

if __name__ == "__main__":
    load_dotenv(Path(__file__).resolve().parents[2] / ".env")
    fields = missing()
    if fields:
        raise SystemExit("Missing or invalid settings: " + ", ".join(fields))
    print("Settings present. Verify your sender domain and delivery in Resend.")

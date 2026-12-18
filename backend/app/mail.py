"""Render a transactional report email without including private lead fields."""

import hashlib
import os
from decimal import Decimal
from email.utils import parseaddr
from html import escape
from urllib.parse import urlsplit

import httpx


def origin() -> str:
    value = os.getenv("PUBLIC_SITE_URL", "").strip().rstrip("/")
    try:
        url = urlsplit(value)
        if (
            url.scheme == "https"
            and url.hostname
            and "." in url.hostname
            and not (url.username or url.password or url.path or url.query or url.fragment)
            and not any(c.isspace() for c in value)
        ):
            return value
    except ValueError:
        pass
    return ""


def missing() -> list[str]:
    sender = os.getenv("REPORT_FROM", "").strip()
    checks = {
        "PUBLIC_SITE_URL": origin(),
        "RESEND_API_KEY": os.getenv("RESEND_API_KEY", "").strip(),
        "REPORT_FROM": "@" in parseaddr(sender)[1] and "\n" not in sender and "\r" not in sender,
    }
    return [name for name, value in checks.items() if not value]


def render(data: dict, link: str) -> dict:
    amounts = [
        ("Current monthly cost", "baseline"),
        ("Estimated monthly cost", "optimized"),
        ("Potential monthly savings", "monthly_savings"),
        ("Potential annual savings", "annual_savings"),
    ]
    values = [(label, f"${Decimal(str(data[k])):,.2f}") for label, k in amounts]
    text = "\n".join(f"{label}  {amount}" for label, amount in values)
    rows = "".join(
        f'<tr><td style="padding:10px 0">{label}</td><td align="right"><b>{amount}</b></td></tr>'
        for label, amount in values
    )
    url = escape(link, quote=True)
    note = "Anyone with the link can see the usage and costs. Test model quality before switching."
    html = f"""<!doctype html><html lang="en"><body style="background:#f4f7f6;padding:20px">
    <div style="max-width:540px;margin:auto;background:white;padding:28px;border-radius:14px;
    font:16px/1.5 Arial,sans-serif;color:#19292c">
    <strong style="color:#08634e">TokenTrim</strong><h1 style="font-size:24px">Your cost report</h1>
    <table style="width:100%;font:15px Arial,sans-serif">{rows}</table>
    <p><a href="{url}" style="display:inline-block;background:#08634e;color:white;padding:12px 20px;
    border-radius:8px;text-decoration:none">Open your report</a></p>
    <p style="font-size:13px;color:#506862">{note}</p>
    <a style="font-size:12px;word-break:break-all;color:#08634e" href="{url}">{url}</a>
    </div></body></html>"""
    return {
        "subject": "Your TokenTrim cost report",
        "text": f"{text}\n\n{link}\n\n{note}",
        "html": html,
    }


def deliver(email: str, rid: str, data: dict) -> str:
    if missing():
        return "unavailable"
    key = os.environ["RESEND_API_KEY"].strip()
    fingerprint = hashlib.sha256(f"{rid}/{email}".encode()).hexdigest()
    try:
        response = httpx.post(
            "https://api.resend.com/emails",
            headers={"Authorization": f"Bearer {key}", "Idempotency-Key": fingerprint},
            json={
                "from": os.environ["REPORT_FROM"].strip(),
                "to": [email],
                **render(data, f"{origin()}/report/{rid}"),
            },
            timeout=8,
        )
        if response.is_success and isinstance(response.json(), dict) and response.json().get("id"):
            return "accepted"
    except (httpx.HTTPError, ValueError):
        pass
    return "failed"

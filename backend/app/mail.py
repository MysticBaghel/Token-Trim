"""Render a transactional report email without including private lead fields."""

import base64
import hashlib
import os
import re
from decimal import Decimal
from email.message import EmailMessage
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


GMAIL_KEYS = ("GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET", "GOOGLE_REFRESH_TOKEN", "GMAIL_SENDER")


def gmail_enabled():
    return any(os.getenv(k, "").strip() for k in GMAIL_KEYS)


def missing() -> list[str]:
    if gmail_enabled():
        fields = [key for key in GMAIL_KEYS if not os.getenv(key, "").strip()]
        if "GMAIL_SENDER" not in fields and not re.fullmatch(
            r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+[.][a-zA-Z]{2,}", os.environ["GMAIL_SENDER"]
        ):
            fields.append("GMAIL_SENDER")
        return fields
    sender = os.getenv("REPORT_FROM", "").strip()
    checks = {
        "PUBLIC_SITE_URL": origin(),
        "RESEND_API_KEY": os.getenv("RESEND_API_KEY", "").strip(),
        "REPORT_FROM": "@" in parseaddr(sender)[1] and "\n" not in sender and "\r" not in sender,
    }
    return [name for name, value in checks.items() if not value]


def render(data: dict, link: str) -> dict:
    def money(n):
        return f"${Decimal(str(n)):,.2f}"

    def table(rows):
        return (
            '<table width="100%" style="font:14px Arial;color:#203932">'
            + "".join(
                f'<tr><td style="padding:7px 0">{escape(label)}</td>'
                f'<td align="right" style="overflow-wrap:anywhere"><b>{escape(value)}</b></td></tr>'
                for label, value in rows
            )
            + "</table>"
        )

    def plain(rows):
        return "\n".join(f"{k}  {v}" for k, v in rows)

    base = Decimal(str(data["baseline"]))
    saved = Decimal(str(data["monthly_savings"]))
    rate = f" ({saved / base:.1%})" if base else ""
    label = {"reported": "Reported monthly bill", "estimated": "Estimated current cost"}
    totals = [
        (label.get(data.get("baseline_source"), "Current monthly cost"), money(base)),
        ("Estimated monthly cost", money(data["optimized"])),
        ("Potential monthly savings", money(saved) + rate),
        ("Potential annual savings", money(data["annual_savings"])),
    ]
    date = str(data.get("created_at", ""))[:10]
    title = "Monthly model comparison"
    text = [f"TokenTrim · {title} · {date}", plain(totals)]
    blocks = []
    for line in data.get("lines", []):
        heading = f"{line['task']} · {line['quality'].replace('_', ' ')}"
        rows = [
            (
                "Current model",
                line["model_id"]
                if line["model_id"] not in ("Current bill", "")
                else "Unspecified (bill only)",
            ),
        ]
        if line.get("selected"):
            rows.append(("Model to test", line["selected"]))
        rows.extend(
            [
                ("Requests per month", f"{line['monthly_requests']:,}"),
                ("Input tokens per request", f"{line['input_tokens']:,}"),
                ("Output tokens per request", f"{line['output_tokens']:,}"),
                ("Monthly cost", money(line["baseline"]) + " → " + money(line["optimized"])),
            ]
        )
        task = line["task"]
        check = {
            "chat": "Compare answer accuracy and escalation decisions on past support chats.",
            "code generation": "Run both models on the same coding tasks and compare test results.",
            "summarisation": "Check both summaries for omissions and unsupported claims.",
            "RAG/Q&A": "Compare answers against their cited sources.",
        }.get(task, "Compare output quality on the same sample requests before switching.")
        action = check if line.get("selected") else str(line["recommendation"])
        text.append(f"{heading}\n{plain(rows)}\n{action}")
        blocks.append(f"""<div style="border-top:1px solid #dce7e3;margin-top:20px">
        <h2 style="font-size:18px">{escape(heading)}</h2>{table(rows)}
        <p style="color:#305e50">{escape(action)}</p></div>""")
    note = (
        f"USD · Pricing snapshot {data.get('registry_version', '')}. "
        "Monthly savings equal current cost minus estimated cost. "
        "The annual estimate assumes 12 months at the same usage and prices."
    )
    text.append(note)
    button = ""
    if link:
        warning = "Anyone with this link can view the report."
        text.append(f"{link}\n{warning}")
        button = f"""<p><a href="{escape(link)}" style="color:#08634e">
        View report online</a></p><small>{warning}</small>"""
    html = f"""<!doctype html><html lang="en"><body style="background:#eff5f3;padding:12px">
    <div style="max-width:560px;margin:auto;background:white;padding:22px;border-radius:14px;
    font:15px/1.5 Arial,sans-serif;color:#19292c">
    <strong style="color:#08634e">TokenTrim</strong> &nbsp; · &nbsp; {escape(date)}
    <h1 style="font-size:23px">{title}</h1>
    <div style="background:#e7f7ef;padding:12px;border-radius:10px">{table(totals)}</div>
    {"".join(blocks)}{button}
    <p style="font-size:13px;color:#52665f">{escape(note)}</p></div></body></html>"""
    return {
        "subject": f"TokenTrim · Model cost comparison {date}",
        "text": "\n\n".join(text),
        "html": html,
    }


def gmail_delivery(email, rid, data):
    site = origin()
    content = render(data, f"{site}/report/{rid}" if site else "")
    try:
        message = EmailMessage()
        message["From"] = f"TokenTrim <{os.environ['GMAIL_SENDER']}>"
        message["To"] = email
        message["Subject"] = content["subject"]
        message.set_content(content["text"])
        message.add_alternative(content["html"], subtype="html")
        raw = base64.urlsafe_b64encode(message.as_bytes()).decode("ascii")
        response = httpx.post(
            "https://oauth2.googleapis.com/token",
            data={
                "client_id": os.environ["GOOGLE_CLIENT_ID"].strip(),
                "client_secret": os.environ["GOOGLE_CLIENT_SECRET"].strip(),
                "refresh_token": os.environ["GOOGLE_REFRESH_TOKEN"].strip(),
                "grant_type": "refresh_token",
            },
            timeout=8,
        )
        response.raise_for_status()
        token = response.json()["access_token"]
        if not isinstance(token, str) or not token:
            return "failed"
        response = httpx.post(
            "https://gmail.googleapis.com/gmail/v1/users/me/messages/send",
            headers={"Authorization": f"Bearer {token}"},
            json={"raw": raw},
            timeout=12,
        )
        if response.is_success and response.json()["id"]:
            return "accepted"
    except (httpx.HTTPError, ValueError, KeyError, TypeError):
        pass
    return "failed"


def deliver(email: str, rid: str, data: dict) -> str:
    if missing():
        return "unavailable"
    if gmail_enabled():
        return gmail_delivery(email, rid, data)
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

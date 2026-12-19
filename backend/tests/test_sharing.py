import httpx
import pytest
from fastapi.testclient import TestClient

from app import mail
from app.main import app

client = TestClient(app)
payload = {
    "workload": {
        "lines": [
            dict(
                model_id="",
                quality="basic",
                task="code generation",
                input_tokens=1000,
                output_tokens=300,
                monthly_spend=700,
                monthly_requests=100000,
            )
        ]
    },
    "selected": "deepseek/deepseek-flash",
}


@pytest.fixture
def configured(monkeypatch):
    monkeypatch.setenv("PUBLIC_SITE_URL", "https://reports.example.org/")
    monkeypatch.setenv("REPORT_FROM", "TokenTrim <reports@example.org>")
    monkeypatch.setenv("RESEND_API_KEY", "test-only")
    return client.post("/api/v2/reports", json=payload).json()


def test_link_without_mail(monkeypatch):
    monkeypatch.delenv("PUBLIC_SITE_URL", raising=False)
    assert not client.get("/api/v2/sharing").json()["email_available"]
    row = client.post("/api/v2/reports", json=payload).json()
    assert row["url"] is None
    url = f"/api/v2/reports/{row['id']}/email"
    assert (
        client.post(url, json={"token": row["token"], "email": "a@example.org"}).status_code == 503
    )
    assert client.get("/api/v1/reports/" + row["id"]).status_code == 200


def test_retry_and_public_fields(configured, monkeypatch):
    calls = []

    def post(url, **kw):
        calls.append(kw)
        if len(calls) == 1:
            raise httpx.ReadTimeout("timeout")
        return httpx.Response(200, json={"id": "fake-id"})

    monkeypatch.setattr(mail.httpx, "post", post)
    row = configured
    url = f"/api/v2/reports/{row['id']}/email"
    contact = {
        "email": "reader@example.org",
        "token": row["token"],
        "company": "Hidden",
        "alerts": True,
    }
    assert client.post(url, json=contact).json()["email_status"] == "failed"
    assert client.post(url, json=contact).json()["email_status"] == "accepted"
    assert calls[0]["headers"]["Idempotency-Key"] == calls[1]["headers"]["Idempotency-Key"]
    assert row["url"] == "https://reports.example.org/report/" + row["id"]
    for part in ("text", "html"):
        body = calls[0]["json"][part]
        assert row["url"] in body and "$634.00" in body and row["token"] not in body
    public = client.get("/api/v1/reports/" + row["id"])
    assert not any(
        s in public.text for s in ("Hidden", "reader@", row["token"], "alerts", "test-only")
    )
    assert client.post(url, json=contact | dict(email="b@example.org")).status_code == 409


def test_email_requires_private_token_and_valid_email(configured):
    url = f"/api/v2/reports/{configured['id']}/email"
    assert (
        client.post(url, json={"email": "reader@example.org", "token": "x" * 43}).status_code == 403
    )
    assert client.post(url, json={"email": "bad", "token": configured["token"]}).status_code == 422


def test_provider_failure_and_quota(configured, monkeypatch):
    monkeypatch.setattr(mail.httpx, "post", lambda *a, **kw: httpx.Response(401))
    url = f"/api/v2/reports/{configured['id']}/email"
    contact = {"email": "reader@example.org", "token": configured["token"]}
    for _ in range(5):
        assert client.post(url, json=contact).json()["email_status"] == "failed"
    assert client.post(url, json=contact).status_code == 429


@pytest.mark.parametrize("site", ["", "https://reports.example.org"])
@pytest.mark.parametrize("failure", ["", "refresh", "send"])
def test_gmail_recipient(monkeypatch, site, failure):
    import base64
    from email import policy
    from email.parser import BytesParser

    for name in mail.GMAIL_KEYS:
        monkeypatch.setenv(name, "dummy")
    monkeypatch.setenv("GMAIL_SENDER", "sender@example.org")
    monkeypatch.setenv("PUBLIC_SITE_URL", site)
    assert client.get("/api/v2/sharing").json()["email_available"]
    row = client.post("/api/v2/reports", json=payload).json()
    messages = []

    def post(url, **kw):
        if url == "https://oauth2.googleapis.com/token":
            assert kw["data"]["refresh_token"] == "dummy"
            return httpx.Response(
                400 if failure == "refresh" else 200,
                request=httpx.Request("POST", url),
                json={"access_token": "access"},
            )
        assert url == "https://gmail.googleapis.com/gmail/v1/users/me/messages/send"
        assert kw["headers"]["Authorization"] == "Bearer access"
        raw = base64.urlsafe_b64decode(kw["json"]["raw"])
        message = BytesParser(policy=policy.default).parsebytes(raw)
        messages.append(message)
        assert message["To"] == "reader@example.org"
        assert message["From"].addresses[0].addr_spec == "sender@example.org"
        for part in message.iter_parts():
            body = part.get_content()
            assert "Potential monthly savings" in body
            for value in (
                "deepseek/deepseek-flash",
                "100,000",
                "1,000",
                "300",
                "code generation",
                "basic",
                "90.6%",
                "bill only",
            ):
                assert value in body
            assert "localhost" not in body and row["token"] not in body
            assert (f"/report/{row['id']}" in body) == bool(site)
        return httpx.Response(403 if failure == "send" else 200, json={"id": "abc"})

    monkeypatch.setattr(mail.httpx, "post", post)
    contact = {"token": row["token"], "email": "reader@example.org"}
    result = client.post(f"/api/v2/reports/{row['id']}/email", json=contact)
    assert result.json()["email_status"] == ("failed" if failure else "accepted")
    assert len(messages) == int(failure != "refresh")

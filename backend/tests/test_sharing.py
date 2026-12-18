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

import pytest


@pytest.fixture(autouse=True)
def local_store(monkeypatch, tmp_path):
    from app.mail import GMAIL_KEYS

    for name in GMAIL_KEYS:
        monkeypatch.delenv(name, raising=False)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("RESEND_API_KEY", raising=False)
    monkeypatch.setenv("TOKEN_TRIM_DB", str(tmp_path / "test.sqlite3"))


@pytest.fixture(autouse=True)
def registry_clock(monkeypatch):
    import datetime

    from app.logic import scoring

    class Snapshot(datetime.date):
        @classmethod
        def today(cls):
            return cls(2026, 12, 18)

    monkeypatch.setattr(scoring, "date", Snapshot)

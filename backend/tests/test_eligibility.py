
from types import SimpleNamespace

from app.engine.eligibility import (
    QUALITY,
    check_eligibility,
)


def make_model():
    return {
        "id": "test/model",
        "context": 8192,
        "max_output": 2048,
        "pricing_input_cap": None,
    }


def make_line():
    return SimpleNamespace(
        input_tokens=1000,
        output_tokens=200,
        task="chat",
    )


def add_evidence(monkeypatch, tier):
    monkeypatch.setitem(
        QUALITY["models"],
        "test/model",
        {
            "chat": {
                "tier": tier,
                "sources": ["synthetic-test-fixture"],
            }
        },
    )


def test_unknown_quality_rejected():
    eligible, _ = check_eligibility(
        make_model(), make_line()
    )
    assert not eligible


def test_adequate_model_accepted(monkeypatch):
    add_evidence(monkeypatch, "adequate")

    eligible, _ = check_eligibility(
        make_model(), make_line()
    )
    assert eligible


def test_basic_model_rejected_for_frontier(monkeypatch):
    add_evidence(monkeypatch, "basic")

    eligible, _ = check_eligibility(
        make_model(),
        make_line(),
        "must_stay_frontier",
    )
    assert not eligible


def test_context_limit(monkeypatch):
    add_evidence(monkeypatch, "frontier")

    line = make_line()
    line.input_tokens = 10000

    eligible, _ = check_eligibility(make_model(), line)
    assert not eligible


def test_output_limit(monkeypatch):
    add_evidence(monkeypatch, "frontier")

    line = make_line()
    line.output_tokens = 3000

    eligible, _ = check_eligibility(make_model(), line)
    assert not eligible


def test_missing_context_rejected():
    model = make_model()
    model["context"] = None

    eligible, _ = check_eligibility(model, make_line())
    assert not eligible

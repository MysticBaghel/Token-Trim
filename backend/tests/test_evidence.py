from decimal import Decimal as D

import pytest
from fastapi.testclient import TestClient

from app.logic.ranking import choices
from app.logic.scoring import fresh, percentile
from app.logic.strategies.benchmark_aware import calculate
from app.main import app
from app.registry.loader import MODELS
from app.reports import reserve
from app.schemas.workload import Line
from evaluations.runner import evaluate

BASE = dict(
    model_id="openai/gpt-6.3-astra",
    task="chat",
    monthly_requests=100000,
    input_tokens=1000,
    output_tokens=300,
)


def run(**kw):
    return calculate(Line(**(BASE | kw)))


def test_distinct_pareto_choices():
    rows = [
        dict(model_id=k, optimized_cost=c, benchmark_score=q)
        for k, c, q in [("a", 2, 60), ("b", 5, 86), ("c", 8, 90), ("d", 12, 90)]
    ]
    assert [r["model_id"] for r in choices(rows, 5).values()] == ["a", "b", "c"]


def test_harness_and_task_isolation():
    assert run(task="code generation")["monthly_savings"] == 0
    r = run(task="code generation", harness="Codex")
    assert r["recommended_models"] == ["openai/gpt-6.2-sol"]
    assert r["rejected_models"]["openai/gpt-6-luna"] == "Quality requirement not satisfied"
    assert r["recommendations"]["highest_quality"]["model_id"] == BASE["model_id"]
    assert run(task="classification")["recommendations"]["best_value"] is None
    assert (
        run(task="creative writing")["recommendations"]["highest_quality"]["model_id"]
        == "google/gemini-4-carbon"
    )


def test_no_effort_transfer():
    assert run(reasoning="off")["monthly_savings"] == 0
    assert run(quality="frontier")["monthly_savings"] == 0


def test_capability_before_attestation():
    m = "deepseek/deepseek-v4-pro"
    r = run(required_capabilities=["vision"], validated_alternatives=[m])
    assert "Unsupported" in r["rejected_models"][m]
    assert m not in r["recommended_models"]


def test_stale_baseline_and_revision(monkeypatch):
    assert not fresh("2026-01-01", 90)
    m = MODELS["google/gemini-4-neon"]
    monkeypatch.setitem(m, "revision", "changed")
    assert run()["rejected_models"][m["id"]] == "Revision mismatch"
    monkeypatch.setitem(MODELS[BASE["model_id"]], "verified_on", "2025-01-01")
    assert run()["monthly_savings"] == 0


def test_stale_evidence(monkeypatch):
    from app.logic.eligibility import QUALITY

    key = "google/gemini-4-neon"
    monkeypatch.setitem(QUALITY["models"][key]["chat"], "checked", "2025-01-01")
    assert run()["rejected_models"][key] == "Stale benchmark"


def test_groq_batch_replaces_cache():
    r = run(
        model_id="groq/openai/gpt-oss-120b",
        task="extraction",
        batch_eligible_share=1,
        repeated_prefix_share=1,
        cache_hit_share=1,
    )
    assert r["optimized"] == r["baseline"] / 2
    assert sum(r["scenario"]["waterfall"].values()) == r["monthly_savings"]


def test_model_usage_and_reasoning():
    assert run(usage={BASE["model_id"]: dict(output_multiplier=2, reasoning_tokens=100)})[
        "baseline"
    ] == D(3600)
    with pytest.raises(ValueError):
        run(reasoning_tokens=128000)


def test_tied_percentile_and_small_cohort():
    assert percentile(3, [1, 2, 3, 3, 4]) == 60
    with pytest.raises(ValueError):
        percentile(2, [1, 2])


def test_custom_validation():
    rows = [
        dict(
            id=i,
            gold={"amount": 2},
            current={"amount": 2},
            candidate={"amount": 2},
            critical_pass=True,
        )
        for i in range(10)
    ]
    assert evaluate(rows, "extraction", 0, minimum=10, iterations=50)["passes"]
    rows[0]["critical_pass"] = False
    assert not evaluate(rows, "extraction", 0, minimum=10, iterations=50)["passes"]


def test_share_privacy_and_limits():
    client = TestClient(app)
    payload = dict(workload={"lines": [BASE]}, email="private@example.org", company="hidden")
    r = client.post("/api/v1/reports", json=payload)
    assert r.status_code == 200
    public = client.get("/api/v1/reports/" + r.json()["id"])
    assert (
        public.status_code == 200 and "hidden" not in public.text and "private" not in public.text
    )
    for _ in range(4):
        assert client.post("/api/v1/reports", json=payload).status_code == 200
    assert client.post("/api/v1/reports", json=payload).status_code == 429


def test_global_budget():
    from types import SimpleNamespace

    from fastapi import HTTPException

    for i in range(100):
        reserve(SimpleNamespace(client=SimpleNamespace(host=str(i))), "ai")
    with pytest.raises(HTTPException):
        reserve(SimpleNamespace(client=None), "ai")


def test_summary_pairs_and_missing_review():
    rows = [
        dict(
            id=i,
            gold={"points": 2, "limit": 40},
            current={"words": 25, "claims": 2, "supported": 2, "covered": 2},
            candidate={"words": 25, "claims": 2, "supported": 1, "covered": 2},
            critical_pass=True,
        )
        for i in range(5)
    ]
    r = evaluate(rows, "summarisation", 0.02, minimum=5, iterations=50)
    assert not r["passes"] and r["delta"] == -0.25


def test_unverified_discount_and_no_duplicate_saving():
    r = run(task="summarisation", batch_eligible_share=1, currently_batched=True)
    assert r["monthly_savings"] == 0
    assert any(a["optimized_cost"] < a["standard_cost"] for a in r["unverified_options"])


def test_single_harness_tie_break():
    r = run(model_id="anthropic/claude-fable-5-2", task="code generation", harness="Claude Code")
    assert r["recommendations"]["highest_quality"]["model_id"] == "anthropic/claude-opus-5-5"


def test_routing_overhead_can_erase_savings():
    r = run(
        task="extraction",
        easy_share=0.5,
        validated_easy_models=["deepseek/deepseek-flash"],
        routing_cost_monthly=2000,
    )
    assert r["monthly_savings"] == 0


def test_registry_evidence_has_source_and_configuration():
    import json

    from app.logic.scoring import ROOT

    records = json.loads((ROOT / "benchmarks.json").read_text())
    assert {r["model_id"] for r in records} == set(MODELS)
    assert all(
        r["configuration"]
        and r["source_url"].startswith("https://")
        and "evaluation_date" in r
        and r["limitations"]
        for r in records
    )

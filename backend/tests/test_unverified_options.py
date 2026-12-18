from decimal import Decimal as D

from fastapi.testclient import TestClient

from app.engine.eligibility import QUALITY
from app.engine.optimizer import optimize, optimize_line
from app.main import app
from app.registry.loader import MODELS
from app.schemas.workload import Line, Workload

OPUS = "anthropic/claude-opus-5-5"
HAIKU = "anthropic/claude-haiku-5-5"
NEON = "google/gemini-4-neon"
SMALL = "mistral/mistral-small-2603"
MINISTRAL = "mistral/ministral-3b-2512"
# A Mistral model with no task evidence: cheaper unverified models exist, but
# none of the benchmarked frontier models is cheaper.
BASE = dict(
    model_id=SMALL,
    monthly_requests=100_000,
    input_tokens=1000,
    output_tokens=300,
    task="summarisation",
    quality="frontier",
)


def test_no_quality_evidence_keeps_current_model():
    result = optimize(Workload(lines=[BASE]))
    line = result["lines"][0]
    assert result["baseline"] == result["optimized"] == D(33)
    assert line["status"] == "no_quality_evidence"
    assert line["recommended_models"] == [SMALL]
    assert line["best_value"] is None
    assert [a["optimized_cost"] for a in line["alternatives"]] == sorted(
        a["optimized_cost"] for a in line["alternatives"]
    )
    assert all(a["optimized_cost"] >= line["baseline"] for a in line["alternatives"])
    assert result["monthly_savings"] == result["annual_savings"] == 0
    assert all(v == 0 for v in result["savings_by_lever"].values())
    assert "Cheaper models exist" in line["recommendation"]
    options = line["unverified_options"]
    assert len(options) >= 3
    assert [a["standard_cost"] for a in options] == sorted(a["standard_cost"] for a in options)
    assert {a["model_id"]: a["standard_cost"] for a in options}[MINISTRAL] == D(13)
    for a in options:
        model = MODELS[a["model_id"]]
        assert model["context"] is not None and model["context"] >= 1300
        assert model["max_output"] is not None and model["max_output"] >= 300
        assert model.get("pricing_input_cap") is None or model["pricing_input_cap"] >= 1000
        assert a["pricing_source"] == model["source"]
        assert a["standard_cost"] < line["baseline"]


def test_user_validated_model_becomes_a_candidate():
    result = optimize(Workload(lines=[BASE | {"validated_alternatives": [MINISTRAL]}]))
    line = result["lines"][0]
    assert result["optimized"] == D(13)
    assert result["monthly_savings"] == D(20)
    assert line["status"] == "savings_found"
    assert line["recommended_models"] == [MINISTRAL]
    assert MINISTRAL not in [a["model_id"] for a in line["unverified_options"]]
    assert result["savings_by_lever"]["replacement"] == D(20)
    assert sum(result["savings_by_lever"].values()) == result["monthly_savings"]


def test_options_exclude_insufficient_quality_and_invalid_limits(monkeypatch):
    # Synthetic evidence verifies that a known quality failure is not 'untested'.
    monkeypatch.setitem(
        QUALITY["models"],
        HAIKU,
        {
            "summarisation": {
                "tier": "basic",
                "revision": MODELS[HAIKU]["revision"],
                "score": 1,
                "sources": ["synthetic"],
            },
        },
    )
    for key, limits in [
        ("test/unknown-context", {"context": None}),
        ("test/unknown-output", {"max_output": None}),
        ("test/short-context", {"context": 1299}),
        ("test/short-output", {"max_output": 299}),
        ("test/price-cap", {"pricing_input_cap": 999}),
    ]:
        monkeypatch.setitem(
            MODELS,
            key,
            MODELS[HAIKU]
            | {
                "id": key,
                "input": "0.001",
                "output": "0.001",
                **limits,
            },
        )
    line = optimize_line(Line(**(BASE | {"model_id": NEON})))
    assert line["rejected_models"][HAIKU] == "Quality requirement not satisfied"
    assert all(
        a["model_id"] != HAIKU and not a["model_id"].startswith("test/")
        for a in line["unverified_options"]
    )
    assert line["recommended_models"] == [NEON]


def test_missing_sources_are_unverified(monkeypatch):
    monkeypatch.setitem(QUALITY["models"], HAIKU, {"summarisation": {"tier": "basic"}})
    line = optimize_line(Line(**(BASE | {"model_id": OPUS, "quality": "basic"})))
    assert line["rejected_models"][HAIKU] == "Missing benchmark evidence"
    assert HAIKU in [a["model_id"] for a in line["unverified_options"]]


def test_zero_workload_is_already_optimal():
    line = optimize_line(Line(**(BASE | {"monthly_requests": 0})))
    assert line["status"] == "already_optimal"
    assert line["unverified_options"] == []


def test_api_serializes_options_and_preserves_quality_aliases():
    client = TestClient(app)
    response = client.post(
        "/api/v1/calculate",
        json={
            "lines": [
                BASE
                | {
                    "model_id": OPUS,
                    "quality": "cheapest_that_works",
                }
            ]
        },
    )
    assert response.status_code == 200
    line = response.json()["lines"][0]
    assert line["status"] == "no_quality_evidence"
    assert line["quality_requirement"] == "cheapest_that_works"
    assert line["recommended_models"] == [OPUS]
    assert HAIKU in {r["model_id"] for r in line["unverified_options"]}

from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from app.logic.shortlist import LIST, OBS
from app.main import REGISTRY_TASKS, app
from app.registry.loader import MODELS

client = TestClient(app)
BASE = dict(
    task="code generation",
    monthly_requests=100000,
    input_tokens=1000,
    output_tokens=300,
    monthly_spend=700,
)


def compare(**overrides):
    response = client.post("/api/v1/alternatives", json=BASE | overrides)
    assert response.status_code == 200
    return response.json()["shortlist"]


@pytest.mark.parametrize("task", REGISTRY_TASKS)
def test_three_distinct_options_for_sample(task):
    rows = compare(task=task)
    assert len({r["model_id"] for r in rows}) == len(rows) == 3
    costs = [Decimal(str(r["monthly_cost"])) for r in rows]
    assert costs == sorted(costs)
    assert all(Decimal(str(r["difference"])) == 700 - c > 0 for r, c in zip(rows, costs))


def test_bill_and_exclusion():
    assert compare(monthly_spend=66) == []
    assert len(compare(monthly_spend=70)) == 1
    assert (
        compare(model_id="deepseek/deepseek-flash")[0]["model_id"] == "google/gemini-3.1-flash-lite"
    )
    assert all(r["difference"] is None for r in compare(monthly_spend=None))


def test_token_mix_changes_order():
    assert compare()[0]["model_id"] == "deepseek/deepseek-flash"
    assert compare(output_tokens=20)[0]["model_id"] == "google/gemini-3.1-flash-lite"


def test_no_hidden_attestation():
    result = client.post(
        "/api/v1/calculate",
        json={"lines": [BASE | dict(model_id="openai/gpt-6.3-astra", task="extraction")]},
    ).json()
    assert len(result["lines"][0]["shortlist"]) == 3
    assert float(result["monthly_savings"]) == 0


def test_evidence_integrity():
    for items in LIST["tasks"].values():
        assert len({r["model_id"] for r in items}) == len(items)
        for r in items:
            assert r["revision"] == MODELS[r["model_id"]]["revision"]
            if "reference" in r:
                assert r["reference"] in LIST["sources"]
            for field in ["observation", "long_observation"]:
                if field in r:
                    assert OBS[r[field]]["model_id"] == r["model_id"]

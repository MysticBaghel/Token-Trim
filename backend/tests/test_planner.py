from decimal import Decimal as D

import pytest
from fastapi.testclient import TestClient

from app.logic.catalog import LEVELS, TASKS, catalog
from app.main import app
from app.registry.loader import MODELS

client = TestClient(app)
base = dict(
    task="code generation",
    model_id="",
    input_tokens=1000,
    output_tokens=300,
    monthly_requests=100000,
    monthly_spend=700,
    quality="basic",
)


def compare(**kwargs):
    r = client.post("/api/v2/alternatives", json=base | kwargs)
    assert r.status_code == 200, r.text
    return r.json()


@pytest.mark.parametrize("task", TASKS)
@pytest.mark.parametrize("tier", LEVELS)
def test_catalog_and_comparison_agree(task, tier):
    rows = catalog(task)
    assert len({r["model_id"] for r in rows}) == 9
    assert all(r["source"].startswith("https://") for r in rows)
    example = TASKS[task]
    result = compare(
        task=task,
        quality=tier,
        monthly_requests=10000,
        input_tokens=example["input"],
        output_tokens=example["output"],
    )
    picks = result["shortlist"]
    assert len(picks) == 3
    assert [r["model_id"] for r in picks] == [
        r["model_id"] for r in rows if r["quality_tier"] == tier
    ]
    assert all(round(r["difference"] + r["monthly_cost"], 2) == 700 for r in picks)
    assert all(not r["qualified"] for r in picks)


def test_actual_bill_and_current_exclusion():
    assert compare(monthly_spend=1)["shortlist"] == []
    result = compare(model_id="anthropic/claude-haiku-5-5")
    assert len(result["shortlist"]) == 2
    assert result["list_cost"] == 25 and result["baseline"] == 700
    assert result["shortlist"][0]["difference"] == 634
    assert compare(model_id="anthropic/claude-haiku-5-5", monthly_spend=None)["baseline"] == 25


def test_stale_and_technical_checks(monkeypatch):
    key = "deepseek/deepseek-flash"
    monkeypatch.setitem(MODELS[key], "verified_on", "2020-01-01")
    assert key in compare()["rejected_models"]
    assert not compare(input_tokens=1049999)["shortlist"]
    assert not compare(required_capabilities=["structured_output"], task="mathematics")["shortlist"]


def test_full_plan_reconciles():
    line = base | dict(
        model_id="openai/gpt-6.3-astra",
        monthly_spend=None,
        repeated_prefix_share=0.7,
        cache_hit_share=0.8,
        batch_eligible_share=0.5,
    )
    response = client.post("/api/v2/calculate", json={"lines": [line, line]}).json()
    assert response["monthly_savings"] > 0
    sums = sum(D(str(n)) for n in response["savings_by_lever"].values())
    assert sums == D(str(response["baseline"])) - D(str(response["optimized"]))
    assert round(response["annual_savings"], 2) == round(response["monthly_savings"] * 12, 2)


def test_easy_route_requires_validation():
    line = base | dict(model_id="openai/gpt-6.3-astra", quality="frontier", easy_share=0.95)

    def plan(**changes):
        r = client.post("/api/v2/calculate", json={"lines": [line | changes]})
        return r.json()["lines"][0]["scenario"]["kind"]

    assert plan() != "routing"
    assert plan(validated_easy_models=["openai/gpt-6-luna"]) == "routing"


def test_selected_report_is_repriced_and_private():
    payload = dict(
        workload={"lines": [base]},
        email="lead@example.org",
        company="Secret",
        selected="deepseek/deepseek-flash",
    )
    response = client.post("/api/v2/reports", json=payload)
    report = client.get("/api/v1/reports/" + response.json()["id"])
    assert report.json()["monthly_savings"] == "634.00"
    assert "Secret" not in report.text and "example.org" not in report.text
    assert client.post("/api/v2/reports", json=payload | {"selected": "fake"}).status_code == 422

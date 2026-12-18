from decimal import Decimal as D

from fastapi.testclient import TestClient

from app.engine.eligibility import QUALITY, get_quality
from app.engine.optimizer import optimize_line
from app.engine.ranking import all_rankings, blended_cost, rankings_for_task
from app.main import app
from app.registry.loader import MODELS
from app.schemas.workload import Line

BASE = dict(
    model_id="openai/gpt-6.3-astra", monthly_requests=100_000, input_tokens=1000, output_tokens=300
)


def test_every_task_has_a_ranked_list():
    rankings = all_rankings()["tasks"]
    assert set(rankings) == set(QUALITY["tasks"])
    for task, rows in rankings.items():
        assert all(r["rank"] is None for r in rows if r["performance_score"] is None)
        assert {row["model_id"] for row in rows} == set(MODELS), task


def test_quality_ranks_are_independent_of_price():
    for task, rows in all_rankings()["tasks"].items():
        ranked = [row for row in rows if row["rank"] is not None]
        assert [row["rank"] for row in ranked] == list(range(1, len(ranked) + 1))
        assert all(row["value_score"] is None for row in ranked)
        assert [row["performance_score"] for row in ranked] == sorted(
            (row["performance_score"] for row in ranked), reverse=True
        )
        assert all(row["quality_tier"] != "unverified" for row in ranked)


def test_rankings_include_both_cost_and_performance_columns():
    rows = {row["model_id"]: row for row in rankings_for_task("chat")}
    astra = rows["openai/gpt-6.3-astra"]
    quality = get_quality("openai/gpt-6.3-astra", "chat")
    assert astra["performance_score"] == quality["score"]
    assert astra["blended_cost_per_million"] == blended_cost(MODELS["openai/gpt-6.3-astra"])
    assert astra["value_score"] is None
    assert astra["coverage"] == 100


def test_tiers_follow_the_documented_bands():
    from app.logic.scoring import build

    assert QUALITY == build()
    for tasks in QUALITY["models"].values():
        for evidence in tasks.values():
            assert evidence["score"] >= QUALITY["thresholds"][evidence["tier"]]
            assert evidence["sources"][0].startswith("https://")
            if evidence["confidence"] != "high":
                assert evidence["tier"] != "frontier"


def test_every_registry_model_has_prices_limits_and_sources():
    for model_id, model in MODELS.items():
        assert model["context"] is not None, model_id
        assert model["max_output"] is not None, model_id
        assert D(model["input"]) >= 0 and D(model["output"]) >= 0, model_id
        assert model["source"].startswith("https://"), model_id


def test_good_enough_chat_is_not_always_haiku():
    line = optimize_line(Line(**(BASE | {"task": "chat", "quality": "good_enough"})))
    assert line["recommended_models"] != ["anthropic/claude-haiku-5-5"]
    assert line["scenario"]["kind"] == "replacement"
    winner = line["alternatives"][0]
    assert winner["model_id"] == line["recommended_models"][0]
    assert winner["quality_tier"] in ("adequate", "frontier")
    assert winner["coverage"] >= 60
    assert line["recommendations"]["lowest_cost"] == winner


def test_ranking_endpoint_and_task_filter():
    client = TestClient(app)
    response = client.get("/api/v1/rankings")
    assert response.status_code == 200
    body = response.json()
    assert set(body["tasks"]) == set(QUALITY["tasks"])
    assert body["method"]["value_score"]
    filtered = client.get("/api/v1/rankings", params={"task": "chat"})
    assert filtered.status_code == 200
    assert filtered.json()["task"] == "chat"
    assert filtered.json()["models"][0]["rank"] == 1
    assert client.get("/api/v1/rankings", params={"task": "nope"}).status_code == 400

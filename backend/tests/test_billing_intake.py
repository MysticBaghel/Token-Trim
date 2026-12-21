import pytest
from fastapi.testclient import TestClient

from app.intake import validate_draft
from app.main import app
from app.usage_facts import enrich

DESCRIPTION = (
    "We use GPT-6.3 Astra for customer support chatbots. We handle 100,000 API requests "
    "per month, averaging 2,000 input tokens and 500 output tokens per request. "
    "Our monthly API expenditure is $1,500. We require adequate quality for everyday "
    "customer queries."
)
FACTS = dict(
    model_id="openai/gpt-6.3-astra",
    monthly_requests=100000,
    input_tokens=2000,
    output_tokens=500,
    task="chat",
    quality="adequate",
)


def draft(text, **extras):
    raw = {"lines": [{"fields": FACTS | extras}]}
    return enrich(validate_draft(raw), text)["lines"][0]


def test_reported_and_estimated_baselines():
    client = TestClient(app)
    line = draft(DESCRIPTION)["fields"]
    assert line["monthly_spend"] == 1500
    url = "/api/v2/alternatives"
    actual = client.post(url, json=line).json()
    assert actual["baseline_source"] == "reported"
    assert actual["baseline"] == 1500
    pick = actual["shortlist"][0]
    assert pick["monthly_cost"] == 450
    assert pick["difference"] == 1050
    assert actual["annual_savings"] == 12600
    estimate = client.post(url, json=FACTS).json()
    assert estimate["baseline_source"] == "estimated"
    assert estimate["baseline"] == 3600


@pytest.mark.parametrize(
    "text, expected",
    [
        ("We pay USD 1,275.50 per month.", 1275.50),
        ("Our monthly bill is $0.", 0),
        ("We spend 1500 USD monthly.", 1500),
        ("Our annual bill is $15,000.", None),
        ("Monthly budget is $400.", None),
        ("We want to save $500 per month.", None),
        ("We pay €100 per month.", None),
        ("We pay $1,200 monthly. We also pay $450 monthly.", None),
    ],
)
def test_spend(text, expected):
    assert draft(text)["fields"].get("monthly_spend") == expected


@pytest.mark.parametrize(
    "text,rate",
    [
        ("40% of our input tokens are cached.", 0.4),
        ("Cache hit rate: 99.56%", 0.9956),
        ("We cache 0% of input.", 0),
        ("80% batch eligible.", None),
        ("Cache hit rate is 120%.", None),
    ],
)
def test_cache(text, rate):
    result = draft(DESCRIPTION + " " + text)["fields"]
    assert result.get("cache_hit_share") == rate
    assert result["monthly_spend"] == 1500


def test_multi():
    raw = {"lines": [{"fields": {}}, {"fields": {}}]}
    result = enrich(validate_draft(raw), DESCRIPTION)
    assert all("monthly_spend" not in d["fields"] for d in result["lines"])


def test_cache_fraction_of_all_input_is_applied_once():
    line = draft(
        DESCRIPTION + " 40% of our input tokens are cached.",
        repeated_prefix_share=0.4,
        cache_hit_share=0.4,
    )["fields"]
    assert line["cache_hit_share"] * line["repeated_prefix_share"] == 0.4


@pytest.mark.parametrize("bill,label", [(1500, "reported"), (None, "estimated")])
def test_share_basis(bill, label):
    client = TestClient(app)
    line = FACTS | {"monthly_spend": bill}
    report = client.post(
        "/api/v2/reports", json={"workload": {"lines": [line]}, "selected": "openai/gpt-6.1-terra"}
    ).json()
    public = client.get("/api/v1/reports/" + report["id"]).json()
    assert public["baseline_source"] == label

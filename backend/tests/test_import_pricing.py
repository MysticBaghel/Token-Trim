from decimal import Decimal as D

import pytest

from app.logic.planner import compare, comparison_report
from app.schemas.workload import Line, Workload


def line(**updates):
    values = dict(
        model_id="deepseek/deepseek-flash",
        task="code generation",
        quality="basic",
        monthly_requests=1000000,
        input_tokens=100,
        output_tokens=2,
        measured=dict(hits=90000000, misses=10400000, output=2200000),
    )
    return Line(**(values | updates))


def test_exact_totals_and_actual_bill():
    # 90M cache hits, 10.4M misses and 2.2M output at peak rates.
    data = compare(line(monthly_spend="1.23"))
    assert data["list_cost"] == D("6.30")
    assert data["baseline"] == D("1.23")
    assert compare(line())["baseline"] == D("6.30")
    assert data["status"] == "already_optimised"
    assert data["annual_savings"] == 0
    assert data["shortlist"] == []
    assert data["alternatives"]
    assert any(row["cache"] for row in data["alternatives"])


def test_manual_cache_percent_and_unsupported_cache_fallback():
    uncached = compare(line(measured=None))
    cached = compare(
        line(measured=None, currently_cached=True, repeated_prefix_share=1, cache_hit_share="0.9")
    )
    assert cached["baseline"] == D("5.94") < uncached["baseline"]
    original = {a["model_id"]: a["monthly_cost"] for a in uncached["alternatives"]}
    for row in cached["alternatives"]:
        if row["cache"]:
            assert row["monthly_cost"] < original[row["model_id"]]
        else:
            assert row["monthly_cost"] == original[row["model_id"]]


def test_missing_candidates_is_not_optimised():
    result = compare(
        line(measured=None, model_id="", monthly_spend=100, input_tokens=1049999, output_tokens=1)
    )
    assert result["status"] == "no_match"


def test_reject_inconsistent_totals():
    with pytest.raises(ValueError, match="averages"):
        compare(line(input_tokens=250))


def test_report_reprices_exact_totals():
    sample = line(monthly_spend=100)
    result = compare(sample)
    assert result["status"] == "savings_found"
    top = result["shortlist"][0]
    report = comparison_report(Workload(lines=[sample]), top["model_id"])
    assert report["optimized"] == top["monthly_cost"]
    assert report["monthly_savings"] == top["difference"]

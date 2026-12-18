"""Use a reviewed candidate list, then rank by actual USD savings."""

import json
from decimal import Decimal

from app.logic.scoring import ROOT, fresh
from app.registry.loader import MODELS
from app.schemas.workload import Line

LIST = json.loads((ROOT / "alternatives.json").read_text())
OBS = {r["id"]: r for r in json.loads((ROOT / "benchmarks.json").read_text())}
LABELS = {
    "directory": "Model directory",
    "haiku": "Provider use case",
    "sonnet": "Provider use case",
    "sol": "Text capability only",
    "flash": "Provider use case",
    "litellm": "Feature match only",
}


def shortlist(
    line: Line, priced: dict, eligible: list, baseline: Decimal | None, current: str | None
):
    verified = {r["model_id"]: r for r in eligible}
    pool = []
    for item in LIST["tasks"][line.task]:
        key = item["model_id"]
        if key == current or key not in priced or item["revision"] != MODELS[key]["revision"]:
            continue
        plan = priced[key]
        monthly = plan["cost"].quantize(Decimal(".01"))
        delta = baseline.quantize(Decimal(".01")) - monthly if baseline is not None else None
        if delta is not None and delta <= 0:
            continue
        ref = item.get("reference")
        obs = OBS.get(item.get("observation"))
        if line.input_tokens > item.get("long_above", line.input_tokens):
            obs = OBS[item["long_observation"]]
        config = obs["configuration"] if obs else {}
        if line.harness != "general" and line.harness != config.get("harness"):
            continue
        effort = config.get("effort")
        if line.reasoning not in ("auto", effort) and not (line.reasoning == "on" and effort):
            continue
        if obs:
            if obs["revision"] != item["revision"] or not fresh(obs["retrieved_on"], 90):
                continue
            value = str(obs["raw_score"])
            label = (
                "#" + value
                if obs["metric"] == "rank"
                else f"{float(value) * 100:g}%"
                if obs["metric"] == "fraction"
                else value + "%"
            )
            evidence = " · ".join(
                filter(None, [obs["benchmark"], label, config.get("harness"), effort])
            )
            source = obs["source_url"]
        else:
            evidence = LABELS[ref]
            source = LIST["sources"][ref]
        pool.append(
            dict(
                model_id=key,
                use=item["use"],
                monthly_cost=monthly,
                difference=delta,
                cache=plan["cache"],
                batch=plan["batch"],
                source=source,
                evidence=evidence,
                pricing_source=MODELS[key]["source"],
                qualified=key in verified,
                quality_tier=verified.get(key, {}).get("quality_tier", "unverified"),
            )
        )
    # Stable sorting uses the reviewed list order for exact cost ties.
    return sorted(pool, key=lambda r: r["monthly_cost"])[:3]


def compare(line: Line):
    """Price a single workload without requiring a current model or an AI key."""
    from app.logic.eligibility import assess, evidence_for, technical_reason
    from app.logic.pricing import cost
    from app.registry.loader import resolve

    current = resolve(line.model_id) if line.model_id else None
    prices = {}
    qualified = []
    for entry in LIST["tasks"][line.task]:
        key = entry["model_id"]
        m = MODELS[key]
        if technical_reason(m, line) or not fresh(m["verified_on"], 30):
            continue
        evidence = evidence_for(key, line)
        reason = assess(m, line, evidence)
        if reason == "Quality requirement not satisfied":
            continue
        if not reason:
            qualified.append(dict(model_id=key, quality_tier=evidence["tier"]))
        prices[key] = dict(cost=cost(m, line), cache=False, batch=False)
    return shortlist(line, prices, qualified, line.monthly_spend, current)

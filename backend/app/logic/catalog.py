"""Shared task placements for the calculator, rankings and reports."""

import json
from decimal import Decimal

from app.logic.eligibility import QUALITY, REQUIREMENT_ALIASES
from app.logic.scoring import ROOT, fresh
from app.registry.loader import MODELS

TASKS = json.loads((ROOT / "tiers.json").read_text())
OBS = {b["id"]: b for b in json.loads((ROOT / "benchmarks.json").read_text())}
LEVELS = ("basic", "adequate", "frontier")


def level(value: str) -> str:
    return QUALITY["requirements"][REQUIREMENT_ALIASES.get(value, value)]


def catalog(task: str) -> list[dict]:
    group = TASKS["extraction" if task == "classification/extraction" else task]
    rows = []
    for item in group["models"]:
        m = MODELS[item["model_id"]]
        b = OBS.get(item["observation"])
        if item["revision"] != m["revision"] or (item["observation"] and not b):
            continue
        if b and (
            b["model_id"] != m["id"]
            or b["revision"] != m["revision"]
            or not fresh(b["retrieved_on"], 90)
        ):
            continue
        config = b["configuration"] if b else {}
        label = "Provider docs"
        url = m.get("spec_source") or m["source"]
        if b:
            label = " · ".join(
                filter(None, [b["benchmark"], config.get("harness"), config.get("effort")])
            )
            url = b["source_url"]
        a, z = map(Decimal, (m.get("peak") or [m["input"], m["output"]])[:2])
        rows.append(
            dict(
                model_id=m["id"],
                provider=m["provider"],
                quality_tier=item["tier"],
                use=group["uses"][LEVELS.index(item["tier"])],
                trade_off=group["check"],
                configuration=config,
                source=url,
                evidence=label,
                benchmark_sources=[url],
                benchmark_reason=group["check"],
                pricing_source=m["source"],
                input_price=a,
                output_price=z,
                price_current=fresh(m["verified_on"], 30),
                example_cost=(a * group["input"] + z * group["output"]) / 100,
            )
        )
    rows.sort(key=lambda r: (LEVELS.index(r["quality_tier"]), r["example_cost"], r["model_id"]))
    for tier in LEVELS:
        for i, row in enumerate((r for r in rows if r["quality_tier"] == tier), 1):
            row["rank"] = i
    return rows

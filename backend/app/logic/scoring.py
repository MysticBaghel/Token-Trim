"""Offline scoring. The selected profile defines the comparison population."""

import json
from collections import defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "registry"
WEIGHTS = {
    "chat": {"preference": 60, "instructions": 40},
    "creative writing": {"writing": 70, "blind": 30},
    "code generation": {"execution": 50, "repository": 30, "debug": 20},
    "complex reasoning": {"hle": 45, "gpqa": 35, "livebench": 20},
    "mathematics": {"matharena": 50, "aime": 30, "advanced": 20},
    "summarisation": {"faithfulness": 50, "coverage": 30, "brevity": 20},
    "extraction": {"field_f1": 60, "exact": 25, "schema": 15},
    "classification": {"macro_f1": 70, "recall": 30},
    "RAG/Q&A": {"grounding": 45, "retrieval": 35, "citation": 20},
    "agentic/multi-step": {"tools": 40, "completion": 40, "recovery": 20},
    "classification/extraction": {"classification": 50, "extraction": 50},
}
THRESHOLDS = {"frontier": 90, "adequate": 60, "basic": 30}
# Frozen Terminal-Bench 4.1 max-effort rows, including non-registry reference systems.
COHORTS = {
    "Codex": [68.2, 62.1, 61.5, 60.9, 60.3, 53.3, 50.3, 38.5, 21.5, 17.6, 15.2],
    "Claude Code": [
        65.8,
        65.8,
        63.9,
        59.7,
        57.3,
        57,
        52.1,
        44.8,
        44.2,
        41.2,
        40,
        38.5,
        37.9,
        27.6,
        23.6,
        23,
        19.1,
        6.7,
    ],
}


def fresh(stamp, days, today=None):
    if not stamp:
        return False
    return 0 <= ((today or date.today()) - date.fromisoformat(stamp)).days <= days


def percentile(x, ref):
    if len(ref) < 5:
        raise ValueError("Insufficient reference population")
    return 100 * (sum(v < x for v in ref) + 0.5 * ref.count(x)) / len(ref)


def derive(rows, weights):
    components = {}
    for r in rows:
        if r["component"] in components:
            raise ValueError("Duplicate component")
        if r["metric"] == "rank":
            if not 1 <= r["raw_score"] <= r["population"]:
                raise ValueError("Invalid rank")
            value = 100 * (1 - (r["raw_score"] - 0.5) / r["population"])
        else:
            value = percentile(r["raw_score"], COHORTS[r["configuration"]["harness"]])
        components[r["component"]] = value
    coverage = sum(weights[k] for k in components)
    if not coverage or next(iter(weights)) not in components:
        return None
    score = round(sum(weights[k] * v for k, v in components.items()) / coverage, 4)
    independent = len({r["family"] for r in rows}) >= 2
    confidence = "high" if coverage >= 80 and independent else "medium" if coverage >= 60 else "low"
    tier = next(
        (
            k
            for k, v in THRESHOLDS.items()
            if score >= v
            and components[next(iter(weights))] >= v
            and (k != "frontier" or confidence == "high")
        ),
        "unsupported",
    )
    if confidence == "low":
        tier = "unverified"
    return dict(
        score=score,
        tier=tier,
        coverage=coverage,
        confidence=confidence,
        components=components,
        configuration=rows[0]["configuration"],
        revision=rows[0]["revision"],
        checked=min(r["retrieved_on"] for r in rows),
        sources=[r["source_url"] for r in rows],
        records=[r["id"] for r in rows],
        reason=f"{coverage}% coverage, {confidence} confidence. " + rows[0]["limitations"],
    )


def build():
    records = json.loads((ROOT / "benchmarks.json").read_text())
    models = {m["id"]: m for m in json.loads((ROOT / "models.json").read_text())["models"]}
    groups = defaultdict(list)
    seen = set()
    for r in records:
        mid = r["model_id"]
        if r["id"] in seen or not r["source_url"].startswith("https://"):
            raise ValueError(r["id"])
        seen.add(r["id"])
        if r["revision"] != models[mid]["revision"] or not r.get("component"):
            continue
        task = r["workloads"][0]
        h = r["configuration"]["harness"]
        if h != "Arena" and h not in COHORTS:
            continue
        groups[(mid, task, h)].append(r)
    result = {m: {} for m in models}
    profiles = {h: {} for h in COHORTS}
    for (mid, task, h), rows in groups.items():
        if any(r["configuration"] != rows[0]["configuration"] for r in rows):
            raise ValueError(mid)
        if h == "Arena":
            result[mid][task] = derive(rows, WEIGHTS[task])
        else:
            profiles[h][mid] = derive(rows, {"terminal": 100})
    return dict(
        version="2026-12-18.1",
        tasks=list(WEIGHTS),
        weights=WEIGHTS,
        thresholds=THRESHOLDS,
        tiers={"unverified": 0, "unsupported": 0, "basic": 1, "adequate": 2, "frontier": 3},
        requirements={
            "cheapest_that_works": "basic",
            "good_enough": "adequate",
            "must_stay_frontier": "frontier",
        },
        models=result,
        profiles=profiles,
    )

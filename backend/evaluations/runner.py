"""Offline evaluation of already collected paired responses. Never calls a provider."""

import argparse
import json
import random
from pathlib import Path

from app.logic.scoring import WEIGHTS
from evaluations.metrics import metrics, strata


def evaluate(rows, task, margin, critical=None, minimum=100, iterations=2000):
    if not rows or len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Need unique paired cases")
    if not 0 <= margin <= 1 or minimum < 2:
        raise ValueError("Invalid margin or minimum")
    groups = strata(rows, task)
    if task == "classification" and critical not in groups:
        raise ValueError("Supply a critical class present in gold labels")
    rng = random.Random(42)

    def pair(data):
        return [metrics(task, data, side, groups, critical) for side in ["current", "candidate"]]

    def score(m):
        return m["exact"] if len(m) == 1 else sum(v * WEIGHTS[task][k] / 100 for k, v in m.items())

    a, b = pair(rows)
    deltas = []
    for _ in range(iterations):
        x, y = pair([item for g in groups.values() for item in rng.choices(g, k=len(g))])
        deltas.append(score(y) - score(x))
    lower = sorted(deltas)[int(0.05 * iterations)]
    gates = all(r.get("critical_pass") is True for r in rows)
    enough = len(rows) >= minimum and min(map(len, groups.values())) >= 2
    valid = enough and gates and lower >= -margin
    result = dict(
        task=task,
        n=len(rows),
        current=a,
        candidate=b,
        delta=score(b) - score(a),
        lower_95=lower,
        margin=margin,
        critical_checks=gates,
        sufficient_sample=enough,
        passes=valid,
    )
    if all("current_usd" in r and "candidate_usd" in r for r in rows):
        result["sample_savings_usd"] = sum(r["current_usd"] - r["candidate_usd"] for r in rows)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    parser.add_argument("--task", choices=WEIGHTS, required=True)
    parser.add_argument("--critical")
    parser.add_argument("--margin", required=True, type=float)
    parser.add_argument("--minimum", type=int, default=100)
    args = parser.parse_args()
    data = [json.loads(s) for s in args.path.read_text().splitlines() if s.strip()]
    print(json.dumps(evaluate(data, args.task, args.margin, args.critical, args.minimum), indent=2))

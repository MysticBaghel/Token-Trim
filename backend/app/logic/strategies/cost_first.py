"""Default cost-first calculation strategy.

This is the place to edit the recommendation algorithm: candidate selection,
routing, cache/batch stacking, tie-breaking and the shape of the result. Shared
token-cost formulas live in ``app.logic.pricing``; quality gates live in
``app.logic.eligibility``.
"""

from decimal import Decimal as D

from app.logic.eligibility import QUALITY, check_eligibility, get_quality
from app.logic.pricing import COMMITMENT_DISCOUNT, cost, fits, rank, scenarios_for
from app.logic.ranking import rank_map
from app.logic.registry import register
from app.registry.loader import MODELS, REGISTRY, resolve
from app.schemas.workload import Line, Workload

ENGINE_NAME = "cost_first"


def quality_info(model_id, task):
    evidence = get_quality(model_id, task) or {}
    return {
        "quality_tier": evidence.get("tier", "unverified"),
        "benchmark_score": evidence.get("score"),
        "quality_reason": evidence.get("reason", "No task-specific evidence."),
        "benchmark_sources": evidence.get("sources", []),
    }


def trade_off(current_id, model_id, task):
    old = get_quality(current_id, task)
    new = get_quality(model_id, task)
    if not old or not new:
        return "No comparable benchmark evidence. Test on your own prompts."
    gap = round(new["score"] - old["score"], 2)
    return f"{gap:+} benchmark points versus the current model. Test before migrating."


def percentage(savings, baseline):
    return round(savings / baseline * 100, 2) if baseline else D(0)


def explain(best, savings, status):
    if status == "no_quality_evidence":
        return (
            "Keep the current setup until you validate an alternative. Cheaper models exist "
            "but are not verified for this task. Test them on your own prompts."
        )
    if status == "already_optimal":
        return "Keep the current setup. No supported option is cheaper with the supplied settings."
    steps = []
    names = ", ".join(part["id"] for part in best["models"])
    if best["kind"] == "replacement":
        steps.append(f"switch to {names}")
    if best["kind"] == "routing":
        steps.append(f"split traffic between {names}")
    if best["cache"]:
        steps.append("use prompt caching")
    if best["batch"]:
        steps.append("send eligible requests through the batch API")
    text = ", ".join(steps[:-1]) + " and " + steps[-1] if len(steps) > 1 else steps[0]
    return f"{text[:1].upper()}{text[1:]} to save about ${savings:,.2f} per month."


def optimize_line(line: Line):
    current_id = resolve(line.model_id)
    current = MODELS[current_id]
    if not fits(current, line):
        raise ValueError("Workload exceeds supported context or pricing range")
    validated = {resolve(i) for i in line.validated_alternatives}
    validated_easy = {resolve(i) for i in line.validated_easy_models}
    requirement = line.quality

    # A replacement needs benchmark evidence, or the user's own validation.
    candidates = {}
    rejected = {}
    for model_id, m in MODELS.items():
        if model_id == current_id:
            continue
        ok, reason = check_eligibility(m, line, requirement)
        limits_known = m["context"] is not None and m["max_output"] is not None
        if ok:
            candidates[model_id] = "benchmark evidence"
        elif model_id in validated and limits_known and fits(m, line):
            candidates[model_id] = "user-validated for workload"
        else:
            rejected[model_id] = reason

    scenarios = scenarios_for([(current, D(1))], "unchanged", line)
    alternatives = []
    for model_id, basis in candidates.items():
        options = scenarios_for([(MODELS[model_id], D(1))], "replacement", line)
        scenarios += options
        best_option = min(options, key=rank)
        alternatives.append(
            {
                "model_id": model_id,
                "standard_cost": cost(MODELS[model_id], line),
                "optimized_cost": best_option["cost"],
                "quality_basis": basis,
                **quality_info(model_id, line.task),
                "trade_off": trade_off(current_id, model_id, line.task),
                "pricing_source": MODELS[model_id]["source"],
            }
        )

    # Routing: only when the user says what share of traffic is easy.
    if line.easy_share:
        easy_ids = set(validated_easy)
        # Easy requests need basic evidence. Frontier workloads are never auto-routed.
        if requirement not in ("frontier", "must_stay_frontier"):
            easy_ids |= {i for i, m in MODELS.items() if check_eligibility(m, line, "basic")[0]}
        for model_id in sorted(easy_ids - {current_id}):
            m = MODELS[model_id]
            if fits(m, line) and m["context"] and m["max_output"]:
                parts = [(current, 1 - line.easy_share), (m, line.easy_share)]
                scenarios += scenarios_for(parts, "routing", line)

    baseline = cost(current, line, line.currently_cached, line.currently_batched)
    best = min(scenarios, key=rank)
    savings = baseline - best["cost"]
    alternatives.sort(key=lambda a: (a["optimized_cost"], a["model_id"]))
    ranking = rank_map(line.task)
    for a in alternatives:
        a["cheaper_than_current"] = a["optimized_cost"] < baseline
        ranked = ranking.get(a["model_id"], {})
        a["value_score"] = ranked.get("value_score")
        a["value_rank"] = ranked.get("rank")
        a["performance_rank"] = ranked.get("performance_rank")
        a["cost_rank"] = ranked.get("cost_rank")
    eligible_ranked = sorted(
        (a for a in alternatives if a["value_score"] is not None),
        key=lambda a: (a["value_rank"], a["model_id"]),
    )
    for position, alternative in enumerate(eligible_ranked, start=1):
        alternative["eligible_value_rank"] = position
    best_value = (
        eligible_ranked[0]
        if eligible_ranked and eligible_ranked[0]["optimized_cost"] < baseline
        else None
    )

    used = {current_id} | {part["id"] for part in best["models"]}
    unverified_options = []
    for model_id, reason in rejected.items():
        if reason not in ("Task quality not verified", "Missing benchmark evidence"):
            continue
        m = MODELS[model_id]
        if model_id in used or m["context"] is None or m["max_output"] is None or not fits(m, line):
            continue
        standard_cost = cost(m, line)
        if standard_cost < baseline:
            unverified_options.append(
                {
                    "model_id": model_id,
                    "standard_cost": standard_cost,
                    "pricing_source": m["source"],
                }
            )
    unverified_options.sort(key=lambda a: (a["standard_cost"], a["model_id"]))
    status = (
        "savings_found"
        if savings > 0
        else "no_quality_evidence"
        if unverified_options
        else "already_optimal"
    )
    return {
        "model_id": current_id,
        "task": line.task,
        "quality_requirement": requirement,
        "current_model": {**quality_info(current_id, line.task)},
        "recommended_models": [part["id"] for part in best["models"]],
        "status": status,
        "recommendation": explain(best, savings, status),
        "baseline": baseline,
        "optimized": best["cost"],
        "monthly_savings": savings,
        "annual_savings": savings * 12,
        "savings_percentage": percentage(savings, baseline),
        "scenario": best,
        "alternatives": alternatives[:3],
        "best_value": (
            {
                key: best_value[key]
                for key in (
                    "model_id",
                    "optimized_cost",
                    "quality_tier",
                    "benchmark_score",
                    "value_score",
                    "value_rank",
                    "eligible_value_rank",
                    "trade_off",
                )
            }
            if best_value
            else None
        ),
        "unverified_options": unverified_options[:3],
        "rejected_models": rejected,
        "hypothetical_commitment_cost": best["cost"] * (1 - COMMITMENT_DISCOUNT),
        "hypothetical_commitment_savings": best["cost"] * COMMITMENT_DISCOUNT,
        "pricing_sources": sorted({MODELS[i]["source"] for i in used}),
    }


def summarize(workload, calculate, engine):
    lines = [calculate(line) for line in workload.lines]
    keys = (
        "baseline",
        "optimized",
        "monthly_savings",
        "annual_savings",
        "hypothetical_commitment_cost",
        "hypothetical_commitment_savings",
    )
    totals = {k: sum((line[k] for line in lines), D(0)) for k in keys}
    levers = ("replacement", "routing", "caching", "batch")
    return {
        "registry_version": REGISTRY["version"],
        "quality_registry_version": QUALITY["version"],
        "currency": "USD",
        "logic_engine": engine,
        "lines": lines,
        **totals,
        "savings_percentage": percentage(totals["monthly_savings"], totals["baseline"]),
        "savings_by_lever": {
            k: sum((line["scenario"]["waterfall"][k] for line in lines), D(0)) for k in levers
        },
        "assumptions": [
            "Baseline is standard pricing unless you say you already cache or batch.",
            "Replacement models are assumed to use the same token counts.",
            "Cache hit share is your estimate; storage fees are not modeled.",
            "Cache and batch combine only where batch cache prices are published.",
            "DeepSeek defaults to peak pricing.",
            "Routing uses your easy_share; quality on easy requests is not guaranteed.",
            "The 20% commitment discount is hypothetical and not part of optimized cost.",
            "Token costs only: no tools, taxes or regional uplifts.",
        ],
    }


def optimize(workload: Workload):
    return summarize(workload, optimize_line, ENGINE_NAME)


@register(ENGINE_NAME)
class CostFirstEngine:
    """Cheapest eligible setup wins; ties go to fewer changes."""

    name = ENGINE_NAME
    label = "Cost-first optimizer"

    def optimize_line(self, line: Line) -> dict:
        return optimize_line(line)

    def optimize(self, workload: Workload) -> dict:
        return optimize(workload)

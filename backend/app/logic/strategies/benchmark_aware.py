"""Price technically feasible scenarios, then rank compatible configurations."""

from decimal import Decimal as D

from app.logic.eligibility import QUALITY, assess, evidence_for, technical_reason
from app.logic.pricing import COMMITMENT_DISCOUNT, cost, rank, scenarios_for
from app.logic.ranking import choices
from app.logic.registry import register
from app.logic.scoring import fresh
from app.logic.strategies.cost_first import percentage, summarize
from app.registry.loader import MODELS, resolve
from app.schemas.workload import Line, Workload


def option(m, e, scenario, basis):
    score = e.get("score")
    return dict(
        model_id=m["id"],
        optimized_cost=scenario["cost"],
        quality_basis=basis,
        quality_tier=e.get("tier", "unverified"),
        benchmark_score=score,
        confidence=e.get("confidence", "unverified"),
        coverage=e.get("coverage", 0),
        configuration=e.get("configuration"),
        benchmark_sources=e.get("sources", []),
        trade_off=e.get("reason", "User attestation only. No comparable score."),
        pricing_source=m["source"],
        cache=scenario["cache"],
        batch=scenario["batch"],
        quality_reason=e.get("reason", basis),
        value_score=None,
        value_rank=None,
    )


def calculate(line: Line) -> dict:
    from app.logic.shortlist import shortlist

    priced = {}
    mid = resolve(line.model_id)
    current = MODELS[mid]
    line = line.model_copy(update={"usage": {resolve(k): v for k, v in line.usage.items()}})
    if line.harness != "general" and line.task != "code generation":
        raise ValueError("Terminal harnesses require code generation")
    reason = technical_reason(current, line)
    if reason and not reason.startswith("Unverified capability"):
        raise ValueError(reason)
    warnings = [reason] if reason else []
    validated = {resolve(k) for k in line.validated_alternatives}
    easy = {resolve(k) for k in line.validated_easy_models}
    baseline = cost(current, line, line.currently_cached, line.currently_batched)
    tolerance = line.quality_tolerance
    if tolerance is None:
        tolerance = D(0 if line.quality in ("frontier", "must_stay_frontier") else 5)
    options = []
    rejected = {}
    unverified = []
    plans = scenarios_for([(current, D(1))], "unchanged", line)
    original = next(p for p in plans if not p["changes"])
    old = evidence_for(mid, line) or {}
    if not fresh(current.get("verified_on"), 30):
        warnings.append("Baseline price is stale. Refresh the registry before switching.")
    if line.currently_batched and not current.get("batch"):
        warnings.append("Current batch rate unavailable.")
    if line.currently_cached and not current.get("cache"):
        warnings.append("Current cache rate unavailable.")
    stale = any(w != reason for w in warnings)
    for k, m in MODELS.items():
        bad = technical_reason(m, line)
        if bad:
            rejected[k] = bad
            continue
        if not fresh(m.get("verified_on"), 30):
            rejected[k] = "Stale or missing price"
            continue
        e = evidence_for(k, line) or {}
        why = assess(m, line, e)
        attested = k in validated
        cap = m.get("capabilities", {})
        if line.reasoning == "off" and cap.get("non_reasoning") is False:
            rejected[k] = "Unsupported reasoning mode"
            continue
        if line.easy_share and k != mid and k in easy:
            plans.extend(
                scenarios_for(
                    [(current, 1 - line.easy_share), (m, line.easy_share)], "routing", line
                )
            )
        cases = scenarios_for([(m, D(1))], "unchanged" if k == mid else "replacement", line)
        case = min(cases, key=rank)
        if why != "Quality requirement not satisfied" or attested:
            priced[k] = case
        if why and not attested:
            rejected[k] = why
            if k != mid and why != "Quality requirement not satisfied" and case["cost"] < baseline:
                unverified.append(
                    dict(
                        model_id=k,
                        standard_cost=cost(m, line),
                        optimized_cost=case["cost"],
                        reason=why,
                        pricing_source=m["source"],
                    )
                )
            continue
        if k != mid:
            plans.extend(cases)
        row = option(
            m,
            {} if why else e,
            case,
            "user-validated for workload" if why else "benchmark evidence",
        )
        row.update(standard_cost=cost(m, line), cheaper_than_current=case["cost"] < baseline)
        if old.get("score") is not None and not assess(current, line, old) and not why:
            row["trade_off"] += f" {e['score'] - old['score']:+.2f} percentile points vs current."
        options.append(row)
    options.sort(key=lambda r: (r["optimized_cost"], r["model_id"]))
    unverified.sort(key=lambda r: (r["optimized_cost"], r["model_id"]))
    picks = choices(options if not stale and line.monthly_requests else [], tolerance)
    quality_by_id = {r["model_id"]: r["benchmark_score"] or 0 for r in options}

    def plan_order(plan):
        model = plan["models"][0]["id"]
        return (plan["cost"], plan["changes"], -quality_by_id.get(model, 0), model)

    best = original if stale or not line.monthly_requests else min(plans, key=plan_order)
    saved = baseline - best["cost"]
    if saved <= 0:
        best = original
        saved = D(0)
    used = {mid} | {p["id"] for p in best["models"]}
    status = "already_optimal"
    message = "Keep the current setup. No verified saving in the evaluated scenarios."
    if not line.monthly_requests:
        message = "Keep the current setup. Zero requests entered."
    elif saved > 0:
        status = "savings_found"
        actions = []
        if best["kind"] == "replacement":
            actions.append("switch to " + best["models"][0]["id"])
        if best["kind"] == "routing":
            part = best["models"][1]
            actions.append(
                f"route {part['share']:.1%} to {part['id']} (user-validated easy traffic)"
            )
        for flag, existing in [("cache", line.currently_cached), ("batch", line.currently_batched)]:
            if best[flag] != existing:
                actions.append(("enable " if best[flag] else "disable ") + flag)
        message = f"Estimated saving of ${saved:,.2f}/month if you " + ", ".join(actions) + "."
    elif (
        unverified
        or stale
        or any(v != "Quality requirement not satisfied" for v in rejected.values())
    ):
        status = "no_quality_evidence"
        message = "Keep the current setup. " + (
            "Cheaper models exist but need validation."
            if unverified
            else "Incomplete evidence. Review before switching."
        )
    if not options and line.monthly_requests:
        warnings.append("No verified replacement. Same-model savings can still apply.")
    alternatives = [r for r in options if r["model_id"] != mid]
    comparison = line.monthly_spend if line.monthly_spend is not None else baseline
    return dict(
        comparison_spend=comparison,
        model_id=mid,
        task=line.task,
        quality_requirement=line.quality,
        shortlist=[]
        if stale or not line.monthly_requests
        else shortlist(line, priced, options, comparison, mid),
        current_model=old,
        recommended_models=[p["id"] for p in best["models"]],
        status=status,
        recommendation=message,
        baseline=baseline,
        optimized=best["cost"],
        monthly_savings=saved,
        annual_savings=saved * 12,
        savings_percentage=percentage(saved, baseline),
        scenario=best,
        alternatives=alternatives[:3],
        recommendations=picks,
        best_value=picks["best_value"],
        quality_tolerance=tolerance,
        unverified_options=unverified,
        rejected_models=rejected,
        warnings=warnings,
        savings_basis="estimated",
        hypothetical_commitment_cost=best["cost"] * (1 - COMMITMENT_DISCOUNT),
        hypothetical_commitment_savings=best["cost"] * COMMITMENT_DISCOUNT,
        pricing_sources=sorted({MODELS[k]["source"] for k in used}),
    )


@register("benchmark_aware")
class BenchmarkAware:
    name = "benchmark_aware"
    label = "Workload and evidence"
    optimize_line = staticmethod(calculate)

    def optimize(self, workload: Workload) -> dict:
        result = summarize(workload, calculate, self.name)
        result["scoring_version"] = QUALITY["version"]
        result["assumptions"] = [
            "Estimated USD. Headline uses the cheapest feasible plan"
            " including staying put. Cards compare individual models.",
            "Equal token counts unless overridden. Enter extra billed"
            " reasoning separately only if excluded from output.",
            "Select the displayed effort and agent configuration. Public"
            " results do not establish equivalence.",
            "Peak traffic defaults to 100%. Prefix hits are estimates. Batch"
            " rates replace standard rates for eligible requests.",
            "Routing requires explicitly validated easy traffic. Fallback"
            " calls are additional. Retries repeat the full request.",
            "Storage, tools and router fees default to zero. Excludes tax,"
            " regional pricing and migrations.",
            "Order: model or route, caching, then batch. Hypothetical 20% commitment is separate.",
        ]
        return result

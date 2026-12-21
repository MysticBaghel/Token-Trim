"""Build the cheapest complete plan once. Never sum independent discounts."""

from decimal import Decimal as D

from app.logic.catalog import LEVELS, catalog, level
from app.logic.eligibility import technical_reason
from app.logic.pricing import COMMITMENT_DISCOUNT, cost, rank, scenarios_for
from app.logic.scoring import fresh
from app.logic.strategies.cost_first import percentage, summarize
from app.registry.loader import MODELS, resolve
from app.schemas.workload import Line, Workload

CENT = D("0.01")


def block(line: Line, row: dict) -> str | None:
    model = MODELS[row["model_id"]]
    if not row["price_current"]:
        return "Refresh pricing"
    if LEVELS.index(row["quality_tier"]) < LEVELS.index(level(line.quality)):
        return "Below requested tier"
    config = row["configuration"]
    if line.harness != "general" and config.get("harness") != line.harness:
        return "Different agent configuration"
    effort = config.get("effort")
    if line.reasoning not in ("auto", effort):
        if line.reasoning == "off" and model.get("capabilities", {}).get("non_reasoning"):
            pass
        elif not (line.reasoning == "on" and effort):
            return "No matching reasoning setting"
    return technical_reason(model, line)


def comparison_price(model, line):
    standard = cost(model, line, measured=True)
    if line.currently_cached and line.cache_hit_share and line.repeated_prefix_share:
        cached = cost(model, line, cache=True, measured=True)
        return cached, cached != standard
    return standard, False


def options(line: Line, baseline: D, advanced: bool):
    """Apply the requested floor, keeping the selected group first for the simple view."""
    rows = []
    rejected = {}
    tested = {resolve(k) for k in line.validated_alternatives}
    for row in catalog(line.task):
        key = row["model_id"]
        if key == line.model_id:
            continue
        why = block(line, row)
        if why:
            rejected[key] = why
            continue
        model = MODELS[key]
        plan = (
            min(scenarios_for([(model, D(1))], "replacement", line), key=rank) if advanced else None
        )
        if plan:
            amount, cached = plan["cost"], plan["cache"]
        else:
            amount, cached = comparison_price(model, line)
        amount = amount.quantize(CENT)
        rows.append(
            dict(
                **row,
                monthly_cost=amount,
                difference=baseline.quantize(CENT) - amount,
                qualified=key in tested,
                cache=cached,
                batch=bool(plan and plan["batch"]),
                plan=plan,
            )
        )
    rows.sort(key=lambda r: (r["monthly_cost"], r["model_id"]))
    return rows, rejected


def compare(line: Line) -> dict:
    if not line.monthly_requests or not (line.input_tokens or line.output_tokens):
        raise ValueError("Enter positive traffic and at least one token per request.")
    if line.harness != "general" and line.task != "code generation":
        raise ValueError("Terminal harnesses require code generation.")
    if line.measured:
        usage = line.measured
        requests = line.monthly_requests
        inputs = usage.hits + usage.misses
        if line.usage or line.reasoning_tokens:
            raise ValueError("Use raw measured totals without additional token adjustments.")
        for total, average in [(inputs, line.input_tokens), (usage.output, line.output_tokens)]:
            if (2 * total + requests) // (2 * requests) != average:
                raise ValueError("Imported token totals do not match the request averages.")
        line = line.model_copy(
            update={
                "currently_cached": bool(usage.hits),
                "repeated_prefix_share": D(1),
                "cache_hit_share": D(usage.hits) / inputs if inputs else D(0),
            }
        )
    bill = line.monthly_spend
    listed = None
    if line.model_id:
        line = line.model_copy(update={"model_id": resolve(line.model_id)})
        current = MODELS[line.model_id]
        reason = technical_reason(current, line)
        if reason:
            raise ValueError(reason)
        if not fresh(current["verified_on"], 30) and bill is None:
            raise ValueError("Current price needs review. Enter your actual monthly bill.")
        listed = comparison_price(current, line)[0].quantize(CENT)
    if bill is None:
        bill = listed
    if bill is None:
        raise ValueError("Enter a monthly bill or choose a current model.")
    rows, rejected = options(line, bill, False)
    for row in rows:
        row.pop("plan")
    tier = level(line.quality)
    group = [r for r in rows if r["quality_tier"] == tier]
    cheaper = [r for r in group if r["difference"] > 0]
    return dict(
        baseline=bill,
        baseline_source="reported" if line.monthly_spend is not None else "estimated",
        list_cost=listed,
        quality=tier,
        status="savings_found" if cheaper else "already_optimised" if group else "no_match",
        shortlist=cheaper,
        alternatives=group,
        rejected_models=rejected,
        annual_savings=12 * cheaper[0]["difference"] if cheaper else D(0),
    )


def calculate(line: Line) -> dict:
    current = MODELS[resolve(line.model_id)]
    key = current["id"]
    line = line.model_copy(
        update={"model_id": key, "usage": {resolve(k): v for k, v in line.usage.items()}}
    )
    if line.harness != "general" and line.task != "code generation":
        raise ValueError("Terminal harnesses require code generation.")
    why = technical_reason(current, line)
    if why:
        raise ValueError(why)
    if line.monthly_requests and not (line.input_tokens or line.output_tokens):
        raise ValueError("Enter at least one token per request.")
    if not fresh(current["verified_on"], 30):
        raise ValueError("Refresh the baseline rate before running a full audit.")
    if (line.currently_cached and not current.get("cache")) or (
        line.currently_batched and not current.get("batch")
    ):
        raise ValueError("No published rate for the current cache or batch setting.")
    baseline = cost(current, line, line.currently_cached, line.currently_batched)
    plans = scenarios_for([(current, D(1))], "unchanged", line)
    rows, rejected = options(line, baseline, True)
    for row in rows:
        plans.append(row.pop("plan"))
    warnings = []
    if line.easy_share:
        easy = {resolve(k) for k in line.validated_easy_models}
        if not easy:
            warnings.append("Select a tested easy model to estimate routing.")
        for other in sorted(easy - {key}):
            m = MODELS[other]
            if technical_reason(m, line) or not fresh(m["verified_on"], 30):
                rejected[other] = "Routing blocked by limits or price date"
                continue
            if line.reasoning == "off" and m.get("capabilities", {}).get("non_reasoning") is False:
                continue
            plans.extend(
                scenarios_for(
                    [(current, 1 - line.easy_share), (m, line.easy_share)], "routing", line
                )
            )
    best = min(plans, key=rank)
    if best["cost"].quantize(CENT) >= baseline.quantize(CENT):
        best = next(p for p in plans if p["changes"] == 0)
    amount = best["cost"]
    saved = baseline - amount
    changes = []
    if best["kind"] == "replacement":
        changes.append("test " + best["models"][0]["id"] + " on representative prompts")
    if best["kind"] == "routing":
        changes.append(f"route {line.easy_share:.0%} to {best['models'][1]['id']}")
    for feature, old in [("cache", line.currently_cached), ("batch", line.currently_batched)]:
        if best[feature] != old:
            changes.append(("enable " if best[feature] else "disable ") + feature)
    message = (
        "To save an estimated $" + f"{saved:,.2f} per month, " + ", ".join(changes) + "."
        if saved
        else "Keep the current setup. No lower cost among the plans evaluated."
    )
    comparison = line.monthly_spend if line.monthly_spend is not None else baseline
    if comparison != baseline:
        warnings.append(
            "Cards compare with your bill. The audit uses published rates for both sides."
        )
    for row in rows:
        row["difference"] = comparison.quantize(CENT) - row["monthly_cost"]
    return dict(
        model_id=key,
        task=line.task,
        baseline=baseline,
        comparison_spend=comparison,
        optimized=amount,
        monthly_savings=saved,
        annual_savings=12 * saved,
        savings_percentage=percentage(saved, baseline),
        scenario=best,
        quality_requirement=level(line.quality),
        recommendation=message,
        alternatives=rows[:3],
        shortlist=[r for r in rows if r["difference"] > 0][:3],
        pricing_sources=sorted(
            {current["source"]} | {MODELS[p["id"]]["source"] for p in best["models"]}
        ),
        warnings=warnings,
        rejected_models=rejected,
        unverified_options=[],
        status="savings_found" if saved else "keep_current",
        savings_basis="estimated",
        hypothetical_commitment_cost=amount * (1 - COMMITMENT_DISCOUNT),
        hypothetical_commitment_savings=amount * COMMITMENT_DISCOUNT,
    )


def optimize(workload: Workload) -> dict:
    result = summarize(workload, calculate, "task_tiers")
    result["assumptions"] = [
        "Test before migrating. Both sides use list rates.",
        "One switch or tested easy route, then caching and batch.",
        "Peak pricing. Equal tokens by default. The 20% commitment is separate.",
    ]
    return result


def comparison_report(workload: Workload, selected: str) -> dict:
    """Reprice the chosen alternative. Never accept client-calculated savings."""
    from app.registry.loader import REGISTRY

    if len(workload.lines) != 1:
        raise ValueError("Choose one workload for a single comparison.")
    line = workload.lines[0]
    data = compare(line)
    choice = next((r for r in data["shortlist"] if r["model_id"] == selected), None)
    if selected and not choice:
        raise ValueError("This option is no longer cheaper. Compare again.")
    if not selected and data["shortlist"]:
        raise ValueError("Select a model for the report.")
    saved = choice["difference"] if choice else D(0)
    totals = dict(baseline=data["baseline"], optimized=data["baseline"] - saved)
    message = (
        f"Test {selected} for {data['quality']} work. Check quality before switching."
        if choice
        else "Already optimised among the alternatives checked in this tier."
        if data["status"] == "already_optimised"
        else "No comparable models were available in this tier."
    )
    if line.currently_cached or (line.measured and line.measured.hits):
        message += " Estimates assume similar cache reuse where pricing is available."
    return dict(
        **totals,
        registry_version=REGISTRY["version"],
        monthly_savings=saved,
        annual_savings=saved * 12,
        lines=[
            dict(
                **totals,
                model_id=line.model_id or "Current bill",
                task=line.task,
                recommendation=message,
            )
        ],
    )

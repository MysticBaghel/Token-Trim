import json
from pathlib import Path

QUALITY_PATH = Path(__file__).resolve().parents[1] / "registry" / "quality.json"

with QUALITY_PATH.open(encoding="utf-8") as file:
    QUALITY = json.load(file)

# Short names used by the API schema.
REQUIREMENT_ALIASES = {
    "frontier": "must_stay_frontier",
    "adequate": "good_enough",
    "basic": "cheapest_that_works",
}


def get_quality(model_id: str, task: str) -> dict | None:
    return QUALITY["models"].get(model_id, {}).get(task)


def check_eligibility(model: dict, line, requirement: str = "good_enough") -> tuple[bool, str]:
    requirement = REQUIREMENT_ALIASES.get(requirement, requirement)
    if requirement not in QUALITY["requirements"]:
        return False, "Unknown quality requirement"
    if model["context"] is None:
        return False, "Context limit not verified"
    if model["max_output"] is None:
        return False, "Output limit not verified"
    if line.input_tokens + line.output_tokens > model["context"]:
        return False, "Context window exceeded"
    if line.output_tokens > model["max_output"]:
        return False, "Output token limit exceeded"
    cap = model.get("pricing_input_cap")
    if cap is not None and line.input_tokens > cap:
        return False, "Pricing range exceeded"

    evidence = get_quality(model["id"], line.task)
    if not evidence:
        return False, "Task quality not verified"
    if not evidence.get("sources"):
        return False, "Missing benchmark evidence"

    required = QUALITY["requirements"][requirement]
    if QUALITY["tiers"].get(evidence.get("tier"), 0) < QUALITY["tiers"][required]:
        return False, "Quality requirement not satisfied"
    return True, f"Meets {required} quality requirement"


def evidence_for(mid, line):
    if line.task == "code generation" and line.harness != "general":
        return QUALITY["profiles"][line.harness].get(mid)
    return get_quality(mid, line.task)


def technical_reason(m, line):
    from app.logic.pricing import tokens

    sized = tokens(m, line)
    if not m["context"] or not m["max_output"]:
        return "Unverified token limits"
    if sized.input_tokens + sized.output_tokens > m["context"]:
        return "Context window exceeded"
    if sized.output_tokens > m["max_output"]:
        return "Output token limit exceeded"
    if m.get("pricing_input_cap") and sized.input_tokens > m["pricing_input_cap"]:
        return "Pricing range exceeded"
    for cap in line.required_capabilities:
        support = bool(m.get("batch")) if cap == "batch" else m.get("capabilities", {}).get(cap)
        if support is False:
            return "Unsupported capability: " + cap
        if support is None:
            return "Unverified capability: " + cap
    return None


def assess(m, line, e):
    from app.logic.scoring import fresh

    if not e:
        return "Task quality not verified"
    if not e.get("sources"):
        return "Missing benchmark evidence"
    if "checked" in e and not fresh(e["checked"], 90):
        return "Stale benchmark"
    if e.get("revision") != m.get("revision"):
        return "Revision mismatch"
    effort = e.get("configuration", {}).get("effort")
    if line.reasoning not in ("auto", effort) and not (
        line.reasoning == "on" and effort and effort != "none"
    ):
        return "Reasoning configuration unverified"
    if e["tier"] == "unverified" or e.get("confidence") == "low":
        return "Insufficient coverage"
    required = QUALITY["requirements"][REQUIREMENT_ALIASES.get(line.quality, line.quality)]
    if QUALITY["tiers"][e["tier"]] < QUALITY["tiers"][required]:
        return "Quality requirement not satisfied"
    return None

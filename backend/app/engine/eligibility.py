
import json
from pathlib import Path

QUALITY_PATH = (
    Path(__file__).resolve().parents[1]
    / "registry"
    / "quality.json"
)

with QUALITY_PATH.open(encoding="utf-8") as file:
    QUALITY = json.load(file)


def get_quality(model_id: str, task: str) -> dict | None:
    model = QUALITY["models"].get(model_id, {})
    return model.get(task)


def check_eligibility(
    model: dict,
    line,
    requirement: str = "good_enough",
) -> tuple[bool, str]:

    if requirement not in QUALITY["requirements"]:
        return False, "Unknown quality requirement"

    if model["context"] is None:
        return False, "Context limit not verified"

    if model["max_output"] is None:
        return False, "Output limit not verified"

    total_tokens = line.input_tokens + line.output_tokens

    if total_tokens > model["context"]:
        return False, "Context window exceeded"

    if line.output_tokens > model["max_output"]:
        return False, "Output token limit exceeded"

    pricing_cap = model.get("pricing_input_cap")

    if pricing_cap is not None:
        if line.input_tokens > pricing_cap:
            return False, "Pricing range exceeded"

    evidence = get_quality(model["id"], line.task)

    if not evidence:
        return False, "Task quality not verified"

    if not evidence.get("sources"):
        return False, "Missing benchmark evidence"

    actual_tier = evidence.get("tier")
    required_tier = QUALITY["requirements"][requirement]

    actual_score = QUALITY["tiers"].get(actual_tier, 0)
    required_score = QUALITY["tiers"][required_tier]

    if actual_score < required_score:
        return False, "Quality requirement not satisfied"

    return True, f"Meets {required_tier} quality requirement"

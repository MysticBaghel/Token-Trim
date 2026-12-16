import json
from pathlib import Path

QUALITY_PATH = Path(__file__).resolve().parents[1] / 'registry' / 'quality.json'

with QUALITY_PATH.open(encoding='utf-8') as file:
    QUALITY = json.load(file)

# Short names used by the API schema.
REQUIREMENT_ALIASES = {
    'frontier': 'must_stay_frontier',
    'adequate': 'good_enough',
    'basic': 'cheapest_that_works',
}


def get_quality(model_id: str, task: str) -> dict | None:
    return QUALITY['models'].get(model_id, {}).get(task)


def check_eligibility(model: dict, line, requirement: str = 'good_enough') -> tuple[bool, str]:
    requirement = REQUIREMENT_ALIASES.get(requirement, requirement)
    if requirement not in QUALITY['requirements']:
        return False, 'Unknown quality requirement'
    if model['context'] is None:
        return False, 'Context limit not verified'
    if model['max_output'] is None:
        return False, 'Output limit not verified'
    if line.input_tokens + line.output_tokens > model['context']:
        return False, 'Context window exceeded'
    if line.output_tokens > model['max_output']:
        return False, 'Output token limit exceeded'
    cap = model.get('pricing_input_cap')
    if cap is not None and line.input_tokens > cap:
        return False, 'Pricing range exceeded'

    evidence = get_quality(model['id'], line.task)
    if not evidence:
        return False, 'Task quality not verified'
    if not evidence.get('sources'):
        return False, 'Missing benchmark evidence'

    required = QUALITY['requirements'][requirement]
    if QUALITY['tiers'].get(evidence.get('tier'), 0) < QUALITY['tiers'][required]:
        return False, 'Quality requirement not satisfied'
    return True, f'Meets {required} quality requirement'

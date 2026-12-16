import json
from pathlib import Path

REGISTRY = json.loads(Path(__file__).with_name('models.json').read_text(encoding='utf-8'))
MODELS = {m['id']: m for m in REGISTRY['models']}
# Old display-name ids keep working.
ALIASES = {old: m['id'] for m in REGISTRY['models'] for old in m.get('aliases', [])}


def resolve(model_id: str) -> str:
    """Return the registry id for an id or alias, or raise ValueError."""
    model_id = ALIASES.get(model_id, model_id)
    if model_id not in MODELS:
        raise ValueError('Unknown model: ' + model_id)
    return model_id

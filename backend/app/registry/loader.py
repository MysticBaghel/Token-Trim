import json
from pathlib import Path
REGISTRY = json.loads(Path(__file__).with_name('models.json').read_text())
MODELS = {m['id']: m for m in REGISTRY['models']}

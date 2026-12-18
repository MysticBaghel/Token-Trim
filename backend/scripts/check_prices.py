"""Cross-check the independent LiteLLM catalog. Keep provider rates authoritative."""

import json
import sys
from decimal import Decimal
from pathlib import Path

from app.registry.loader import MODELS

catalog = json.loads(Path(sys.argv[1]).read_text(), parse_float=Decimal)
for m in MODELS.values():
    row = next(catalog[k] for k in [m["id"], "gemini/" + m["api_id"], m["api_id"]] if k in catalog)
    expected = (m.get("peak") or [m["input"], m["output"]])[:2]
    actual = [row[k + "_cost_per_token"] * 1000000 for k in ("input", "output")]
    if actual != list(map(Decimal, expected)):
        raise SystemExit(f"Review {m['id']}: {actual} vs {expected}")
print(f"{len(MODELS)} model prices match LiteLLM")

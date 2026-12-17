# Calculation logic

This folder is the pluggable part of TokenTrim. Data and formulas are separated
so a change to the math does not require touching the API, schemas or frontend.

## Map

| What you want to change | Edit this |
|---|---|
| Token prices, context/output limits, cache/batch rates | `app/registry/models.json` |
| Task quality tiers and benchmark evidence | `app/registry/quality.json` |
| Cost formula: cache write, batch stacking, peak pricing, long-context tiers | `app/logic/pricing.py` |
| Quality-gate logic | `app/logic/eligibility.py` |
| Value ranking / blended-cost formula | `app/logic/ranking.py` |
| Recommendation algorithm: candidate selection, routing, tie-breaking, response shape | `app/logic/strategies/cost_first.py` |
| Which strategy is active | `app/logic/config.py`, or `LOGIC_ENGINE` env var |
| Add a completely different logic system | drop a new file in `app/logic/strategies/` |

## Switch the active strategy

The default is `cost_first`. Set an environment variable before starting the API:

```sh
LOGIC_ENGINE=cost_first uvicorn app.main:app --reload
```

Or edit `DEFAULT_ENGINE` in `app/logic/config.py`. The active and available
strategies are visible at `GET /api/v1/logic`; every calculation response also
includes `logic_engine`.

## Add a new strategy

Create `app/logic/strategies/my_logic.py`:

```python
from app.logic.registry import register


@register('my_logic')
class MyLogic:
    name = 'my_logic'
    label = 'My calculation logic'

    def optimize_line(self, line):
        ...

    def optimize(self, workload):
        ...
```

Nothing else needs to be registered. `app/logic/registry.py` auto-discovers
every module in `strategies/` and imports it. Then switch with
`LOGIC_ENGINE=my_logic`.

## Compatibility

`app/engine/*` remains as thin shims for old imports and tests. The API now
calls `app.logic.get_engine()` directly.

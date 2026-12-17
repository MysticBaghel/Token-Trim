# Calculation logic map

TokenTrim separates **data**, **shared formulas**, and **the recommendation
algorithm**. The API, schemas and frontend do not depend on which algorithm is
active.

## Edit these, nothing else

| Goal | File |
|---|---|
| Change model prices / limits / cache / batch rates | `backend/app/registry/models.json` |
| Change quality tiers or benchmark evidence | `backend/app/registry/quality.json` |
| Change token-cost math (the actual formula) | `backend/app/logic/pricing.py` |
| Change quality gate | `backend/app/logic/eligibility.py` |
| Change value ranking | `backend/app/logic/ranking.py` |
| Change the recommendation algorithm | `backend/app/logic/strategies/cost_first.py` |
| Switch the active logic system | `backend/app/logic/config.py` or `LOGIC_ENGINE` |
| Add a new logic system | new file in `backend/app/logic/strategies/` |

## Switching logic

```sh
LOGIC_ENGINE=cost_first uvicorn app.main:app --reload
```

Or change `DEFAULT_ENGINE` in `backend/app/logic/config.py`.

Add a new strategy by creating one file in `backend/app/logic/strategies/` with
`@register('name')` on a class that has `optimize_line(line)` and
`optimize(workload)`. It is auto-discovered; no central import list to edit.
Then switch with `LOGIC_ENGINE=name`.

Check the active strategy at `GET /api/v1/logic`. Every calculation response
contains `logic_engine`. See `backend/app/logic/README.md` for the full guide.

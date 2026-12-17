# Tests

## How to run
```sh
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
ruff check .
python -m pytest -q
```

## Last run
65 passed, 1 deprecation warning (from Starlette's test client), ruff clean. Python 3.14.6, 2026-12-17. Frontend: `npm run typecheck` and `npm run build` pass.

## Inventory
| File | Cases | Covers |
|---|---|---|
| `backend/tests/test_engine.py` | 12 | Baseline, off-peak, cache, batch, routing, savings conservation, API status codes (production prices) |
| `backend/tests/test_eligibility.py` | 6 | Missing evidence, tier requirements, context and output limits |
| `backend/tests/test_phase01.py` | 20 | Quality replacement, unverified rejection, long-context tier, cache write premium, cache plus batch, already-efficient and already-discounted workloads, routing, multiple lines, invalid input, response shape (synthetic prices) |
| `backend/tests/test_intake.py` | 8 | Draft validation, inferred fields, numeric/percentage coercion, unknown model warning, provider error and success handling |
| `backend/tests/test_unverified_options.py` | 6 | No-evidence fallback, user-validated alternatives, insufficient quality and invalid limits, missing sources, zero workload, API serialisation |
| `backend/tests/test_ranking.py` | 7 | Every task has a ranked list, value-rank ordering, cost + performance fields, documented tier bands, registry limits/sources, Haiku is not always the answer, ranking endpoint |
| `backend/tests/test_logic.py` | 6 | Default strategy is discovered, unknown strategy fails clearly, new strategy is selectable, API reports active/available strategies, calculation names active strategy, env var selects strategy |

## Cost-engine coverage
`test_engine.py` and `test_phase01.py` include the double-counting test: cache and batch stack on disjoint traffic, and the waterfall sums to the headline savings. `test_unverified_options.py` proves an unvalidated cheaper model is never counted as savings.

## AI validation coverage
`test_intake.py` validates LLM-shaped drafts against the real workload schema, coerces browser-safe values, rejects unsafe fields, exercises provider failure paths, and checks the prompt refuses to guess a model from a family name. Live Groq calls were not tested without a key.

## Phase 02 verification

65 backend tests passed. The frontend production build succeeded. Live provider integration and persistent reports remain unverified.

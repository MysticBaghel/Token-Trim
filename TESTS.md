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
38 passed, 1 deprecation warning (from Starlette's test client), ruff clean. Python 3.12.3 and 3.14.6, 2026-12-16.

## Inventory
| File | Cases | Covers |
|---|---|---|
| `backend/tests/test_engine.py` | 12 | Baseline, off-peak, cache, batch, routing, savings conservation, API status codes (production prices) |
| `backend/tests/test_eligibility.py` | 6 | Missing evidence, tier requirements, context and output limits |
| `backend/tests/test_phase01.py` | 20 | Quality replacement, unverified rejection, long-context tier, cache write premium, cache plus batch, already-efficient and already-discounted workloads, routing, multiple lines, invalid input, response shape (synthetic prices) |

LLM intake tests belong to Phase 02 and do not exist yet.

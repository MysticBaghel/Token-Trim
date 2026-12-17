# Token-Trim backend

Python 3.11+; no keys or database required.

```sh
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
python -m pytest -q
```
Swagger: http://127.0.0.1:8000/docs
POST /api/v1/calculate example:
```json
{"lines":[{"model_id":"deepseek/deepseek-flash","monthly_requests":1000000,"input_tokens":1000,"output_tokens":100,"task":"chat","repeated_prefix_share":0.5,"cache_hit_share":0.8,"peak_share":0.25}]}
```
GET /api/v1/models lists registry keys (some are display labels, not inference API IDs). GET /api/v1/rankings ranks models per task by benchmark points per blended dollar. GET /api/v1/logic reports the active calculation strategy. Monetary values are decimal strings inside the engine and JSON numbers at the API. The calculation endpoint is stateless; persistent reports come later.

Calculation logic is pluggable: see `app/logic/README.md`. Money formulas live in `app/logic/pricing.py`; the recommendation algorithm lives in `app/logic/strategies/cost_first.py`. Switch with `LOGIC_ENGINE` or `app/logic/config.py`.

## Registry notes
20 models across six providers, researched 2026-12-17. See registry source URLs and `PRICING_SOURCES.md`.

- Prices are snapshots, not live billing.
- Context and output limits are filled from official model pages where published. Mistral output limits use published API metadata and are flagged in the registry notes.
- Quality tiers come from public BenchLM BenchAlign scores mapped per task. They are proxies, not workload guarantees.
- Mistral Small 4 and the three Ministral 3 models have no public BenchLM task rows, so they remain unverified and are never auto-recommended.
- Cache estimates assume eligible hits without extra storage fees; only use with suitable traffic.
- Batch rates are enabled only where explicitly recorded; combined discounts use disjoint traffic.
- On-demand provider calls, report persistence, abuse controls and the Phase 03 email/OG work remain unimplemented.
- The 20% commitment discount is hypothetical and shown separately.

# Token-Trim Phase 01 backend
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
GET /api/v1/models lists registry keys (some are display labels, not inference API IDs). Monetary values are decimal strings. The calculation endpoint is stateless; persistent reports come later.

## Limitations before submission
18 pricing entries across six providers, researched 2026-12-16. See registry source URLs. Prices are snapshots, not live billing. Unknown context limits and task quality tiers need further research. Cross-model recommendations require explicit user-validated alternatives and known context limits; the quality enum is recorded but does not independently establish model eligibility. Cache estimates assume eligible hits without additional writes/storage; only use with suitable traffic. Batch rates are enabled only where explicitly recorded; combined discounts use disjoint traffic. OpenAI/Anthropic/Mistral short-context pricing is conservatively capped at 128k input as an implementation policy, not a verified provider threshold. Missing model limits must be verified before production. No actual provider calls, report persistence, abuse controls or frontend yet. Commitment discount is hypothetical and separate. No fabricated benchmark evidence.

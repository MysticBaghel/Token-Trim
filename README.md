# TokenTrim

TokenTrim estimates LLM API spend and finds cheaper setups without recommending a model on price alone.

**Status:** Phase 01 backend. No frontend, AI intake, database or email yet.

## Run
Python 3.12 or newer. No API keys needed.

```sh
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```
Swagger: http://127.0.0.1:8000/docs. Set `ALLOWED_ORIGINS` (comma separated) for your frontend; the default is `http://localhost:3000`.

## API
| Endpoint | Purpose |
|---|---|
| `GET /health` | Health check |
| `GET /api/v1/models` | Pricing registry |
| `POST /api/v1/calculate` | Cost optimization |

```json
{"lines":[{"model_id":"anthropic/claude-opus-5-5","task":"code generation","quality":"must_stay_frontier","monthly_requests":100000,"input_tokens":4000,"output_tokens":800,"repeated_prefix_share":0.5,"cache_hit_share":0.8,"batch_eligible_share":0.2}]}
```
This recommends Claude Sonnet 5.5 with caching and batch: $3,200.00 to $1,184.40 per month.

## Five decisions
1. **Deterministic engine.** Costs use `Decimal` and no LLM, so results are reproducible.
2. **Evidence before savings.** A model without task evidence is never recommended automatically.
3. **Unknown means disabled.** Unverified limits or discounts are left null.
4. **JSON registries.** Prices and quality change through reviewable diffs.
5. **Modular monolith.** One service is enough for this load.

## Limitations
- Only code generation and agentic tasks have benchmark evidence. Other tasks keep the current model.
- Several models have unverified token limits, so they are not auto-recommended.
- Estimates cover tokens only and assume a new model uses the same token counts.

## Screenshots and demo
Pending frontend.

## Deployment
Not deployed yet.

## Documentation
[PRD](PRD.md) · [Architecture](ARCHITECTURE.md) · [Pricing](PRICING_SOURCES.md) · [Model tiers](MODEL_TIERS.md) · [Tests](TESTS.md) · [Build log](BUILD_LOG.md) · [Prompts](PROMPTS.md)

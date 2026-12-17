# TokenTrim

TokenTrim is a free LLM cost calculator for engineers and founders who pay for model APIs. It prices a workload across 20 current models from six providers, then recommends only cheaper options that clear a task-specific quality tier. Every price links to the provider page and every quality placement links to a public benchmark, so the savings are inspectable rather than a model's opinion.

**Status:** Phase 02 prototype. Backend, frontend and AI intake work locally; reports, database and email are not built yet.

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
| `GET /api/v1/models` | Pricing registry (20 models, six providers) |
| `GET /api/v1/rankings` | Cost-performance model ranking, optional `?task=` filter |
| `GET /api/v1/logic` | Active calculation strategy and available strategies |
| `POST /api/v1/calculate` | Cost optimization |

```json
{"lines":[{"model_id":"anthropic/claude-opus-5-5","task":"code generation","quality":"must_stay_frontier","monthly_requests":100000,"input_tokens":4000,"output_tokens":800,"repeated_prefix_share":0.5,"cache_hit_share":0.8,"batch_eligible_share":0.2}]}
```
This recommends DeepSeek Flash 1214 with prompt caching: $3,200.00 to $168.96 per month. Its BenchLM coding score is 85.9/100, just below Claude Opus 5.5's 87.6, so it clears the frontier tier.

### Calculation logic
The calculation is pluggable. Data lives in `backend/app/registry/*.json`; shared cost formulas live in [pricing.py](<backend/app/logic/pricing.py>); the recommendation algorithm lives in [cost_first.py](<backend/app/logic/strategies/cost_first.py>). To switch systems, set `LOGIC_ENGINE` or edit [config.py](<backend/app/logic/config.py>). A new file in `backend/app/logic/strategies/` with `@register(...)` is auto-discovered and selectable. Full map: [LOGIC.md](<LOGIC.md>).

### Ranking method
`GET /api/v1/rankings` lists all 20 models for each task. A model is ranked when it has a public BenchLM score and a supported tier. The value score is `benchmark score / (3 × input price + output price)` using standard short-context list prices per 1M tokens. Ties break on higher performance, then lower cost. The endpoint also returns performance and cost ranks. Per-line alternatives receive a global value rank and an `eligible_value_rank` among the options that actually meet that line's quality requirement.

## Five decisions
1. **Deterministic engine.** Costs use `Decimal` and no LLM, so results are reproducible.
2. **Evidence before savings.** A model without task evidence is never recommended automatically.
3. **Unknown means disabled.** Unverified limits or discounts are left null.
4. **JSON registries.** Prices and quality change through reviewable diffs.
5. **Modular monolith.** One service is enough for this load.

## Limitations
- BenchLM has public task scores for 16 of 20 models. Mistral Small 4 and the three Ministral 3 models stay unverified until a user validates them.
- DeepSeek Flash 1214 has no public classification, summarisation or RAG category score yet, so those tasks keep the current model unless the user validates an alternative.
- Mistral output limits come from API metadata rather than the model cards; Google's 65,536 default output limit is used instead of the optional 1M long-decode path.
- Estimates cover tokens only and assume a new model uses the same token counts.

## Screenshots and demo
Pending screenshots and demo video.

## Deployment
Not deployed yet.

## Documentation
[PRD](PRD.md) · [Architecture](ARCHITECTURE.md) · [Logic map](LOGIC.md) · [Pricing](PRICING_SOURCES.md) · [Model tiers](MODEL_TIERS.md) · [Tests](TESTS.md) · [Build log](BUILD_LOG.md) · [Prompts](PROMPTS.md)

## Phase 02 local development

Backend (terminal 1):

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# Optional: export GROQ_API_KEY=your_key
uvicorn app.main:app --reload
```

Frontend (terminal 2):

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000. Manual calculation works without an AI key. AI intake uses the server-side GROQ_API_KEY and optional GROQ_MODEL. Do not enter confidential information. The report is not persisted yet. Phase 03 will implement report capture, public URLs and actual CTA submissions.

Verification: 65 backend tests passed and the frontend production build succeeded on 2026-12-17. Live Groq calls were not tested without a key. Styling uses plain CSS rather than Tailwind/shadcn; the Stitch design export was not wired in yet.

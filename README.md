# TokenTrim

**Compare LLM API costs for the work you actually run.** Enter your usage or import a monthly export to see whether switching models could lower your bill at your chosen quality level.

[Quick start](#quick-start) · [Import usage](#import-usage) · [How comparisons work](#how-comparisons-work) · [Developer guide](#developer-guide)

## When does switching pay off?

A coding assistant sends the same long instructions with every request. At standard rates, switching from DeepSeek Flash to Claude Haiku 5.5 looks like it would save **$20.07 a month**. With 99% of input tokens served from cache, keeping DeepSeek costs less.

| Monthly estimate | No cache hits | 99% cache hits |
| --- | ---: | ---: |
| DeepSeek Flash · current | $30.12 | **$1.01** |
| Claude Haiku 5.5 | **$10.05** | $1.16 |
| Gemini 3.1 Flash Lite | $25.15 | $25.15 |
| Potential savings | **$20.07** | **$0.00** |

<details>
<summary>Reproduce this example</summary>

Use **Manual** with **Coding & debugging**, **Basic** quality and **DeepSeek Flash**. Enter 10,000 monthly requests, 10,000 input tokens and 10 output tokens per request. Leave the bill blank. Compare once with **Cached input** set to 0%, then again at 99%.

This synthetic example uses the repository’s [pricing snapshot](backend/app/registry/models.json) and peak rates where applicable. It assumes equivalent cache reuse on models with supported cache pricing. Provider rates and real cache performance can change the result.

</details>

## Quick start

Requires **Python 3.12+** and **Node.js 22.13+** with npm. Manual comparisons, file imports and local reports work without API keys.

**1. Start the API** in a terminal.

```bash
git clone https://github.com/MysticBaghel/Token-Trim.git
cd Token-Trim/backend
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

**2. Start the frontend** in a second terminal from the repository root.

```bash
cd frontend
npm ci
npm run dev
```

**3. Open [TokenTrim](http://localhost:3000)** and select **Load example** for a sample comparison. To use your own data, choose an input method, review the task and quality level, then select **Compare models**.

| Input method | What to provide |
| --- | --- |
| **Manual** | Monthly requests, average input and output tokens, cached input percentage, and a current model or bill |
| **Describe usage** | A plain-language description that AI turns into editable fields. Requires a Groq API key. |
| **Import CSV / ZIP** | A DeepSeek export or a file matching the [CSV template](frontend/public/usage-template.csv) |

Open [Model rankings](http://localhost:3000/rankings) to inspect prices and evidence by task. Use [Multiple workloads & discounts](http://localhost:3000/#multiple) to compare routing, caching and batching across workloads.

## Import usage

Choose **Import CSV / ZIP** and select a file for **one model and one month**. TokenTrim treats the entire period as a month, even if the export covers fewer days.

- **DeepSeek** supports the original ZIP containing amount and cost CSVs, or the standalone amount CSV with unit prices. Function calls appear separately from model requests.
- **Other providers** can use the [CSV template](frontend/public/usage-template.csv). Each row contains totals for its period. Include cached tokens in `input_tokens` and enter the cached portion in `cached_input_tokens`. Missing cache counts default to zero.

The browser parses files locally. Both the uploaded file and its expanded contents must fit within 8 MB. Only aggregate usage, model and calculator settings go to the pricing API. Raw rows and account identifiers stay in the browser.

Imported comparisons use exact token totals. The form shows rounded averages. Editing the request count, token averages or cache percentage switches the calculation to manual values.

## How comparisons work

1. **Set the baseline.** Your bill takes priority. If you leave it blank, TokenTrim estimates the current cost from model rates and cache usage.
2. **Check eligibility.** The calculator compares other models in the selected task and quality tier. It checks pricing freshness, context length and output limits. Rankings include links to the underlying evidence.
3. **Compare costs.** Estimates use the same token volume and assume similar cache reuse where supported. Standard rates apply without cache pricing. Actual cache hits, storage charges, tool fees and time-of-day pricing can change the bill.

| Result | Meaning |
| --- | --- |
| **Potential savings** | At least one eligible model costs less. Select a model to compare monthly or yearly estimates. |
| **Already optimised** | TokenTrim priced at least one alternative in the selected tier and none beat the baseline to the cent. |
| **No comparable models** | No eligible alternative could be priced. Savings remain unknown. |

Quality tiers are a starting point. Test shortlisted models on representative requests before switching. Share a report only when its workload summary and costs are safe to make public.

## Developer guide

[Architecture](ARCHITECTURE.md) · [API routes](backend/README.md) · [Interactive API docs](http://localhost:8000/docs) · [Quality tiers](MODEL_TIERS.md) · [Pricing sources](PRICING_SOURCES.md) · [Email setup](EMAIL_SETUP.md)

<details>
<summary><strong>Configuration and deployment</strong></summary>

For local backend configuration, use the repository root `.env` and refer to [.env.example](.env.example) for variable names. Restart the API after changes. Keep secrets out of Git and frontend variables.

| Variable | Service | Purpose |
| --- | --- | --- |
| `NEXT_PUBLIC_API_URL` | Frontend | HTTPS API origin, set before building |
| `PUBLIC_SITE_URL` | Both | HTTPS frontend origin without a trailing slash for public links |
| `ALLOWED_ORIGINS` | Backend | Allowed frontend origins for browser requests |
| `DATABASE_URL` | Backend | Shared PostgreSQL database for production. Local development defaults to SQLite. |
| `GROQ_API_KEY`, `GROQ_MODEL` | Backend | Optional AI intake. Defaults to `openai/gpt-oss-120b` and supports `openai/gpt-oss-20b`. |
| `NEXT_PUBLIC_BOOKING_URL` | Frontend | Optional booking link for high-savings reports |

Run the API from `backend/` after installing dependencies.

```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port "$PORT"
```

Run the frontend from `frontend/` with `npm ci`, `npm run build` and `npm start`, or use a managed Next.js host.

All API replicas need the same persistent database and permission to create tables on first use. Configure trusted proxy addresses so quotas use the correct client IP. Follow [email setup](EMAIL_SETUP.md) for Gmail OAuth or Resend. Report links work without email delivery.

Before launch, verify persistence, public previews, email delivery, spending limits and mobile performance. Review prices and benchmark evidence.

</details>

<details>
<summary><strong>Tests and maintenance</strong></summary>

Run from the repository root with the backend virtual environment active and frontend dependencies installed.

```bash
(cd backend && python -m pytest -q && python -m ruff check .)
(cd frontend && npm test && npm run typecheck && npm run build)
```

Review [task tiers](backend/app/registry/tiers.json), [benchmarks](backend/app/registry/benchmarks.json) and [model rates](backend/app/registry/models.json) together. The calculator uses v2 task tiers. The `LOGIC_ENGINE` setting applies to legacy v1 calculations only. Rebuild those scores from `backend/` with `python -m scripts.build_quality`.

[Evaluation instructions](backend/evaluations/README.md) · [Test guide](TESTS.md) · [Example request and response](example_request_response.json)

</details>

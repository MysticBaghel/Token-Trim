# TokenTrim

Compare LLM API costs for your workload. TokenTrim checks model eligibility, applies token and cache pricing, and estimates how much you could save each month and year.

[Open the calculator](https://tokentrim-web.onrender.com) · [Explore model rankings](https://tokentrim-web.onrender.com/rankings) · [API reference](https://tokentrim-api-4co0.onrender.com/docs) · [Run locally](#run-locally)

[![TokenTrim calculator showing manual workload entry and a monthly token summary](assets/screenshots/calculator.webp)](https://tokentrim-web.onrender.com)

## Compare a workload

1. **Enter usage.** Fill in the form, describe your workload in plain English, or import a monthly usage export.
2. **Review the inputs.** Check the task, quality tier, request volume, input and output tokens, cached input percentage and monthly bill.
3. **Compare models.** Select an alternative to see its projected cost, potential savings, pricing source and supporting evidence. Switch to yearly figures for a 12-month projection.

For a quick walkthrough, choose **Load example**. For more than one workload, open [Multiple workloads & discounts](https://tokentrim-web.onrender.com/#multiple) to evaluate routing, caching and batch processing.

<details>
<summary><strong>Describe usage in plain English</strong></summary>

Include monthly requests, average token counts, your monthly USD bill and any cached input. Select **Fill in the form** to review the extracted values.

![Describe usage panel with an editable workload form](assets/screenshots/describe-usage.webp)

</details>

<details>
<summary><strong>Import a CSV or ZIP export</strong></summary>

Choose one month of usage for a single model. Review the token breakdown and select a task and quality level before comparing.

![File picker for a provider export with a link to the CSV template](assets/screenshots/import-usage.webp)

</details>

<details>
<summary><strong>Explore model rankings</strong></summary>

Filter by task, provider or quality tier. Open a rate card to check prices or follow an evidence link to review a model’s placement.

[![Model rankings with tier filters, evidence links and token prices](assets/screenshots/model-rankings.webp)](https://tokentrim-web.onrender.com/rankings)

</details>

## How to interpret the results

**Reported bill** uses the monthly amount supplied in the form, description or import. It takes priority over published rates. **Estimated cost** appears when the bill is blank and TokenTrim can price the selected model. A reported zero is a valid bill.

The calculator compares models in the selected task and quality tier. It checks pricing freshness, model context limits and output limits before calculating savings. Rankings use a versioned evidence snapshot. Test shortlisted models on representative prompts before migrating.

- **Potential savings** means an eligible alternative costs less at the supplied volume.
- **Already optimised** means at least one alternative qualified and none beat the baseline to the cent.
- **No comparable models** means there was insufficient coverage to estimate savings.

Projections assume the same token volume and comparable cache reuse where rates are available. Actual cache behaviour, time-of-day pricing, tool charges and contractual discounts can change the outcome. The multi-workload audit uses published rates for both sides and shows supplied bills separately for model comparisons.

## Usage and privacy

**Manual entry** works without provider credentials. **Describe usage** sends your description to Groq for extraction. State the monthly spend in USD and the percentage of input tokens served from cache. Review the draft before comparing. Leave out secrets and customer data.

**File import** accepts a DeepSeek usage ZIP, an amount CSV with unit prices, or a [standard CSV](frontend/public/usage-template.csv). Use one model and one month per upload. Partial periods are treated as supplied. Input totals include cached tokens. Function calls are counted separately from model requests.

Files are parsed in the browser, with an 8 MB limit on both uploaded and expanded data. The pricing API receives aggregate usage and calculator settings. Imported totals preserve full precision until you edit counts or cache usage.

**Shared reports** are accessible to anyone with the link. The server recalculates the comparison before storing a summary. The hosted demo uses temporary SQLite storage, so links may expire after a restart or redeploy.

## Run locally

Requires Python 3.12+, Node.js 22.13+ and npm. Manual comparisons, imports and local report links work without API keys.

### Start the API

```bash
git clone https://github.com/MysticBaghel/Token-Trim.git
cd Token-Trim/backend
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

### Start the web app

In a second terminal, from the repository root, run

```bash
cd frontend
npm ci
npm run dev
```

Open the [local calculator](http://localhost:3000) or inspect the [local API](http://localhost:8000/docs). The [health endpoint](http://localhost:8000/health) should return `{"status":"ok"}`.

## Architecture

The Next.js frontend handles form state, CSV and ZIP parsing, comparisons and report views. FastAPI validates inputs and calculates costs with decimal arithmetic. The pricing engine reads [model rates](backend/app/registry/models.json), [task tiers](backend/app/registry/tiers.json) and [benchmark evidence](backend/app/registry/benchmarks.json) from version-controlled files.

The calculator uses `POST /api/v2/alternatives` for individual comparisons and `POST /api/v2/calculate` for multi-workload audits. Natural-language intake uses `POST /api/v1/intake`. Changing `LOGIC_ENGINE` affects legacy v1 calculations only.

<details>
<summary><strong>Configuration and deployment</strong></summary>

Use [.env.example](.env.example) as a reference for local configuration. Keep backend credentials in the repository root’s untracked `.env` or the hosting provider’s secret settings. Restart the API after changes.

- Set `NEXT_PUBLIC_API_URL` to the API origin before building the frontend. Set `ALLOWED_ORIGINS` on the API to the frontend origin.
- Set `PUBLIC_SITE_URL` on both services to the public frontend origin without a trailing slash.
- Set `GROQ_API_KEY` on the API to enable text extraction. Follow the [email guide](EMAIL_SETUP.md) to configure report delivery.
- Leave `DATABASE_URL` unset for local SQLite. Use a shared PostgreSQL database for durable reports and quotas across replicas.

For a production build, run `npm ci --include=dev && npm run build` in `frontend/`, then start with `npm start -- --hostname 0.0.0.0 --port "$PORT"`. From `backend/`, install the Python requirements and run `python -m uvicorn app.main:app --host 0.0.0.0 --port "$PORT"`.

The hosted demo uses two directly configured Render web services. The optional [Render Blueprint](render.yaml) provisions a separate PostgreSQL database. Review its resource requirements before applying it.

</details>

<details>
<summary><strong>Tests and maintenance</strong></summary>

From the repository root with the Python virtual environment active and frontend dependencies installed, run

```bash
(cd backend && python -m pytest -q && python -m ruff check .)
(cd frontend && npm test && npm run typecheck && npm run build)
```

Review rate and evidence dates together when updating the registry. Run the [evaluation suite](backend/evaluations/README.md) before changing model placements.

</details>

## Documentation

[Architecture](ARCHITECTURE.md) · [Model selection](MODEL_TIERS.md) · [Pricing sources](PRICING_SOURCES.md) · [Backend](backend/README.md) · [Tests](TESTS.md)

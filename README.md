# TokenTrim

[Sharing and email setup](EMAIL_SETUP.md) · [Sample public report](docs/report.png)

TokenTrim helps developers compare their current API bill with three alternatives for a specific task and quality level. The advanced calculator prices multiple workloads, routing, prompt caching and batch traffic before showing an estimated monthly and annual saving.

[Three models per tier](Token-Trim-Top-3.md) · [Backend routes](backend/README.md)

[Local walkthrough video](docs/demo.mp4) · [Method](MODEL_TIERS.md) · [Pricing](PRICING_SOURCES.md) · [Tests](TESTS.md)

**Deployment:** No public deployment has been verified for this archive. Add the live link and hosted demo before submitting.

![Cost calculator](docs/landing.png)
![Model rankings](docs/rankings.png)
![Advanced workload editor](docs/workload.png)
![Cost report](docs/results.png)

## Quick start

Use Python 3.12+ and Node 22.13+ with npm. No keys are needed for manual estimates or local public reports.

```sh
cd backend
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

In a second terminal from the project root run

```sh
cd frontend
npm ci
npm run dev
```

Open [the calculator](http://localhost:3000). Replace the example bill and token counts, then choose **Compare models**. Select any alternative in the chart to see its price and potential savings. Copy model ID copies the full TokenTrim registry identifier including its provider prefix. For direct API calls check the provider's required identifier.

[Model rankings](http://localhost:3000/rankings) contains task filters and evidence. [Advanced](http://localhost:3000/advanced) handles multiple workloads, quality constraints, AI intake, caching, batching and shareable reports. [API docs](http://localhost:8000/docs) list the endpoints.

For optional Groq intake keep GROQ_API_KEY in the project root .env file. Leave .env.example blank for secrets. The API reads the root .env on startup. Restart it after key changes. Open Advanced and choose Describe it.

## Deployment

Deploy backend/ as a Python web service. Install requirements.txt and run `python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT`. Use one shared persistent PostgreSQL DATABASE_URL for all replicas. The local SQLite fallback is intended for development. Tables are created on first use. Grant the service permission to create them. Configure trusted proxy IPs on the host so quotas see the real client address.

Deploy frontend/ as Next.js using npm ci, npm run build and npm start or a managed Next host. Set NEXT_PUBLIC_API_URL to the HTTPS API origin before building. Set PUBLIC_SITE_URL on both services to the HTTPS frontend origin without a trailing slash. Set ALLOWED_ORIGINS on the backend to that same origin. NEXT_PUBLIC_BOOKING_URL optionally links to a real booking page. Without it the high-savings message remains informational.

Export backend variables in the process environment. The root .env.example lists names only. GROQ_API_KEY enables intake. GROQ_MODEL defaults to openai/gpt-oss-120b and also accepts openai/gpt-oss-20b. For Gmail OAuth see EMAIL_SETUP.md. The optional Resend provider requires a verified sender. Without mail configuration users still get a public URL. The alert checkbox collects interest only. LOGIC_ENGINE applies only to legacy v1 calculations. The site uses the task tiers in v2.

Before public launch verify mail delivery, public previews, database persistence, the provider spending limit and mobile Lighthouse scores. Review stale prices and regenerate evidence. Do not publish real customer workloads without consent.

## Decisions

1. Decimal billing keeps small cache rates precise until display.
2. A fixed evidence snapshot makes recommendations reproducible across requests.
3. Matching the terminal agent reduces coverage but avoids comparing incompatible setups.
4. The simple form limits comparisons to one tier for predictability. Advanced searches higher tiers as well.
5. The server recalculates published summaries and stores contact fields separately to prevent private details leaking into previews.

## Maintenance

Review tiers.json, benchmarks.json and models.json together. Rebuild legacy v1 scores with `python -m scripts.build_quality` from backend/. Run `python -m pytest -q` and `python -m ruff check .`. See [evaluation instructions](backend/evaluations/README.md), [example request and response](example_request_response.json) and [architecture](ARCHITECTURE.md).

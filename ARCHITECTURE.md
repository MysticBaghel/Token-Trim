# Architecture

Built: the FastAPI backend, Next.js frontend and validated text intake. Dashed parts are planned.

```mermaid
flowchart LR
  U[User] -.-> W[Next.js] -.-> A[FastAPI]
  A -.-> I[Intake and budget guard] -.-> L[Groq]
  A --> G[app.logic.get_engine]
  G --> S[Active strategy file]
  G --> E[Pricing math]
  G --> R[Ranking]
  P[models.json] --> E
  Q[quality.json] --> EL[Eligibility] --> S
  A -.-> D[(Postgres)]
  A -.-> M[Resend]
```

## Data flow
1. `POST /api/v1/calculate` validates the workload with Pydantic and asks `app.logic.get_engine()` for the active strategy.
2. The strategy prices the current model as the baseline through `app.logic.pricing`.
3. Eligibility filters other models by token limits and task quality tier.
4. The strategy prices every allowed scenario (unchanged, replacement or routing, each with cache and batch on or off). A separate ranking pass attaches cost-performance ranks to alternatives.
5. The cheapest eligible change wins. Ties go to the fewest changes.
6. `GET /api/v1/rankings` separately ranks models for each task by benchmark points per blended dollar; the response explains the choice, savings per lever, alternatives, value ranks and sources.

Planned in later phases: saved report snapshot, public share URL, lead capture and email.

## Stack rationale
FastAPI and Pydantic give validation and API docs with little code. Prices and quality are JSON files so a change is a reviewable diff. Money is `Decimal` inside the engine and serialised as JSON numbers. The calculation strategy is a registry-backed plugin: a new file in `app/logic/strategies/` becomes selectable via `LOGIC_ENGINE` without touching the API or frontend.

## LLM cost and latency bounds
The engine makes no LLM calls. Intake has an 8,000-character input cap, a 45-second client timeout and a bounded completion-token budget; a hard daily spend cap and IP rate limiting remain Phase 03 work.

## At 10,000 reports/day
That averages about 0.12 per second. The calculation is stateless and at most 20 lines, so a few API instances are enough. The likely limits are the intake LLM, the database and email: add rate limiting, connection pooling and a queue for email.

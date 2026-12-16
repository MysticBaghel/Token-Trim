# Architecture

Built today: the FastAPI backend. Dashed parts are planned.

```mermaid
flowchart LR
  U[User] -.-> W[Next.js] -.-> A[FastAPI]
  A -.-> I[Intake and budget guard] -.-> L[Groq]
  A --> E[Cost engine]
  P[models.json] --> E
  Q[quality.json] --> EL[Eligibility] --> E
  A -.-> D[(Postgres)]
  A -.-> M[Resend]
```

## Data flow
1. `POST /api/v1/calculate` validates the workload with Pydantic.
2. The current model is priced as the baseline.
3. Eligibility filters other models by token limits and task quality tier.
4. The engine prices every allowed scenario (unchanged, replacement or routing, each with cache and batch on or off).
5. The cheapest wins. Ties go to the fewest changes.
6. The response explains the choice, savings per lever, alternatives and sources.

Planned in later phases: text intake, user review, saved report snapshot, share URL.

## Stack rationale
FastAPI and Pydantic give validation and API docs with little code. Prices and quality are JSON files so a change is a reviewable diff. Money is `Decimal` inside the engine and serialised as JSON numbers.

## LLM cost and latency bounds
The engine makes no LLM calls. The planned intake will need input length limits, output token limits, timeouts and a hard daily budget.

## At 10,000 reports/day
That averages about 0.12 per second. The calculation is stateless and at most 20 lines, so a few API instances are enough. The likely limits are the intake LLM, the database and email: add rate limiting, connection pooling and a queue for email.

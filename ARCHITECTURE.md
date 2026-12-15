# Architecture (planned)
```mermaid
flowchart LR
  U[User] --> W[Next.js] --> A[FastAPI]
  A --> I[Intake + budget guard] --> L[Groq]
  A --> E[Cost engine]
  R[Pricing and tier registry] --> E
  A --> D[(Postgres)]
  A --> M[Resend]
```
## Intake to report flow
Text, extracted fields, user review, engine, saved snapshot, share URL.
## Stack rationale
_TODO_
## LLM cost and latency bounds
_TODO_
## At 10,000 reports/day
_TODO_

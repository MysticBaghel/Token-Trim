# Architecture

```mermaid
flowchart TD
  A[Next.js workload form] --> B[Manual entry]
  A --> C[Optional Groq intake]
  C --> D[Schema validation and user review]
  B --> E[FastAPI calculate]
  D --> E
  F[Versioned prices and evidence] --> E
  E --> G[Eligibility and cost scenarios]
  G --> H[Top three estimates and savings by lever]
  H --> I[Explicit publish action]
  I --> J[Postgres public summary]
  I --> K[Private lead and Resend]
  J --> L[Report and social image]
```

## Data flow and trade-offs

Next.js and TypeScript retain the existing editable multi-line form, support server-rendered report metadata and generate a social image on demand. Browser storage keeps drafts local. Only optional intake sends the description to Groq. FastAPI and Pydantic validate the draft and expose an OpenAPI contract. The form requires confirmation before calculating inferred values. The server never accepts model validation from the LLM. Invalid, incomplete and timed-out intake leaves manual editing available.

The v2 API reads a single placement catalog for the calculator and rankings. It checks model revisions, technical limits and source dates. Decimal pricing runs locally. The quick calculator compares the selected tier to the supplied bill or current list cost. The advanced audit enumerates full plans at the requested tier or above. Each candidate is compared with keeping the current setup. The v1 benchmark strategy remains available for older clients. The report endpoint re-runs calculations from structured inputs, emits an opaque 144-bit link and stores only aggregate figures and selected per-line fields in the public table. Anyone with the URL can read those figures. Contact details live in a separate table. Resend acceptance is distinct from inbox delivery. Email is optional.

## Cost and latency limits

The API accepts at most 8,000 intake characters, 20 lines and 8,192 completion tokens. Calls use a 45 second HTTP timeout with no application retry. Configure an upstream total request timeout and body size cap. The two allowed Groq models are priced in PRICING_SOURCES.md. Even charging the entire 131,072 token context as input plus 8,192 additional output tokens at the higher listed rates costs at most (131072 × 0.33 + 8192 × 0.71) / 1000000 = $0.04907008 per accepted attempt. One hundred reservations per UTC day cost at most $4.907008 at those prices. A shared SQL transaction reserves before dispatch, including failed attempts. There are ten intake attempts and five saves per IP per UTC hour, plus 500 saves per UTC day. At the limit the API returns 429. Manual calculation remains available. Use a dedicated provider key and a $5 provider ceiling where available. Recheck prices before enabling intake. Separate databases or other clients using the key break the shared budget assumption.

## At 10,000 reports per day

Pool PostgreSQL connections, move mail delivery to an idempotent outbox worker and cache immutable report previews at the CDN. Index private leads by creation time, expire quota rows and define a deletion process. Monitor p95 calculation latency, quota failures, email acceptance and anonymous report reads. Raise the save quota after testing abuse controls. Keep the AI budget independent and offer the manual path when exhausted.

## Sharing and delivery

Saving a report returns a random private token to the creator. Its truncated SHA-256 digest identifies the public snapshot. The public reader only receives explicitly selected fields. Contact submission requires the original token, and the first recipient is bound to that report. The email endpoint uses its own quota, the same limits as saving, and a stable provider idempotency key. Timeout or rejection keeps the persisted report available. The email contains the same link as the calculator. Public previews depend on the deployed frontend origin. See [delivery configuration](EMAIL_SETUP.md).

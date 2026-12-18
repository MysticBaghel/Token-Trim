# FastAPI service

Use the [root quick start](../README.md). Open /docs for request schemas. No model call is needed for cost comparisons.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/v1/models | Provider rates, IDs, context and output limits |
| GET | /api/v2/rankings | Three placements per task and tier, ordered using the example token mix |
| POST | /api/v2/alternatives | Compare one tier using a monthly bill or a current model |
| POST | /api/v2/calculate | Audit up to 20 lines using current models and a minimum quality tier |
| POST | /api/v1/intake | Optional Groq draft for user review |
| POST | /api/v2/reports | Save a recalculated estimate. Send selected for a single comparison, omit for advanced |
| GET | /api/v1/reports/{id} | Public fields only |
| GET | /health | Process health |

The previous v1 alternatives, rankings, calculate, reports and logic endpoints remain available for older clients. Their evidence rules differ. Use v2 for the new site.

```sh
curl http://localhost:8000/api/v2/alternatives -H 'Content-Type: application/json' -d '{"task":"code generation","quality":"basic","monthly_requests":100000,"input_tokens":1000,"output_tokens":300,"monthly_spend":700}'
```

The simple response contains alternatives for cost comparisons and a shortlist with only positive savings. Monthly spend takes precedence over list price. The audit computes both sides at list rates and returns a separate comparison against any supplied actual bill. Use a dedicated Groq key, shared PostgreSQL and verified Resend sender for production.

## Sharing

GET /api/v2/sharing returns mail availability. POST /api/v2/reports returns an ID, an optional absolute public URL and a private token. POST /api/v2/reports/{id}/email accepts that token, email and optional company, role, spend and alerts. Only distribute the public URL. See [setup and checks](../EMAIL_SETUP.md).

# TokenTrim — Product Requirements Document

**Version:** 0.2  
**Status:** Original product targets plus implementation notes below  
**Project:** LLM Cost Optimizer

## 1. Product Overview

TokenTrim is a free, public-facing web application that helps developers and engineering teams analyze LLM API expenses, identify cost inefficiencies and discover suitable optimization strategies.

The application provides transparent, evidence-backed recommendations while serving as a lead-generation platform for Meterline.

### Objectives

- Calculate current and optimized LLM expenditure.
- Recommend cheaper models based on task-specific quality requirements.
- Identify savings through caching, batching, routing and committed capacity.
- Simplify workload configuration using AI-assisted intake.
- Generate shareable reports and capture qualified leads.

### Non-Goals

- Model training or fine-tuning.
- Actual LLM request routing infrastructure.
- User authentication and account management.
- Kubernetes or complex infrastructure orchestration.
- Guaranteed equivalence in model performance.

## 2. Technology Stack

| Component | Technology |
|---|---|
| Frontend | Next.js, TypeScript |
| Styling | Custom CSS |
| Visualization | Recharts |
| Backend | FastAPI, Python |
| Validation | Pydantic |
| Database | PostgreSQL (Neon) |
| AI Intake | Groq API |
| Email | Resend |
| Testing | Pytest, TypeScript and local browser checks |
| CI/CD | GitHub Actions |
| Deployment | Vercel, Render |

The stack prioritizes development speed, maintainability, type safety and familiarity. Provider selections remain subject to deployment and API compatibility verification.

## 3. System Architecture

```mermaid
flowchart TD
    U[User] --> F[Next.js Frontend]
    F --> A[FastAPI Backend]
    A --> I[AI Intake Service]
    I --> L[LLM API]
    A --> E[Optimization Engine]
    E --> P[Pricing Registry]
    E --> Q[Quality Tier Registry]
    A --> D[(PostgreSQL)]
    A --> M[Email Service]
    F --> S[Public Reports and OG Images]
    S --> A
```

### Architecture Decisions

- Modular monolith instead of microservices.
- Backend is the authoritative source for all calculations.
- Deterministic cost engine separated from AI intake.
- Centralized, versioned pricing and quality registries.
- Stateless backend with persistent PostgreSQL storage.
- No API secrets exposed to the frontend.
- Reusable frontend components based on initial Stitch designs.

## 4. Phase 01 — Core Optimization Engine

**Objective:** Build an independently testable cost optimization engine.

### Model Registry

Support flagship, mid-tier and smallest models from:

- OpenAI
- Anthropic
- Google Gemini
- Mistral
- DeepSeek
- Hosted open-weight models

Maintain official pricing, caching rules, batch discounts, capabilities, quality tiers and verification dates.

### Workload Schema

Each workload contains:

- Provider and model.
- Monthly request count.
- Average input and output tokens.
- Task type.
- Quality requirement.
- Repeated input prefix percentage.
- Batch-eligible request percentage.

### Cost Engine

Baseline monthly cost:

```
Input cost = requests × input tokens × input price / 1,000,000

Output cost = requests × output tokens × output price / 1,000,000

Total cost = input cost + output cost
```

Evaluate five optimization strategies:

1. Model replacement.
2. Prompt caching.
3. Batch processing.
4. Intelligent routing.
5. Committed capacity discount (assumed 20%).

### Optimization Decisions

- Use Python Decimal for monetary calculations.
- Filter candidate models by task-specific quality requirements.
- Evaluate valid optimization scenarios independently.
- Recalculate costs after each applied optimization.
- Prevent incompatible discounts and double-counting.
- Explicitly document routing assumptions and caching limitations.
- Rank eligible configurations by optimized cost.
- Include the top three model alternatives per workload.
- Never recommend a more expensive configuration as a saving.

Quality tiers must reference public benchmarks or provider documentation. Recommendations are estimates, not guarantees of equivalent performance.

### Acceptance Criteria

- Accurate baseline and optimized costs.
- Support for multiple workload lines.
- Explainable recommendations.
- Monthly and annual savings.
- At least five cost engine tests, including double-counting prevention.

## 5. Phase 02 — Frontend and AI Intake

**Objective:** Complete the primary user journey.

### Screens

- Landing page.
- Workload configuration.
- Optimization results.
- Report capture dialog.
- Public report.

### Functional Requirements

- Manual and natural-language workload configuration.
- Multiple editable workload lines.
- Form persistence across reloads.
- Structured LLM output validated against a schema.
- Clearly marked AI-inferred values.
- User confirmation before cost calculation.
- Manual fallback when AI intake fails.
- Responsive and accessible interface.

### Results Dashboard

Display:

- Current monthly expenditure.
- Optimized monthly expenditure.
- Annual savings and percentage reduction.
- Per-workload recommendations.
- Top three model alternatives.
- Savings waterfall chart.
- Pricing sources and optimization assumptions.

### Acceptance Criteria

- Complete landing-to-results journey.
- Application remains functional without AI.
- No LLM involvement in financial calculations.
- At least two automated LLM validation tests.

## 6. Phase 03 — Persistence, Security and Growth

**Objective:** Implement production-facing functionality.

### Database Entities

- Reports
- Leads
- Price alert subscriptions
- API usage and spending records

Reports store workload inputs, calculation results, assumptions and pricing registry versions.

### Growth Features

- Unique public report URLs.
- Dynamic Open Graph images and Twitter/X metadata.
- Email capture after results are displayed.
- Transactional report emails.
- Meterline consultation CTA for savings above $1,000/month.
- Price-drop signup for savings below $50/month or already-efficient workloads.

### Security

- Rate limiting per IP.
- Maximum input length.
- Server-side request validation.
- LLM timeouts and output token limits.
- Atomic daily budget enforcement with a hard $5 spending cap.
- Reserve maximum possible request cost before making an LLM call.
- Environment-based secrets management.
- Exclude email addresses and company names from public reports.

### Acceptance Criteria

- Reports persist and remain publicly accessible.
- Email delivery works.
- Social previews contain report-specific savings.
- Public reports expose no private lead information.
- AI spending limits remain effective under concurrent requests.

## 7. Phase 04 — CI/CD and Production Readiness

**Objective:** Deliver a reliable, deployed and submission-ready application.

### CI/CD

GitHub Actions workflow:

```
Push → Lint → Type Check → Tests → Build → Deploy
```

Deployment must depend on successful required checks. CI should be introduced during Phase 01 and finalized during Phase 04.

### Testing

- Baseline cost calculations.
- Model eligibility and ranking.
- Caching and batch pricing.
- Routing calculations.
- Combined optimization.
- Double-counting prevention.
- Invalid LLM output.
- AI failure fallback.
- Spending cap enforcement.
- Public report privacy.

### Release Requirements

- Minimum eight automated tests.
- Latest commit has green CI checks.
- Working public deployment.
- Lighthouse mobile performance ≥ 85.
- Lighthouse accessibility ≥ 90.
- Lighthouse best practices ≥ 90.
- Screenshots, demo video and completed documentation.

## 8. API Design

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/v1/models | Model registry |
| POST | /api/v1/intake | AI workload extraction |
| POST | /api/v2/alternatives | Compare within a tier |
| POST | /api/v2/calculate | Calculate optimization |
| GET | /api/v2/rankings | Task rankings |
| POST | /api/v2/reports | Persist report, optional lead and price-drop interest |
| GET | /api/v1/reports/{id} | Public report |


## 9. Repository Structure

```
Token-Trim/
├── frontend/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── schemas/
│   │   ├── engine/
│   │   ├── registry/
│   │   ├── services/
│   │   └── db/
│   └── tests/
├── docs/
│   └── designs/
├── .github/workflows/ci.yml
├── .env.example
├── .gitignore
└── PRD.md
```

## 10. Mandatory Assignment Documents

All Markdown files must be placed at the repository root.

| Filename | Requirements |
|---|---|
| README.md | Overview, 3+ screenshots, demo, setup, deployment, five decisions |
| ARCHITECTURE.md | Diagram, data flow, stack, cost controls, scaling to 10,000 reports/day |
| BUILD_LOG.md | Six dated daily entries |
| RETRO.md | Five required answers, 150–400 words each |
| TESTS.md | Test inventory and execution instructions |
| PRICING_SOURCES.md | Official pricing URLs and verification dates |
| MODEL_TIERS.md | Task-specific quality tiers and evidence |
| PROMPTS.md | Full prompts, schemas and prompt iterations |
| GTM.md | Go-to-market strategy, 300–700 words |
| UNIT_ECONOMICS.md | Business economics, 300–700 words |
| CUSTOMER_CONVERSATIONS.md | Three real interviews, 150–300 words each |
| LANDING_COPY.md | Hero, CTA, social proof and five FAQs |
| METRICS.md | Product metrics, 200–500 words |

Mandatory workflow: `.github/workflows/ci.yml`

Customer interviews must last 10–15 minutes each, include at least three direct quotes and explain their influence on product decisions.

## 11. Development Roadmap

| Date | Milestone |
|---|---|
| 15 Dec | Planning and repository initialization |
| 16 Dec | Phase 01 — Optimization engine |
| 17 Dec | Phase 02 — Frontend and AI intake |
| 18–19 Dec | Phase 03 — Persistence and security |
| 20 Dec | Phase 04 — Production readiness |
| 21 Dec | Final verification and submission |

Customer research and documentation run in parallel.

Maintain meaningful commits across at least five distinct calendar days and six honest daily build-log entries.

## 12. Scalability Strategy

For 10,000 reports per day:

- Horizontally scale stateless API instances.
- Introduce distributed rate limiting.
- Cache versioned model registry data.
- Queue transactional emails.
- Use database connection pooling and appropriate indexes.
- Monitor API latency, failures and LLM expenditure.

These are future scaling decisions, not additional MVP infrastructure requirements.

## 13. Definition of Done

- All six mandatory MVP features implemented.
- Accurate and evidence-backed optimization results.
- Secure and bounded AI usage.
- Passing automated tests and CI.
- Accessible, responsive and publicly deployed application.
- Three genuine customer conversations.
- All mandatory documents completed.
- Submission requirements verified.

Bonus features are considered only after the mandatory MVP is complete.


## Implementation review, 18 December 2026

The v2 calculator separates single-tier bill comparisons from multi-line audits. The web client uses the same task catalog for both flows and rankings. Reporting recalculates the selected model on the server. See ARCHITECTURE.md, MODEL_TIERS.md and LOGIC.md. Public deployment, production email delivery, external Lighthouse checks, customer interviews and personal retrospective answers require separate verification.

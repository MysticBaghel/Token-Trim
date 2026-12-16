# Model quality tiers

Registry snapshot: 2026-12-16. This document mirrors `backend/app/registry/quality.json`.

## Eligibility policy

| User requirement | Minimum tier |
|---|---|
| Must stay frontier | frontier |
| Good enough is fine | adequate |
| Cheapest that works | basic |

F = frontier; A = adequate; B = basic; X = unsupported; U = unverified (not automatically eligible). Price does not determine quality. Technical limits are checked separately.

## Model-by-task matrix

| Model | Chat | Extraction | Summarisation | Code | RAG | Agentic |
|---|---|---|---|---|---|---|
| `openai/gpt-6.3-astra` | U | U | U | F | U | F |
| `openai/gpt-6.2-sol` | U | U | U | F | U | F |
| `openai/gpt-6.1-terra` | U | U | U | A | U | A |
| `openai/gpt-6-luna` | U | U | U | B | U | B |
| `anthropic/claude-fable-5-2` | U | U | U | F | U | F |
| `anthropic/claude-opus-5-5` | U | U | U | F | U | F |
| `anthropic/claude-sonnet-5-5` | U | U | U | F | U | F |
| `anthropic/claude-haiku-5-5` | U | U | U | A | U | A |
| `google/gemini-4-carbon` | U | U | U | F | U | F |
| `google/gemini-4-neon` | U | U | U | F | U | F |
| `google/gemini-3.1-flash-lite` | U | U | U | U | U | U |
| `deepseek/deepseek-flash` | U | U | U | A | U | A |
| `deepseek/deepseek-v4-pro` | U | U | U | B | U | B |
| `mistral/mistral-large-4` | U | U | U | B | U | B |
| `mistral/mistral-small-2603` | U | U | U | U | U | U |
| `mistral/ministral-14b-2512` | U | U | U | U | U | U |
| `mistral/ministral-8b-2512` | U | U | U | U | U | U |
| `mistral/ministral-3b-2512` | U | U | U | U | U | U |
| `groq/openai/gpt-oss-120b` | A | U | U | A | U | A |
| `groq/openai/gpt-oss-20b` | U | U | U | A | U | B |

## Evidence for each populated placement

The following scores and links are inherited from the previous registry audit, not independently rechecked in this revision. Thresholds are project judgments, not benchmark certifications. Scores from different benchmarks are not directly comparable.

### openai/gpt-6.3-astra

- **code generation — frontier**: Terminal-Bench 4.0 68.69% (Vals AI, mini-SWE-agent, updated 2026-12-09). Sources: <https://www.vals.ai/benchmarks/terminal-bench-4>
- **agentic/multi-step — frontier**: Terminal-Bench 4.0 68.69% (Vals AI, mini-SWE-agent, updated 2026-12-09). Sources: <https://www.vals.ai/benchmarks/terminal-bench-4>

### openai/gpt-6.2-sol

- **code generation — frontier**: Terminal-Bench 4.0 60.61% (Vals AI, mini-SWE-agent, updated 2026-12-09). Sources: <https://www.vals.ai/benchmarks/terminal-bench-4>
- **agentic/multi-step — frontier**: Terminal-Bench 4.0 60.61% (Vals AI, mini-SWE-agent, updated 2026-12-09). Sources: <https://www.vals.ai/benchmarks/terminal-bench-4>

### openai/gpt-6.1-terra

- **code generation — adequate**: Terminal-Bench 4.0 49.49% (Vals AI, mini-SWE-agent, updated 2026-12-09). Sources: <https://www.vals.ai/benchmarks/terminal-bench-4>
- **agentic/multi-step — adequate**: Terminal-Bench 4.0 49.49% (Vals AI, mini-SWE-agent, updated 2026-12-09). Sources: <https://www.vals.ai/benchmarks/terminal-bench-4>

### openai/gpt-6-luna

- **code generation — basic**: Terminal-Bench 4.0 13.64% (Vals AI, mini-SWE-agent, updated 2026-12-09). Sources: <https://www.vals.ai/benchmarks/terminal-bench-4>
- **agentic/multi-step — basic**: Terminal-Bench 4.0 13.64% (Vals AI, mini-SWE-agent, updated 2026-12-09). Sources: <https://www.vals.ai/benchmarks/terminal-bench-4>

### anthropic/claude-fable-5-2

- **code generation — frontier**: Terminal-Bench 4.0 65.15% (Vals AI, mini-SWE-agent, updated 2026-12-09). Sources: <https://www.vals.ai/benchmarks/terminal-bench-4>
- **agentic/multi-step — frontier**: Terminal-Bench 4.0 65.15% (Vals AI, mini-SWE-agent, updated 2026-12-09). Sources: <https://www.vals.ai/benchmarks/terminal-bench-4>

### anthropic/claude-opus-5-5

- **code generation — frontier**: Terminal-Bench 4.0 65.15% (Vals AI, mini-SWE-agent, updated 2026-12-09). Sources: <https://www.vals.ai/benchmarks/terminal-bench-4>
- **agentic/multi-step — frontier**: Terminal-Bench 4.0 65.15% (Vals AI, mini-SWE-agent, updated 2026-12-09). Sources: <https://www.vals.ai/benchmarks/terminal-bench-4>

### anthropic/claude-sonnet-5-5

- **code generation — frontier**: Terminal-Bench 4.0 64.14% (Vals AI, mini-SWE-agent, updated 2026-12-09). Sources: <https://www.vals.ai/benchmarks/terminal-bench-4>
- **agentic/multi-step — frontier**: Terminal-Bench 4.0 64.14% (Vals AI, mini-SWE-agent, updated 2026-12-09). Sources: <https://www.vals.ai/benchmarks/terminal-bench-4>

### anthropic/claude-haiku-5-5

- **code generation — adequate**: Terminal-Bench 4.0 36.36% (Vals AI, mini-SWE-agent, updated 2026-12-09). Sources: <https://www.vals.ai/benchmarks/terminal-bench-4>
- **agentic/multi-step — adequate**: Terminal-Bench 4.0 36.36% (Vals AI, mini-SWE-agent, updated 2026-12-09). Sources: <https://www.vals.ai/benchmarks/terminal-bench-4>

### google/gemini-4-carbon

- **code generation — frontier**: Terminal-Bench 4.0 63.13% (Vals AI, mini-SWE-agent, updated 2026-12-09). Sources: <https://www.vals.ai/benchmarks/terminal-bench-4>
- **agentic/multi-step — frontier**: Terminal-Bench 4.0 63.13% (Vals AI, mini-SWE-agent, updated 2026-12-09). Sources: <https://www.vals.ai/benchmarks/terminal-bench-4>

### google/gemini-4-neon

- **code generation — frontier**: Terminal-Bench 4.0 61.62% (Vals AI, mini-SWE-agent, updated 2026-12-09). Sources: <https://www.vals.ai/benchmarks/terminal-bench-4>
- **agentic/multi-step — frontier**: Terminal-Bench 4.0 61.62% (Vals AI, mini-SWE-agent, updated 2026-12-09). Sources: <https://www.vals.ai/benchmarks/terminal-bench-4>

### google/gemini-3.1-flash-lite

No task-specific evidence recorded. All tasks remain unverified.

### deepseek/deepseek-flash

- **code generation — adequate**: WebDev 3D score 1740 at Max effort; local adequate threshold 1700 for this narrow coding proxy. Sources: <https://arena.ai/leaderboard/code/3d>
- **agentic/multi-step — adequate**: Agent Arena rank 27/78 at Max effort; local adequate threshold top half. Snapshot matches current API alias. Sources: <https://arena.ai/leaderboard/agent/models/deepseek-v4.1-flash-20261214-max-tp2u>

### deepseek/deepseek-v4-pro

- **code generation — basic**: Terminal-Bench 4.0 14.14% (Vals AI, mini-SWE-agent, updated 2026-12-09). Sources: <https://www.vals.ai/benchmarks/terminal-bench-4>
- **agentic/multi-step — basic**: Terminal-Bench 4.0 14.14% (Vals AI, mini-SWE-agent, updated 2026-12-09). Sources: <https://www.vals.ai/benchmarks/terminal-bench-4>

### mistral/mistral-large-4

- **code generation — basic**: Terminal-Bench 4.0 26.26% (Vals AI, mini-SWE-agent, updated 2026-12-09). Sources: <https://www.vals.ai/benchmarks/terminal-bench-4>
- **agentic/multi-step — basic**: Terminal-Bench 4.0 26.26% (Vals AI, mini-SWE-agent, updated 2026-12-09). Sources: <https://www.vals.ai/benchmarks/terminal-bench-4>

### mistral/mistral-small-2603

No task-specific evidence recorded. All tasks remain unverified.

### mistral/ministral-14b-2512

No task-specific evidence recorded. All tasks remain unverified.

### mistral/ministral-8b-2512

No task-specific evidence recorded. All tasks remain unverified.

### mistral/ministral-3b-2512

No task-specific evidence recorded. All tasks remain unverified.

### groq/openai/gpt-oss-120b

- **code generation — adequate**: SWE-bench Verified: 62.4% at high reasoning. Local policy: >=60 adequate, 50–59.9 basic; task proxy, not workload guarantee. Sources: <https://deploymentsafety.openai.com/gpt-oss/full-evaluations>
- **agentic/multi-step — adequate**: Tau-Bench Retail: 67.8% at high reasoning. Local policy: >=60 adequate, 50–59.9 basic; task proxy, not workload guarantee. Sources: <https://deploymentsafety.openai.com/gpt-oss/full-evaluations>
- **chat — adequate**: Text Arena 1352, rank 227/427 on Nov 22 2026. Local adequate threshold 1350; not frontier. Sources: <https://arena.ai/leaderboard/chat/text/models/gpt-oss-120b-qudo>

### groq/openai/gpt-oss-20b

- **code generation — adequate**: SWE-bench Verified: 60.7% at high reasoning. Local policy: >=60 adequate, 50–59.9 basic; task proxy, not workload guarantee. Sources: <https://deploymentsafety.openai.com/gpt-oss/full-evaluations>
- **agentic/multi-step — basic**: Tau-Bench Retail: 54.8% at high reasoning. Local policy: >=60 adequate, 50–59.9 basic; task proxy, not workload guarantee. Sources: <https://deploymentsafety.openai.com/gpt-oss/full-evaluations>

## Method and limitations

- Terminal-Bench 4.0 policy: frontier >=55%, adequate >=30% and <55%, basic >=10% and <30%, unsupported <10%. This is a narrow coding/agentic proxy.
- Other benchmark thresholds are stated in the individual evidence entries. They are provisional and not calibrated against Terminal-Bench.
- Missing evidence is not evidence of poor performance. Do not infer extraction, summarisation or RAG quality from coding scores.
- Reasoning effort, model snapshot, hosting and evaluation harness can change results. Validate on representative customer prompts before migrating.
- Rank eligible scenarios by cost; no industry-specific rankings or arbitrary intelligence scores.
- This is an incomplete evidence audit: source links, model identities and benchmark values need independent verification before submission.

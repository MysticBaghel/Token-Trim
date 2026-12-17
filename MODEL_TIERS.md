# Model quality tiers

Registry snapshot: 2026-12-17. This document mirrors `backend/app/registry/quality.json`.

## Eligibility policy

| User requirement | Minimum tier |
|---|---|
| Must stay frontier | frontier |
| Good enough is fine | adequate |
| Cheapest that works | basic |

F = frontier; A = adequate; B = basic; X = unsupported; U = unverified (not automatically eligible). Price does not determine quality. Technical limits are checked separately.

## Source and thresholds

Scores come from the public BenchLM BenchAlign v5 leaderboard (snapshot 2026-12-16, retrieved 2026-12-17). Each task is mapped to one BenchLM category:

| Task | BenchLM field | Why this proxy |
|---|---|---|
| chat | BenchAlign overall | Broad conversation quality is closest to the aggregate benchmark score. |
| classification/extraction | Instruction Following | Structured extraction is primarily an instruction-adherence task. |
| summarisation | Knowledge | Comprehension and factual retention are the main failure modes in summaries. |
| code generation | Coding | Public coding benchmark category. |
| RAG/Q&A | Knowledge | Knowledge and factuality are the closest aggregate proxy for grounded answers. |
| agentic/multi-step | Agentic | Public agent/tool-use benchmark category. |

Local tier bands: frontier >= 85, adequate >= 70, basic >= 50, unsupported < 50. These are project judgments, not benchmark certifications. Scores from different tasks are not directly comparable. BenchLM aggregates third-party benchmarks and is a proxy, not a guarantee for a specific workload.

## Model-by-task matrix

| Model | Chat | Extraction | Summarisation | Code | RAG | Agentic |
|---|---|---|---|---|---|---|
| `openai/gpt-6.3-astra` | F | F | F | F | F | F |
| `openai/gpt-6.2-sol` | F | A | A | A | A | F |
| `openai/gpt-6.1-terra` | A | A | A | A | A | A |
| `openai/gpt-6-luna` | B | B | B | B | B | B |
| `anthropic/claude-fable-5-2` | F | F | F | F | F | F |
| `anthropic/claude-opus-5-5` | A | A | A | F | A | F |
| `anthropic/claude-sonnet-5-5` | A | B | B | F | B | A |
| `anthropic/claude-haiku-5-5` | B | B | B | B | B | B |
| `google/gemini-4-carbon` | F | A | A | F | A | F |
| `google/gemini-4-neon` | F | F | F | F | F | F |
| `google/gemini-3.1-flash-lite` | X | X | X | X | X | X |
| `deepseek/deepseek-flash` | A | U | U | F | U | A |
| `deepseek/deepseek-v4-pro` | B | B | B | B | B | B |
| `mistral/mistral-large-4` | B | B | X | B | X | B |
| `mistral/mistral-small-2603` | U | U | U | U | U | U |
| `mistral/ministral-14b-2512` | U | U | U | U | U | U |
| `mistral/ministral-8b-2512` | U | U | U | U | U | U |
| `mistral/ministral-3b-2512` | U | U | U | U | U | U |
| `groq/openai/gpt-oss-120b` | X | X | X | X | X | X |
| `groq/openai/gpt-oss-20b` | X | U | X | X | X | X |

## Evidence for each placement

Every row below points to the BenchLM model page that supplied the score. The reason string mirrors the registry and carries the same bands.

### openai/gpt-6.3-astra

- **chat — frontier**: BenchLM BenchAlign overall score 94.7/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gpt-6-3-astra>
- **classification/extraction — frontier**: BenchLM Instruction Following score 88.7/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gpt-6-3-astra>
- **summarisation — frontier**: BenchLM Knowledge score 87.3/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gpt-6-3-astra>
- **code generation — frontier**: BenchLM Coding score 96.1/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gpt-6-3-astra>
- **RAG/Q&A — frontier**: BenchLM Knowledge score 87.3/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gpt-6-3-astra>
- **agentic/multi-step — frontier**: BenchLM Agentic score 93.4/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gpt-6-3-astra>

### openai/gpt-6.2-sol

- **chat — frontier**: BenchLM BenchAlign overall score 85.6/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gpt-6-2-sol>
- **classification/extraction — adequate**: BenchLM Instruction Following score 76.7/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gpt-6-2-sol>
- **summarisation — adequate**: BenchLM Knowledge score 83/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gpt-6-2-sol>
- **code generation — adequate**: BenchLM Coding score 82.5/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gpt-6-2-sol>
- **RAG/Q&A — adequate**: BenchLM Knowledge score 83/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gpt-6-2-sol>
- **agentic/multi-step — frontier**: BenchLM Agentic score 87.1/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gpt-6-2-sol>

### openai/gpt-6.1-terra

- **chat — adequate**: BenchLM BenchAlign overall score 80.8/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gpt-6-1-terra>
- **classification/extraction — adequate**: BenchLM Instruction Following score 73.3/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gpt-6-1-terra>
- **summarisation — adequate**: BenchLM Knowledge score 75.9/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gpt-6-1-terra>
- **code generation — adequate**: BenchLM Coding score 80.6/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gpt-6-1-terra>
- **RAG/Q&A — adequate**: BenchLM Knowledge score 75.9/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gpt-6-1-terra>
- **agentic/multi-step — adequate**: BenchLM Agentic score 83.1/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gpt-6-1-terra>

### openai/gpt-6-luna

- **chat — basic**: BenchLM BenchAlign overall score 61.3/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gpt-6-luna>
- **classification/extraction — basic**: BenchLM Instruction Following score 57.2/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gpt-6-luna>
- **summarisation — basic**: BenchLM Knowledge score 63/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gpt-6-luna>
- **code generation — basic**: BenchLM Coding score 62.5/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gpt-6-luna>
- **RAG/Q&A — basic**: BenchLM Knowledge score 63/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gpt-6-luna>
- **agentic/multi-step — basic**: BenchLM Agentic score 63.3/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gpt-6-luna>

### anthropic/claude-fable-5-2

- **chat — frontier**: BenchLM BenchAlign overall score 93.2/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/claude-fable-5-2>
- **classification/extraction — frontier**: BenchLM Instruction Following score 87.7/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/claude-fable-5-2>
- **summarisation — frontier**: BenchLM Knowledge score 92.1/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/claude-fable-5-2>
- **code generation — frontier**: BenchLM Coding score 92.4/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/claude-fable-5-2>
- **RAG/Q&A — frontier**: BenchLM Knowledge score 92.1/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/claude-fable-5-2>
- **agentic/multi-step — frontier**: BenchLM Agentic score 92.8/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/claude-fable-5-2>

### anthropic/claude-opus-5-5

- **chat — adequate**: BenchLM BenchAlign overall score 82.4/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/claude-opus-5-5>
- **classification/extraction — adequate**: BenchLM Instruction Following score 76/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/claude-opus-5-5>
- **summarisation — adequate**: BenchLM Knowledge score 71.8/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/claude-opus-5-5>
- **code generation — frontier**: BenchLM Coding score 87.6/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/claude-opus-5-5>
- **RAG/Q&A — adequate**: BenchLM Knowledge score 71.8/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/claude-opus-5-5>
- **agentic/multi-step — frontier**: BenchLM Agentic score 87/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/claude-opus-5-5>

### anthropic/claude-sonnet-5-5

- **chat — adequate**: BenchLM BenchAlign overall score 77.4/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/claude-sonnet-5-5>
- **classification/extraction — basic**: BenchLM Instruction Following score 69.7/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/claude-sonnet-5-5>
- **summarisation — basic**: BenchLM Knowledge score 63.1/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/claude-sonnet-5-5>
- **code generation — frontier**: BenchLM Coding score 86/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/claude-sonnet-5-5>
- **RAG/Q&A — basic**: BenchLM Knowledge score 63.1/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/claude-sonnet-5-5>
- **agentic/multi-step — adequate**: BenchLM Agentic score 81.3/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/claude-sonnet-5-5>

### anthropic/claude-haiku-5-5

- **chat — basic**: BenchLM BenchAlign overall score 63.2/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/claude-haiku-5-5>
- **classification/extraction — basic**: BenchLM Instruction Following score 58.1/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/claude-haiku-5-5>
- **summarisation — basic**: BenchLM Knowledge score 50.2/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/claude-haiku-5-5>
- **code generation — basic**: BenchLM Coding score 66.9/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/claude-haiku-5-5>
- **RAG/Q&A — basic**: BenchLM Knowledge score 50.2/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/claude-haiku-5-5>
- **agentic/multi-step — basic**: BenchLM Agentic score 68.1/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/claude-haiku-5-5>

### google/gemini-4-carbon

- **chat — frontier**: BenchLM BenchAlign overall score 88.6/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gemini-4-carbon>
- **classification/extraction — adequate**: BenchLM Instruction Following score 82.9/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gemini-4-carbon>
- **summarisation — adequate**: BenchLM Knowledge score 83.6/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gemini-4-carbon>
- **code generation — frontier**: BenchLM Coding score 91.8/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gemini-4-carbon>
- **RAG/Q&A — adequate**: BenchLM Knowledge score 83.6/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gemini-4-carbon>
- **agentic/multi-step — frontier**: BenchLM Agentic score 88.8/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gemini-4-carbon>

### google/gemini-4-neon

- **chat — frontier**: BenchLM BenchAlign overall score 92.5/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gemini-4-neon>
- **classification/extraction — frontier**: BenchLM Instruction Following score 87.5/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gemini-4-neon>
- **summarisation — frontier**: BenchLM Knowledge score 88.5/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gemini-4-neon>
- **code generation — frontier**: BenchLM Coding score 92.4/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gemini-4-neon>
- **RAG/Q&A — frontier**: BenchLM Knowledge score 88.5/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gemini-4-neon>
- **agentic/multi-step — frontier**: BenchLM Agentic score 92.2/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gemini-4-neon>

### google/gemini-3.1-flash-lite

- **chat — unsupported**: BenchLM BenchAlign overall score 42.5/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gemini-3-1-flash-lite>
- **classification/extraction — unsupported**: BenchLM Instruction Following score 39.4/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gemini-3-1-flash-lite>
- **summarisation — unsupported**: BenchLM Knowledge score 48.2/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gemini-3-1-flash-lite>
- **code generation — unsupported**: BenchLM Coding score 40.7/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gemini-3-1-flash-lite>
- **RAG/Q&A — unsupported**: BenchLM Knowledge score 48.2/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gemini-3-1-flash-lite>
- **agentic/multi-step — unsupported**: BenchLM Agentic score 40.8/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gemini-3-1-flash-lite>

### deepseek/deepseek-flash

- **chat — adequate**: BenchLM BenchAlign overall score 78.0/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/deepseek-v4-1-flash-1214>
- **code generation — frontier**: BenchLM Coding score 85.9/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/deepseek-v4-1-flash-1214>
- **agentic/multi-step — adequate**: BenchLM Agentic score 74.2/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/deepseek-v4-1-flash-1214>

### deepseek/deepseek-v4-pro

- **chat — basic**: BenchLM BenchAlign overall score 61.5/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/deepseek-v4-pro>
- **classification/extraction — basic**: BenchLM Instruction Following score 56.6/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/deepseek-v4-pro>
- **summarisation — basic**: BenchLM Knowledge score 59.9/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/deepseek-v4-pro>
- **code generation — basic**: BenchLM Coding score 57.8/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/deepseek-v4-pro>
- **RAG/Q&A — basic**: BenchLM Knowledge score 59.9/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/deepseek-v4-pro>
- **agentic/multi-step — basic**: BenchLM Agentic score 61.3/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/deepseek-v4-pro>

### mistral/mistral-large-4

- **chat — basic**: BenchLM BenchAlign overall score 55.9/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/mistral-large-4>
- **classification/extraction — basic**: BenchLM Instruction Following score 52.8/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/mistral-large-4>
- **summarisation — unsupported**: BenchLM Knowledge score 47.4/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/mistral-large-4>
- **code generation — basic**: BenchLM Coding score 61.5/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/mistral-large-4>
- **RAG/Q&A — unsupported**: BenchLM Knowledge score 47.4/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/mistral-large-4>
- **agentic/multi-step — basic**: BenchLM Agentic score 54.7/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/mistral-large-4>

### mistral/mistral-small-2603

No task-specific benchmark evidence recorded. All tasks remain unverified and this model is never auto-recommended.

### mistral/ministral-14b-2512

No task-specific benchmark evidence recorded. All tasks remain unverified and this model is never auto-recommended.

### mistral/ministral-8b-2512

No task-specific benchmark evidence recorded. All tasks remain unverified and this model is never auto-recommended.

### mistral/ministral-3b-2512

No task-specific benchmark evidence recorded. All tasks remain unverified and this model is never auto-recommended.

### groq/openai/gpt-oss-120b

- **chat — unsupported**: BenchLM BenchAlign overall score 36.8/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gpt-oss-120b>
- **classification/extraction — unsupported**: BenchLM Instruction Following score 32.6/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gpt-oss-120b>
- **summarisation — unsupported**: BenchLM Knowledge score 36.8/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gpt-oss-120b>
- **code generation — unsupported**: BenchLM Coding score 40.1/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gpt-oss-120b>
- **RAG/Q&A — unsupported**: BenchLM Knowledge score 36.8/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gpt-oss-120b>
- **agentic/multi-step — unsupported**: BenchLM Agentic score 30.4/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gpt-oss-120b>

### groq/openai/gpt-oss-20b

- **chat — unsupported**: BenchLM BenchAlign overall score 29.6/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gpt-oss-20b>
- **summarisation — unsupported**: BenchLM Knowledge score 29.2/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gpt-oss-20b>
- **code generation — unsupported**: BenchLM Coding score 32.1/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gpt-oss-20b>
- **RAG/Q&A — unsupported**: BenchLM Knowledge score 29.2/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gpt-oss-20b>
- **agentic/multi-step — unsupported**: BenchLM Agentic score 20.6/100 (snapshot 2026-12-16). Local bands: frontier >=85, adequate >=70, basic >=50. Source: <https://benchlm.ai/models/gpt-oss-20b>

## Models left unverified

Mistral Small 4 and the three Ministral 3 models have no public Benchmark rows on BenchLM at this snapshot. They remain selectable and are priced in the registry, but the engine will not auto-recommend them. They can still be added as user-validated alternatives after the user tests them.

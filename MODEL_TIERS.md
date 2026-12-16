
# Model Quality Tiers

## Purpose

TokenTrim recommends cheaper models only when sufficient
evidence indicates that they meet the workload's quality
requirements.

Pricing alone is not used as a measure of model quality.

## Quality Tiers

| Tier | Description |
|---|---|
| Frontier | Strong evidence of leading task performance |
| Adequate | Suitable for typical production workloads |
| Basic | Suitable for simpler, constrained workloads |
| Unsupported | Insufficient evidence or missing capability |

## User Requirements

| Requirement | Minimum Tier |
|---|---|
| Must stay frontier | Frontier |
| Good enough is fine | Adequate |
| Cheapest that works | Basic |

## Task Categories

- General chat
- Classification and extraction
- Summarization
- Code generation
- Retrieval-augmented generation
- Agentic and multi-step workflows

## Evaluation Methodology

Models are evaluated independently for each task category.

Evidence may include public benchmarks, independent
leaderboards, research papers and provider documentation.

A model's performance in one category does not establish
its suitability for another category.

## Research Sources

Candidate sources to evaluate:

- Artificial Analysis: https://artificialanalysis.ai/
- LMArena: https://lmarena.ai/
- SWE-bench: https://www.swebench.com/
- Berkeley Function Calling Leaderboard:
  https://gorilla.cs.berkeley.edu/leaderboard.html
- HELM: https://crfm.stanford.edu/helm/

## Model Evaluations

Pending benchmark verification.

Unverified models are excluded from automatic replacement
recommendations.

## Limitations

Benchmark performance does not guarantee equivalent
performance on a specific production workload.

Users should evaluate recommended models on representative
production data before migration.

## Implementation

Quality data is maintained separately from pricing data in:

backend/app/registry/quality.json

Eligibility checks are implemented in:

backend/app/engine/eligibility.py

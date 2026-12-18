# Task-specific model tiers

The simple calculator checks the selected tier. The advanced audit treats it as a minimum. Basic covers routine requests, Adequate covers everyday production tasks, and Frontier covers demanding cases. Each task has nine distinct candidates. The combined classification/extraction input uses extraction as a compatibility fallback.

These are editorial placements from the project shortlist. Linked benchmarks describe specific test conditions. Provider documentation supports model availability and features only. It cannot establish accuracy on private data. In particular, extraction and classification need labelled examples, and summarisation needs factual checks. Agent benchmark results are specific to the harness. A public score never translates directly into a promised saving.

Each group is ordered by price at the indicated example volume with peak rates and no discounts. Ties use registry ID. For actual comparisons input and output volumes determine the order. A missing reference, outdated observation or model revision change requires review. Edit backend/app/registry/tiers.json for placements and benchmarks.json for observations.

## Chat and customer support

10,000 requests per month with 900 input and 240 billed output tokens each. Arena measures human preference. Check policy accuracy and escalation decisions.

| Tier | Candidate | Intended use | Source | Example / month |
|---|---|---|---|---:|
| Basic | `anthropic/claude-haiku-5-5` | FAQ replies | [Provider docs](https://platform.claude.com/docs/en/models/overview) | $2.10 |
| Basic | `openai/gpt-6-luna` | FAQ replies | [Provider docs](https://developers.openai.com/api/docs/models/gpt-6-luna) | $2.10 |
| Basic | `google/gemini-3.1-flash-lite` | FAQ replies | [Provider docs](https://aistudio.google.com/docs/models/gemini-3.1-flash-lite) | $5.85 |
| Adequate | `openai/gpt-6.1-terra` | Multi-turn troubleshooting | [Provider docs](https://developers.openai.com/api/docs/models/gpt-6.1-terra) | $21.00 |
| Adequate | `anthropic/claude-sonnet-5-5` | Multi-turn troubleshooting | [Provider docs](https://platform.claude.com/docs/en/models/overview) | $42.00 |
| Adequate | `google/gemini-4-neon` | Multi-turn troubleshooting | [Arena Text · Arena · xhigh](https://arena.ai/leaderboard/chat/text) | $63.00 |
| Frontier | `anthropic/claude-opus-5-5` | Policy exceptions and escalation | [Arena Text · Arena · high](https://arena.ai/leaderboard/chat/text) | $84.00 |
| Frontier | `google/gemini-4-carbon` | Policy exceptions and escalation | [Arena Text · Arena · high](https://arena.ai/leaderboard/chat/text) | $84.00 |
| Frontier | `openai/gpt-6.3-astra` | Policy exceptions and escalation | [Arena Text · Arena · max](https://arena.ai/leaderboard/chat/text) | $168.00 |

## Coding and debugging

10,000 requests per month with 2,400 input and 900 billed output tokens each. Terminal-Bench uses different agents. Compare fixes with the same repository tests.

| Tier | Candidate | Intended use | Source | Example / month |
|---|---|---|---|---:|
| Basic | `anthropic/claude-haiku-5-5` | Short functions and tests | [Terminal-Bench 4.1 · Claude Code · max](https://www.tbench.ai/?efforts=all&version=4.1) | $6.90 |
| Basic | `deepseek/deepseek-flash` | Short functions and tests | [Terminal-Bench 4.1 · Claude Code · max](https://www.tbench.ai/?efforts=all&version=4.1) | $18.00 |
| Basic | `google/gemini-3.1-flash-lite` | Short functions and tests | [LiveCodeBench Jan-May 2025 · high](https://deepmind.google/models/model-cards/gemini-3-1-flash-lite/) | $19.50 |
| Adequate | `openai/gpt-6.1-terra` | Repository fixes | [Terminal-Bench 4.1 · Codex · max](https://www.tbench.ai/?efforts=all&version=4.1) | $69.00 |
| Adequate | `anthropic/claude-sonnet-5-5` | Repository fixes | [Terminal-Bench 4.1 · Claude Code · max](https://www.tbench.ai/?efforts=all&version=4.1) | $138.00 |
| Adequate | `openai/gpt-6.2-sol` | Repository fixes | [Terminal-Bench 4.1 · Codex · max](https://www.tbench.ai/?efforts=all&version=4.1) | $138.00 |
| Frontier | `anthropic/claude-opus-5-5` | Multi-file changes and debugging | [Terminal-Bench 4.1 · Claude Code · max](https://www.tbench.ai/?efforts=all&version=4.1) | $276.00 |
| Frontier | `google/gemini-4-carbon` | Multi-file changes and debugging | [Terminal-Bench 4.1 · Antigravity CLI · high](https://www.tbench.ai/?efforts=all&version=4.1) | $276.00 |
| Frontier | `openai/gpt-6.3-astra` | Multi-file changes and debugging | [Terminal-Bench 4.1 · Codex · max](https://www.tbench.ai/?efforts=all&version=4.1) | $552.00 |

## Complex reasoning

10,000 requests per month with 1,500 input and 1,250 billed output tokens each. Science and expert questions cover only part of reasoning. Check each required conclusion.

| Tier | Candidate | Intended use | Source | Example / month |
|---|---|---|---|---:|
| Basic | `groq/openai/gpt-oss-20b` | Short logic problems | [GPQA Diamond · high](https://deploymentsafety.openai.com/gpt-oss/a2) | $7.05 |
| Basic | `groq/openai/gpt-oss-120b` | Short logic problems | [GPQA Diamond · high](https://deploymentsafety.openai.com/gpt-oss/a2) | $13.82 |
| Basic | `google/gemini-3.1-flash-lite` | Short logic problems | [GPQA Diamond · high](https://deepmind.google/models/model-cards/gemini-3-1-flash-lite/) | $22.50 |
| Adequate | `deepseek/deepseek-v4-pro` | Planning with constraints | [Provider docs](https://api-docs.deepseek.com/quick_start/pricing) | $69.30 |
| Adequate | `openai/gpt-6.1-terra` | Planning with constraints | [Provider docs](https://developers.openai.com/api/docs/models/gpt-6.1-terra) | $77.50 |
| Adequate | `openai/gpt-6.2-sol` | Planning with constraints | [Provider docs](https://developers.openai.com/api/docs/models/gpt-6.2-sol) | $155.00 |
| Frontier | `google/gemini-4-carbon` | Multi-step scientific analysis | [Provider docs](https://aistudio.google.com/docs/models/gemini-4-carbon) | $310.00 |
| Frontier | `anthropic/claude-fable-5-2` | Multi-step scientific analysis | [HLE-Diamond Reasoning · max](https://artificialanalysis.ai/evaluations/hle-diamond) | $620.00 |
| Frontier | `openai/gpt-6.3-astra` | Multi-step scientific analysis | [HLE-Diamond Reasoning · max](https://artificialanalysis.ai/evaluations/hle-diamond) | $620.00 |

## Mathematics

10,000 requests per month with 600 input and 1,400 billed output tokens each. For exact answers, check numerical accuracy. Have a reviewer verify proofs separately.

| Tier | Candidate | Intended use | Source | Example / month |
|---|---|---|---|---:|
| Basic | `mistral/ministral-3b-2512` | Arithmetic and algebra | [MATH Maj@1](https://huggingface.co/mistralai/Ministral-3-3B-Instruct-2512) | $2.00 |
| Basic | `mistral/ministral-8b-2512` | Arithmetic and algebra | [MATH Maj@1](https://huggingface.co/mistralai/Ministral-3-3B-Instruct-2512) | $3.00 |
| Basic | `mistral/ministral-14b-2512` | Arithmetic and algebra | [MATH Maj@1](https://huggingface.co/mistralai/Ministral-3-3B-Instruct-2512) | $4.00 |
| Adequate | `groq/openai/gpt-oss-20b` | Contest problems | [AIME 2025 · high](https://deploymentsafety.openai.com/gpt-oss/a2) | $6.06 |
| Adequate | `groq/openai/gpt-oss-120b` | Contest problems | [AIME 2025 · high](https://deploymentsafety.openai.com/gpt-oss/a2) | $11.92 |
| Adequate | `google/gemini-3.1-flash-lite` | Contest problems | [Provider docs](https://aistudio.google.com/docs/models/gemini-3.1-flash-lite) | $22.50 |
| Frontier | `google/gemini-4-neon` | Proofs and research problems | [RiemannBench](https://deepmind.google/models/model-cards/gemini-4-neon/) | $228.00 |
| Frontier | `google/gemini-4-carbon` | Proofs and research problems | [RiemannBench](https://deepmind.google/models/model-cards/gemini-4-carbon/) | $304.00 |
| Frontier | `openai/gpt-6.3-astra` | Proofs and research problems | [Provider docs](https://developers.openai.com/api/docs/models/gpt-6.3-astra) | $608.00 |

## Summarisation

10,000 requests per month with 5,200 input and 380 billed output tokens each. Long-context tests are indirect. Count omissions and claims unsupported by the source.

| Tier | Candidate | Intended use | Source | Example / month |
|---|---|---|---|---:|
| Basic | `anthropic/claude-haiku-5-5` | Short recaps | [Provider docs](https://platform.claude.com/docs/en/models/overview) | $7.10 |
| Basic | `openai/gpt-6-luna` | Short recaps | [Provider docs](https://developers.openai.com/api/docs/models/gpt-6-luna) | $7.10 |
| Basic | `google/gemini-3.1-flash-lite` | Short recaps | [Provider docs](https://aistudio.google.com/docs/models/gemini-3.1-flash-lite) | $18.70 |
| Adequate | `mistral/mistral-small-2603` | Meeting notes and action items | [AA-LCR · high](https://huggingface.co/mistralai/Mistral-Small-4-119B-2603) | $10.08 |
| Adequate | `openai/gpt-6.1-terra` | Meeting notes and action items | [Provider docs](https://developers.openai.com/api/docs/models/gpt-6.1-terra) | $71.00 |
| Adequate | `anthropic/claude-sonnet-5-5` | Meeting notes and action items | [Provider docs](https://platform.claude.com/docs/en/models/overview) | $142.00 |
| Frontier | `google/gemini-4-neon` | Multi-document synthesis | [Provider docs](https://aistudio.google.com/docs/models/gemini-4-neon) | $213.00 |
| Frontier | `anthropic/claude-opus-5-5` | Multi-document synthesis | [Provider docs](https://platform.claude.com/docs/en/models/overview) | $284.00 |
| Frontier | `google/gemini-4-carbon` | Multi-document synthesis | [GraphWalks BFS 256k-1M F1](https://deepmind.google/models/model-cards/gemini-4-carbon/) | $284.00 |

## Information extraction

10,000 requests per month with 3,200 input and 170 billed output tokens each. Check exact field matches and missing values. Valid JSON can still contain incorrect facts.

| Tier | Candidate | Intended use | Source | Example / month |
|---|---|---|---|---:|
| Basic | `openai/gpt-6-luna` | Simple fields | [Provider docs](https://developers.openai.com/api/docs/models/gpt-6-luna) | $4.05 |
| Basic | `google/gemini-3.1-flash-lite` | Simple fields | [Provider docs](https://aistudio.google.com/docs/models/gemini-3.1-flash-lite) | $10.55 |
| Basic | `deepseek/deepseek-flash` | Simple fields | [Provider docs](https://api-docs.deepseek.com/quick_start/pricing) | $11.64 |
| Adequate | `openai/gpt-6.1-terra` | Nested records | [Provider docs](https://developers.openai.com/api/docs/models/gpt-6.1-terra) | $40.50 |
| Adequate | `deepseek/deepseek-v4-pro` | Nested records | [Provider docs](https://api-docs.deepseek.com/quick_start/pricing) | $48.97 |
| Adequate | `openai/gpt-6.2-sol` | Nested records | [Provider docs](https://developers.openai.com/api/docs/models/gpt-6.2-sol) | $81.00 |
| Frontier | `google/gemini-4-neon` | Conflicting fields across documents | [Provider docs](https://aistudio.google.com/docs/models/gemini-4-neon) | $121.50 |
| Frontier | `google/gemini-4-carbon` | Conflicting fields across documents | [Provider docs](https://aistudio.google.com/docs/models/gemini-4-carbon) | $162.00 |
| Frontier | `openai/gpt-6.3-astra` | Conflicting fields across documents | [Provider docs](https://developers.openai.com/api/docs/models/gpt-6.3-astra) | $324.00 |

## Classification

10,000 requests per month with 480 input and 20 billed output tokens each. Compare macro-F1 and recall on rare labels. Check costly misclassifications separately.

| Tier | Candidate | Intended use | Source | Example / month |
|---|---|---|---|---:|
| Basic | `anthropic/claude-haiku-5-5` | Intent and sentiment | [Provider docs](https://platform.claude.com/docs/en/models/overview) | $0.58 |
| Basic | `openai/gpt-6-luna` | Intent and sentiment | [Provider docs](https://developers.openai.com/api/docs/models/gpt-6-luna) | $0.58 |
| Basic | `groq/openai/gpt-oss-20b` | Intent and sentiment | [Provider docs](https://console.groq.com/docs/reasoning) | $0.89 |
| Adequate | `google/gemini-3.1-flash-lite` | Multi-label routing | [Provider docs](https://aistudio.google.com/docs/models/gemini-3.1-flash-lite) | $1.50 |
| Adequate | `deepseek/deepseek-flash` | Multi-label routing | [Provider docs](https://api-docs.deepseek.com/quick_start/pricing) | $1.68 |
| Adequate | `openai/gpt-6.1-terra` | Multi-label routing | [Provider docs](https://developers.openai.com/api/docs/models/gpt-6.1-terra) | $5.80 |
| Frontier | `openai/gpt-6.2-sol` | Ambiguous or rare categories | [Provider docs](https://developers.openai.com/api/docs/models/gpt-6.2-sol) | $11.60 |
| Frontier | `google/gemini-4-neon` | Ambiguous or rare categories | [Provider docs](https://aistudio.google.com/docs/models/gemini-4-neon) | $17.40 |
| Frontier | `google/gemini-4-carbon` | Ambiguous or rare categories | [Provider docs](https://aistudio.google.com/docs/models/gemini-4-carbon) | $23.20 |

## Creative writing

10,000 requests per month with 700 input and 1,100 billed output tokens each. Arena reflects reader preference. Blind-test the drafts against your own style brief.

| Tier | Candidate | Intended use | Source | Example / month |
|---|---|---|---|---:|
| Basic | `anthropic/claude-haiku-5-5` | Headlines and captions | [Provider docs](https://platform.claude.com/docs/en/models/overview) | $6.20 |
| Basic | `openai/gpt-6-luna` | Headlines and captions | [Provider docs](https://developers.openai.com/api/docs/models/gpt-6-luna) | $6.20 |
| Basic | `google/gemini-3.1-flash-lite` | Headlines and captions | [Provider docs](https://aistudio.google.com/docs/models/gemini-3.1-flash-lite) | $18.25 |
| Adequate | `openai/gpt-6.1-terra` | Campaign drafts | [Provider docs](https://developers.openai.com/api/docs/models/gpt-6.1-terra) | $62.00 |
| Adequate | `anthropic/claude-sonnet-5-5` | Campaign drafts | [Provider docs](https://platform.claude.com/docs/en/models/overview) | $124.00 |
| Adequate | `google/gemini-4-neon` | Campaign drafts | [Arena Text/creative-writing · Arena · xhigh](https://arena.ai/leaderboard/chat/text/creative-writing) | $186.00 |
| Frontier | `google/gemini-4-carbon` | Long-form narrative and voice | [Arena Text/creative-writing · Arena · high](https://arena.ai/leaderboard/chat/text/creative-writing) | $248.00 |
| Frontier | `anthropic/claude-fable-5-2` | Long-form narrative and voice | [Arena Text/creative-writing · Arena · max](https://arena.ai/leaderboard/chat/text/creative-writing) | $496.00 |
| Frontier | `openai/gpt-6.3-astra` | Long-form narrative and voice | [Arena Text/creative-writing · Arena · max](https://arena.ai/leaderboard/chat/text/creative-writing) | $496.00 |

## RAG and long-context Q&A

10,000 requests per month with 6,200 input and 350 billed output tokens each. Keep retrieval fixed. Check whether each citation actually supports the answer.

| Tier | Candidate | Intended use | Source | Example / month |
|---|---|---|---|---:|
| Basic | `anthropic/claude-haiku-5-5` | Single-source lookup | [Provider docs](https://platform.claude.com/docs/en/models/overview) | $7.95 |
| Basic | `mistral/mistral-small-2603` | Single-source lookup | [AA-LCR · high](https://huggingface.co/mistralai/Mistral-Small-4-119B-2603) | $11.40 |
| Basic | `google/gemini-3.1-flash-lite` | Single-source lookup | [MRCR v2 8-needle 128k average · high](https://deepmind.google/models/model-cards/gemini-3-1-flash-lite/) | $20.75 |
| Adequate | `openai/gpt-6.1-terra` | Answers across passages | [Provider docs](https://developers.openai.com/api/docs/models/gpt-6.1-terra) | $79.50 |
| Adequate | `anthropic/claude-sonnet-5-5` | Answers across passages | [Provider docs](https://platform.claude.com/docs/en/models/overview) | $159.00 |
| Adequate | `google/gemini-4-neon` | Answers across passages | [Provider docs](https://aistudio.google.com/docs/models/gemini-4-neon) | $238.50 |
| Frontier | `anthropic/claude-opus-5-5` | Conflicting sources and citations | [Provider docs](https://platform.claude.com/docs/en/models/overview) | $318.00 |
| Frontier | `google/gemini-4-carbon` | Conflicting sources and citations | [GraphWalks BFS 256k-1M F1](https://deepmind.google/models/model-cards/gemini-4-carbon/) | $318.00 |
| Frontier | `openai/gpt-6.3-astra` | Conflicting sources and citations | [Provider docs](https://developers.openai.com/api/docs/models/gpt-6.3-astra) | $636.00 |

## Tool calling and agents

10,000 requests per month with 2,800 input and 750 billed output tokens each. Terminal tasks are a proxy. Measure end-to-end completion and invalid tool calls.

| Tier | Candidate | Intended use | Source | Example / month |
|---|---|---|---|---:|
| Basic | `anthropic/claude-haiku-5-5` | Single tool calls | [Terminal-Bench 4.1 · Claude Code · max](https://www.tbench.ai/?efforts=all&version=4.1) | $6.55 |
| Basic | `deepseek/deepseek-flash` | Single tool calls | [Terminal-Bench 4.1 · Claude Code · max](https://www.tbench.ai/?efforts=all&version=4.1) | $17.40 |
| Basic | `google/gemini-3.1-flash-lite` | Single tool calls | [Provider docs](https://aistudio.google.com/docs/models/gemini-3.1-flash-lite) | $18.25 |
| Adequate | `deepseek/deepseek-v4-pro` | Multi-step workflows | [Toolathlon-Verified](https://huggingface.co/deepseek-ai/DeepSeek-V4-Pro-0813) | $66.66 |
| Adequate | `anthropic/claude-sonnet-5-5` | Multi-step workflows | [Terminal-Bench 4.1 · Claude Code · max](https://www.tbench.ai/?efforts=all&version=4.1) | $131.00 |
| Adequate | `openai/gpt-6.2-sol` | Multi-step workflows | [Terminal-Bench 4.1 · Codex · max](https://www.tbench.ai/?efforts=all&version=4.1) | $131.00 |
| Frontier | `google/gemini-4-neon` | Recovery from failed actions | [AutomationBench](https://deepmind.google/models/model-cards/gemini-4-neon/) | $196.50 |
| Frontier | `google/gemini-4-carbon` | Recovery from failed actions | [Terminal-Bench 4.1 · Antigravity CLI · high](https://www.tbench.ai/?efforts=all&version=4.1) | $262.00 |
| Frontier | `openai/gpt-6.3-astra` | Recovery from failed actions | [Terminal-Bench 4.1 · Codex · max](https://www.tbench.ai/?efforts=all&version=4.1) | $524.00 |

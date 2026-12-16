# Pricing sources

Checked 2026-12-16. 17 of 20 entries are confirmed from official pages; the rest are marked secondary. USD per 1M text tokens, standard global rates. "—" means the discount is disabled here, not that it is free.
"official" = read from the provider's page or a search excerpt of it. "secondary" = third-party page; confirm before submission.

| Model | Input | Output | Cache read | Cache write | Batch in / out | Context / max output | Source | Notes |
|---|---|---|---|---|---|---|---|---|
| `openai/gpt-6.3-astra` | 8 | 40 | 0.4 | 10 | 4 / 20 | ? / ? | [official](https://developers.openai.com/api/docs/pricing) | Cache write is the 30-minute rate. Token limits unverified, so never auto-recommended. |
| `openai/gpt-6.2-sol` | 2 | 10 | 0.1 | 2.5 | 1 / 5 | ? / ? | [official](https://developers.openai.com/api/docs/pricing) | Cache write is the 30-minute rate. Token limits unverified, so never auto-recommended. |
| `openai/gpt-6.1-terra` | 1 | 5 | 0.05 | 1.25 | 0.5 / 2.5 | 1050000 / 128000 | [official](https://developers.openai.com/api/docs/pricing) | Cache write is the 30-minute rate. Context and output limits from LiteLLM docs, not the OpenAI pricing page. |
| `openai/gpt-6-luna` | 0.1 | 0.5 | 0.01 | 0.125 | 0.05 / 0.25 | 1050000 / 128000 | [official](https://developers.openai.com/api/docs/pricing) | Cache write is the 30-minute rate. Context and output limits from LiteLLM docs, not the OpenAI pricing page. |
| `anthropic/claude-fable-5-2` | 8 | 40 | 0.2 | 10 | 4 / 20 | 1000000 / 128000 | [secondary](https://platform.claude.com/docs/en/about-claude/pricing) | Rates match several third-party pages; confirm on the official page. |
| `anthropic/claude-opus-5-5` | 4 | 20 | 0.2 | 5 | 2 / 10 | 1000000 / 128000 | [official](https://platform.claude.com/docs/en/about-claude/pricing) |  |
| `anthropic/claude-sonnet-5-5` | 2 | 10 | 0.1 | 2.5 | 1 / 5 | 1000000 / 128000 | [official](https://platform.claude.com/docs/en/about-claude/pricing) |  |
| `anthropic/claude-haiku-5-5` | 0.1 | 0.5 | 0.01 | 0.125 | 0.05 / 0.25 | 1000000 / 128000 | [official](https://platform.claude.com/docs/en/about-claude/pricing) |  |
| `google/gemini-4-carbon` | 4 | 20 | 0.2 | — | 2 / 10 | 1000000 / ? | [secondary](https://www.morphllm.com/gemini-api-pricing) | Cache rate seen on the official page; other rates from a third-party check of it. Implicit caching only. Output limit unverified. |
| `google/gemini-4-neon` | 3 | 15 | 0.15 | — | — | 1000000 / ? | [secondary](https://www.morphllm.com/gemini-api-pricing) | Batch disabled: not confirmed on an official page. Output limit unverified. |
| `google/gemini-3.1-flash-lite` | 0.25 | 1.5 | — | — | 0.125 / 0.75 | ? / ? | [official](https://ai.google.dev/gemini-api/docs/pricing) | Cache disabled: storage fees are not modeled. Token limits unverified. |
| `deepseek/deepseek-flash` | 0.15 | 0.6 | 0.003 | — | — | 1000000 / 384000 | [official](https://api-docs.deepseek.com/quick_start/pricing) | Alias of the latest V4.1 Flash snapshot. No batch discount. |
| `deepseek/deepseek-v4-pro` | 0.66 | 1.98 | 0.022 | — | — | 1000000 / 384000 | [official](https://api-docs.deepseek.com/quick_start/pricing) | No batch discount. |
| `mistral/mistral-large-4` | 0.7 | 2.1 | 0.07 | — | — | 1000000 / ? | [official](https://docs.mistral.ai/inference/pricing) | Output limit unpublished; batch disabled. |
| `mistral/mistral-small-2603` | 0.15 | 0.6 | — | — | — | 256000 / ? | [official](https://docs.mistral.ai/inference/pricing) | Cache and batch disabled: not shown officially. |
| `mistral/ministral-14b-2512` | 0.2 | 0.2 | — | — | — | 256000 / ? | [official](https://docs.mistral.ai/inference/model-selection-guide.md) | Output limit unpublished. |
| `mistral/ministral-8b-2512` | 0.15 | 0.15 | — | — | — | 256000 / ? | [official](https://docs.mistral.ai/inference/model-selection-guide.md) | Output limit unpublished. |
| `mistral/ministral-3b-2512` | 0.1 | 0.1 | — | — | — | 256000 / ? | [official](https://docs.mistral.ai/inference/model-selection-guide.md) | Output limit unpublished. |
| `groq/openai/gpt-oss-120b` | 0.33 | 0.71 | — | — | — | 131072 / 65536 | [official](https://console.groq.com/docs/models) | Cache and batch disabled: not confirmed. Some third-party pages list lower prices. |
| `groq/openai/gpt-oss-20b` | 0.17 | 0.36 | — | — | — | 131072 / 65536 | [official](https://console.groq.com/docs/models) | Cache and batch disabled: not confirmed. Some third-party pages list lower prices. |

## Special rules
- OpenAI: above 272,000 input tokens the long-context rates apply (stored in `long_context`).
- Claude Haiku 5.5: prompts above 100,000 tokens cost 0.5 / 2.5.
- Claude and OpenAI: cache and batch discounts combine. Elsewhere batched traffic gets no cache discount.
- DeepSeek rows show off-peak rates. Peak is double: 01:00–04:00 and 06:00–10:00 UTC, weekdays excluding Chinese public holidays. `peak_share` defaults to 1 (all peak).
- Gemini 4 Carbon uses the rates effective from 2026-12-01.

## Not included
Regional or data-residency uplifts, fast/priority/flex tiers, cache storage fees, tool fees and taxes.

## Other sources used
- Token limits: https://docs.litellm.ai/blog/gpt-6-1-terra (OpenAI), https://platform.claude.com/docs/en/models/haiku-5-5 (Claude)

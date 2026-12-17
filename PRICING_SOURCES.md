# Pricing sources

Checked 2026-12-17. USD per 1M text tokens, standard short-context rates. "—" means the discount is disabled here, not that it is free.
"official" means the rate was read from the provider pricing or model page. Two Mistral output-limit fields come from published API metadata and are marked in the notes.

| Model | Input | Output | Cache read | Cache write | Batch in / out | Context / max output | Source | Notes |
|---|---|---|---|---|---|---|---|---|
| `openai/gpt-6.3-astra` | 8 | 40 | 0.4 | 10 | 4 / 20 | 1050000 / 128000 | [official](https://developers.openai.com/api/docs/pricing) | Cache write is the 30-minute rate. Context and output limits are from the official model pages. |
| `openai/gpt-6.2-sol` | 2 | 10 | 0.1 | 2.5 | 1 / 5 | 1050000 / 128000 | [official](https://developers.openai.com/api/docs/pricing) | Cache write is the 30-minute rate. Context and output limits are from the official model pages. |
| `openai/gpt-6.1-terra` | 1 | 5 | 0.05 | 1.25 | 0.5 / 2.5 | 1050000 / 128000 | [official](https://developers.openai.com/api/docs/pricing) | Cache write is the 30-minute rate. Context and output limits are from the official model pages. |
| `openai/gpt-6-luna` | 0.1 | 0.5 | 0.01 | 0.125 | 0.05 / 0.25 | 1050000 / 128000 | [official](https://developers.openai.com/api/docs/pricing) | Cache write is the 30-minute rate. Context and output limits are from the official model pages. |
| `anthropic/claude-fable-5-2` | 8 | 40 | 0.2 | 10 | 4 / 20 | 1000000 / 128000 | [official](https://platform.claude.com/docs/en/about-claude/pricing) |  |
| `anthropic/claude-opus-5-5` | 4 | 20 | 0.2 | 5 | 2 / 10 | 1000000 / 128000 | [official](https://platform.claude.com/docs/en/about-claude/pricing) |  |
| `anthropic/claude-sonnet-5-5` | 2 | 10 | 0.1 | 2.5 | 1 / 5 | 1000000 / 128000 | [official](https://platform.claude.com/docs/en/about-claude/pricing) |  |
| `anthropic/claude-haiku-5-5` | 0.1 | 0.5 | 0.01 | 0.125 | 0.05 / 0.25 | 1000000 / 128000 | [official](https://platform.claude.com/docs/en/about-claude/pricing) |  |
| `google/gemini-4-carbon` | 4 | 20 | 0.2 | — | 2 / 10 | 1048576 / 65536 | [official](https://ai.google.dev/gemini-api/docs/pricing) | Implicit caching only. Max output 65,536 default synchronous / up to 1,048,576 with long decode. |
| `google/gemini-4-neon` | 3 | 15 | 0.15 | — | 1.5 / 7.5 | 1048576 / 65536 | [official](https://ai.google.dev/gemini-api/docs/pricing) | Implicit caching only. Max output 65,536 default synchronous / up to 1,048,576 with long decode. |
| `google/gemini-3.1-flash-lite` | 0.25 | 1.5 | — | — | 0.125 / 0.75 | 1048576 / 65536 | [official](https://ai.google.dev/gemini-api/docs/pricing) | Cache disabled: storage fees are not modeled. Output limit is 65,536 per official model page. |
| `deepseek/deepseek-flash` | 0.15 | 0.6 | 0.003 | — | — / — | 1000000 / 384000 | [official](https://api-docs.deepseek.com/quick_start/pricing) | Alias of the latest V4.1 Flash snapshot. No batch discount. |
| `deepseek/deepseek-v4-pro` | 0.66 | 1.98 | 0.022 | — | — / — | 1000000 / 384000 | [official](https://api-docs.deepseek.com/quick_start/pricing) | No batch discount. |
| `mistral/mistral-large-4` | 0.7 | 2.1 | 0.07 | — | — / — | 1048576 / 262144 | [official](https://docs.mistral.ai/inference/pricing) | Output limit from Mistral API metadata (Vercel AI Gateway); output limit is not shown on the model card. Batch disabled. |
| `mistral/mistral-small-2603` | 0.15 | 0.6 | — | — | — / — | 262144 / 256000 | [official](https://docs.mistral.ai/inference/pricing) | Output limit from Mistral API metadata (models.dev); cache and batch disabled because official pricing lists no cached input rate. |
| `mistral/ministral-14b-2512` | 0.2 | 0.2 | — | — | — / — | 262144 / 262144 | [official](https://docs.mistral.ai/inference/pricing) | Limits from Mistral API metadata (models.dev); the official model card lists a 256K context for the Ministral 3 family. |
| `mistral/ministral-8b-2512` | 0.15 | 0.15 | — | — | — / — | 262144 / 262144 | [official](https://docs.mistral.ai/inference/pricing) | Limits from Mistral API metadata (models.dev); the official model card lists a 256K context for the Ministral 3 family. |
| `mistral/ministral-3b-2512` | 0.1 | 0.1 | — | — | — / — | 131072 / 131072 | [official](https://docs.mistral.ai/inference/pricing) | Limits from Mistral API metadata (models.dev); the official model card lists a 256K context for the Ministral 3 family. |
| `groq/openai/gpt-oss-120b` | 0.33 | 0.71 | — | — | — / — | 131072 / 65536 | [official](https://console.groq.com/docs/models) | Cache and batch disabled: not confirmed. Some third-party pages list lower prices. |
| `groq/openai/gpt-oss-20b` | 0.17 | 0.36 | — | — | — / — | 131072 / 65536 | [official](https://console.groq.com/docs/models) | Cache and batch disabled: not confirmed. Some third-party pages list lower prices. |

## Special rules
- OpenAI: above 272,000 input tokens the long-context rates apply (`long_context` in the registry).
- Claude Haiku 5.5: prompts above 100,000 tokens use the higher 0.5 / 2.5 short-context rates.
- Claude and OpenAI: cache write premiums are explicit; cache and batch discounts combine on the same request where the provider publishes both.
- Google Gemini 4 Carbon and Neon: implicit caching only, no cache-write premium. Batch rates and batch cache reads are confirmed on the official pricing page.
- DeepSeek rows show off-peak rates. Peak is double: 01:00–04:00 and 06:00–10:00 UTC, weekdays excluding Chinese public holidays. `peak_share` defaults to 1 (all peak).
- Mistral Large 4 output limit is from Vercel AI Gateway metadata; Mistral Small 4 and Ministral output limits are from models.dev. Mistral model cards publish context windows but not maximum output tokens.
- Gemini 4 Carbon and Neon advertise long decode above 65,536 output tokens; the engine uses the 65,536 default synchronous limit to stay conservative.

## Not included
Regional or data-residency uplifts, fast/priority/flex tiers, cache storage fees, tool fees and taxes.

## Limit sources
- OpenAI: <https://developers.openai.com/api/docs/models/gpt-6.3-astra> (and the other model pages).
- Anthropic: <https://platform.claude.com/docs/en/models/haiku-5-5/overview> (and the other model pages).
- Google: <https://ai.google.dev/gemini-api/docs/models/gemini-4-carbon> (and the other model pages).
- Mistral: <https://docs.mistral.ai/inference/model-selection> and <https://docs.mistral.ai/llms/resources/known-limitations/llms.txt>.
- DeepSeek: <https://api-docs.deepseek.com/quick_start/pricing>.
- Groq: <https://console.groq.com/docs/models>.

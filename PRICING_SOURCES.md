# Pricing sources

USD per million tokens. Dates for retained rates come from the submitted price snapshot. Additional Groq terms checked 2026-12-18. Omitted rates provide no discount in the engine. All estimates exclude taxes. List rates may vary by account and region.

## OpenAI

- gpt-6.3-astra: input $8 / output $40 / read $0.4 / write $10 per 1M tokens — https://developers.openai.com/api/docs/pricing — checked 2026-12-16
  - Batch: input $4 / output $20 / read $0.2 / write $5 — https://developers.openai.com/api/docs/pricing — checked 2026-12-16
  - Long above 272000 input tokens: input $16 / output $60 / read $0.8 / write $20 — https://developers.openai.com/api/docs/pricing — checked 2026-12-16
  - Long batch above 272000 input tokens: input $8 / output $30 / read $0.4 / write $10 — https://developers.openai.com/api/docs/pricing — checked 2026-12-16
  - Cache write is the 30-minute rate. Context and output limits are from the official model pages.
- gpt-6.2-sol: input $2 / output $10 / read $0.1 / write $2.5 per 1M tokens — https://developers.openai.com/api/docs/pricing — checked 2026-12-16
  - Batch: input $1 / output $5 / read $0.05 / write $1.25 — https://developers.openai.com/api/docs/pricing — checked 2026-12-16
  - Long above 272000 input tokens: input $4 / output $15 / read $0.2 / write $5 — https://developers.openai.com/api/docs/pricing — checked 2026-12-16
  - Long batch above 272000 input tokens: input $2 / output $7.5 / read $0.1 / write $2.5 — https://developers.openai.com/api/docs/pricing — checked 2026-12-16
  - Cache write is the 30-minute rate. Context and output limits are from the official model pages.
- gpt-6.1-terra: input $1 / output $5 / read $0.05 / write $1.25 per 1M tokens — https://developers.openai.com/api/docs/pricing — checked 2026-12-16
  - Batch: input $0.5 / output $2.5 / read $0.025 / write $0.625 — https://developers.openai.com/api/docs/pricing — checked 2026-12-16
  - Long above 272000 input tokens: input $2 / output $7.5 / read $0.1 / write $2.5 — https://developers.openai.com/api/docs/pricing — checked 2026-12-16
  - Long batch above 272000 input tokens: input $1 / output $3.75 / read $0.05 / write $1.25 — https://developers.openai.com/api/docs/pricing — checked 2026-12-16
  - Cache write is the 30-minute rate. Context and output limits are from the official model pages.
- gpt-6-luna: input $0.1 / output $0.5 / read $0.01 / write $0.125 per 1M tokens — https://developers.openai.com/api/docs/pricing — checked 2026-12-16
  - Batch: input $0.05 / output $0.25 / read $0.005 / write $0.0625 — https://developers.openai.com/api/docs/pricing — checked 2026-12-16
  - Long above 272000 input tokens: input $0.2 / output $0.75 / read $0.02 / write $0.25 — https://developers.openai.com/api/docs/pricing — checked 2026-12-16
  - Long batch above 272000 input tokens: input $0.1 / output $0.375 / read $0.01 / write $0.125 — https://developers.openai.com/api/docs/pricing — checked 2026-12-16
  - Cache write is the 30-minute rate. Context and output limits are from the official model pages.

## Anthropic

- claude-fable-5-2: input $8 / output $40 / read $0.2 / write $10 per 1M tokens — https://platform.claude.com/docs/en/about-claude/pricing — checked 2026-12-16
  - Batch: input $4 / output $20 / read $0.1 / write $5 — https://platform.claude.com/docs/en/about-claude/pricing — checked 2026-12-16
- claude-opus-5-5: input $4 / output $20 / read $0.2 / write $5 per 1M tokens — https://platform.claude.com/docs/en/about-claude/pricing — checked 2026-12-16
  - Batch: input $2 / output $10 / read $0.1 / write $2.5 — https://platform.claude.com/docs/en/about-claude/pricing — checked 2026-12-16
- claude-sonnet-5-5: input $2 / output $10 / read $0.1 / write $2.5 per 1M tokens — https://platform.claude.com/docs/en/about-claude/pricing — checked 2026-12-16
  - Batch: input $1 / output $5 / read $0.05 / write $1.25 — https://platform.claude.com/docs/en/about-claude/pricing — checked 2026-12-16
- claude-haiku-5-5: input $0.1 / output $0.5 / read $0.01 / write $0.125 per 1M tokens — https://platform.claude.com/docs/en/about-claude/pricing — checked 2026-12-16
  - Batch: input $0.05 / output $0.25 / read $0.005 / write $0.0625 — https://platform.claude.com/docs/en/about-claude/pricing — checked 2026-12-16
  - Long above 100000 input tokens: input $0.5 / output $2.5 / read $0.05 / write $0.625 — https://platform.claude.com/docs/en/about-claude/pricing — checked 2026-12-16
  - Long batch above 100000 input tokens: input $0.25 / output $1.25 / read $0.025 / write $0.3125 — https://platform.claude.com/docs/en/about-claude/pricing — checked 2026-12-16

## Google

- gemini-4-carbon: input $4 / output $20 / read $0.2 per 1M tokens — https://ai.google.dev/gemini-api/docs/pricing — checked 2026-12-16
  - Batch: input $2 / output $10 / read $0.1 — https://ai.google.dev/gemini-api/docs/pricing — checked 2026-12-16
  - Implicit caching only. Max output 65,536 default synchronous / up to 1,048,576 with long decode.
- gemini-4-neon: input $3 / output $15 / read $0.15 per 1M tokens — https://ai.google.dev/gemini-api/docs/pricing — checked 2026-12-16
  - Batch: input $1.5 / output $7.5 / read $0.075 — https://ai.google.dev/gemini-api/docs/pricing — checked 2026-12-16
  - Implicit caching only. Max output 65,536 default synchronous / up to 1,048,576 with long decode.
- gemini-3.1-flash-lite: input $0.25 / output $1.5 per 1M tokens — https://ai.google.dev/gemini-api/docs/pricing — checked 2026-12-16
  - Batch: input $0.125 / output $0.75 — https://ai.google.dev/gemini-api/docs/pricing — checked 2026-12-16
  - Cache disabled: storage fees are not modeled. Output limit is 65,536 per official model page.

## Deepseek

- deepseek-flash: input $0.15 / output $0.6 / read $0.003 per 1M tokens — https://api-docs.deepseek.com/quick_start/pricing — checked 2026-12-16
  - Peak input, output, read respectively — $0.3 / $1.2 / $0.006 — https://api-docs.deepseek.com/quick_start/pricing — checked 2026-12-16
  - Alias of the latest V4.1 Flash snapshot. No batch discount.
- deepseek-v4-pro: input $0.66 / output $1.98 / read $0.022 per 1M tokens — https://api-docs.deepseek.com/quick_start/pricing — checked 2026-12-16
  - Peak input, output, read respectively — $1.32 / $3.96 / $0.044 — https://api-docs.deepseek.com/quick_start/pricing — checked 2026-12-16
  - No batch discount.

## Mistral

- mistral-large-4-0: input $0.7 / output $2.1 / read $0.07 per 1M tokens — https://docs.mistral.ai/inference/pricing — checked 2026-12-16
  - Output limit from Mistral API metadata (Vercel AI Gateway); output limit is not shown on the model card. Batch disabled.
- mistral-small-2603: input $0.15 / output $0.6 per 1M tokens — https://docs.mistral.ai/inference/pricing — checked 2026-12-16
  - Output limit from Mistral API metadata (models.dev); cache and batch disabled because official pricing lists no cached input rate.
- ministral-14b-2512: input $0.2 / output $0.2 per 1M tokens — https://docs.mistral.ai/inference/pricing — checked 2026-12-16
  - Limits from Mistral API metadata (models.dev); the official model card lists a 256K context for the Ministral 3 family.
- ministral-8b-2512: input $0.15 / output $0.15 per 1M tokens — https://docs.mistral.ai/inference/pricing — checked 2026-12-16
  - Limits from Mistral API metadata (models.dev); the official model card lists a 256K context for the Ministral 3 family.
- ministral-3b-2512: input $0.1 / output $0.1 per 1M tokens — https://docs.mistral.ai/inference/pricing — checked 2026-12-16
  - Limits from Mistral API metadata (models.dev); the official model card lists a 256K context for the Ministral 3 family.

## Groq

- openai/gpt-oss-120b: input $0.33 / output $0.71 / read $0.165 per 1M tokens — https://console.groq.com/docs/models — checked 2026-12-18
  - Batch: input $0.165 / output $0.355 — https://console.groq.com/docs/models — checked 2026-12-18
  - Exact prefix hits. Batch rates replace cache discounts.
  - https://console.groq.com/docs/batch — checked 2026-12-18
  - https://console.groq.com/docs/prompt-caching — checked 2026-12-18
- openai/gpt-oss-20b: input $0.17 / output $0.36 / read $0.085 per 1M tokens — https://console.groq.com/docs/models — checked 2026-12-18
  - Batch: input $0.085 / output $0.18 — https://console.groq.com/docs/models — checked 2026-12-18
  - Exact prefix hits. Batch rates replace cache discounts.
  - https://console.groq.com/docs/batch — checked 2026-12-18
  - https://console.groq.com/docs/prompt-caching — checked 2026-12-18



## Registry coverage

The 18 December 2026 snapshot has 20 models across six providers. [DeepSeek](https://api-docs.deepseek.com/quick_start/pricing/) lists two current API options and routes older Flash aliases to the same service. [Groq](https://console.groq.com/docs/models) lists the two general GPT-OSS models with public rates. Enterprise-only quotes and specialist safety classifiers are excluded. Those two providers therefore lack three distinct public general-purpose price points in this snapshot.

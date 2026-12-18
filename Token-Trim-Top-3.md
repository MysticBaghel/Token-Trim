# Model alternatives by task

Each row lists three models in estimated cost order for the example inputs in [MODEL_TIERS.md](MODEL_TIERS.md). These are trial groups. Actual token mix changes the order.

| Task | Level | First | Second | Third |
|---|---|---|---|---|
| Chat and customer support | Basic | anthropic/claude-haiku-5-5 | openai/gpt-6-luna | google/gemini-3.1-flash-lite |
| Chat and customer support | Adequate | openai/gpt-6.1-terra | anthropic/claude-sonnet-5-5 | google/gemini-4-neon |
| Chat and customer support | Frontier | anthropic/claude-opus-5-5 | google/gemini-4-carbon | openai/gpt-6.3-astra |
| Coding and debugging | Basic | anthropic/claude-haiku-5-5 | deepseek/deepseek-flash | google/gemini-3.1-flash-lite |
| Coding and debugging | Adequate | openai/gpt-6.1-terra | anthropic/claude-sonnet-5-5 | openai/gpt-6.2-sol |
| Coding and debugging | Frontier | anthropic/claude-opus-5-5 | google/gemini-4-carbon | openai/gpt-6.3-astra |
| Complex reasoning | Basic | groq/openai/gpt-oss-20b | groq/openai/gpt-oss-120b | google/gemini-3.1-flash-lite |
| Complex reasoning | Adequate | deepseek/deepseek-v4-pro | openai/gpt-6.1-terra | openai/gpt-6.2-sol |
| Complex reasoning | Frontier | google/gemini-4-carbon | anthropic/claude-fable-5-2 | openai/gpt-6.3-astra |
| Mathematics | Basic | mistral/ministral-3b-2512 | mistral/ministral-8b-2512 | mistral/ministral-14b-2512 |
| Mathematics | Adequate | groq/openai/gpt-oss-20b | groq/openai/gpt-oss-120b | google/gemini-3.1-flash-lite |
| Mathematics | Frontier | google/gemini-4-neon | google/gemini-4-carbon | openai/gpt-6.3-astra |
| Summarisation | Basic | anthropic/claude-haiku-5-5 | openai/gpt-6-luna | google/gemini-3.1-flash-lite |
| Summarisation | Adequate | mistral/mistral-small-2603 | openai/gpt-6.1-terra | anthropic/claude-sonnet-5-5 |
| Summarisation | Frontier | google/gemini-4-neon | anthropic/claude-opus-5-5 | google/gemini-4-carbon |
| Information extraction | Basic | openai/gpt-6-luna | google/gemini-3.1-flash-lite | deepseek/deepseek-flash |
| Information extraction | Adequate | openai/gpt-6.1-terra | deepseek/deepseek-v4-pro | openai/gpt-6.2-sol |
| Information extraction | Frontier | google/gemini-4-neon | google/gemini-4-carbon | openai/gpt-6.3-astra |
| Classification | Basic | anthropic/claude-haiku-5-5 | openai/gpt-6-luna | groq/openai/gpt-oss-20b |
| Classification | Adequate | google/gemini-3.1-flash-lite | deepseek/deepseek-flash | openai/gpt-6.1-terra |
| Classification | Frontier | openai/gpt-6.2-sol | google/gemini-4-neon | google/gemini-4-carbon |
| Creative writing | Basic | anthropic/claude-haiku-5-5 | openai/gpt-6-luna | google/gemini-3.1-flash-lite |
| Creative writing | Adequate | openai/gpt-6.1-terra | anthropic/claude-sonnet-5-5 | google/gemini-4-neon |
| Creative writing | Frontier | google/gemini-4-carbon | anthropic/claude-fable-5-2 | openai/gpt-6.3-astra |
| RAG and long-context Q&A | Basic | anthropic/claude-haiku-5-5 | mistral/mistral-small-2603 | google/gemini-3.1-flash-lite |
| RAG and long-context Q&A | Adequate | openai/gpt-6.1-terra | anthropic/claude-sonnet-5-5 | google/gemini-4-neon |
| RAG and long-context Q&A | Frontier | anthropic/claude-opus-5-5 | google/gemini-4-carbon | openai/gpt-6.3-astra |
| Tool calling and agents | Basic | anthropic/claude-haiku-5-5 | deepseek/deepseek-flash | google/gemini-3.1-flash-lite |
| Tool calling and agents | Adequate | deepseek/deepseek-v4-pro | anthropic/claude-sonnet-5-5 | openai/gpt-6.2-sol |
| Tool calling and agents | Frontier | google/gemini-4-neon | google/gemini-4-carbon | openai/gpt-6.3-astra |

# Evaluation run pipeline-3142459458

| Executor | Judge | Responses | Pass | Mean total | Lowest criterion |
| -------- | ----- | --------- | ---- | ---------- | ---------------- |

Calls: 126, 0 failed. Cost: 0.65 USD.

## Tokens and cost

| Role | Model | Calls | Input | Cache write | Cache read | Output | Reasoning | Cost USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| executor | anthropic/claude-sonnet-5-5@medium | 21 | 1797 | 0 | 0 | 15016 | 283 | 0.15 |
| executor | google/gemini-3.8-flash@medium | 21 | 1239 | 0 | 0 | 14389 | 8201 | 0.05 |
| executor | openai/gpt-6.1-sol@medium | 21 | 1338 | 0 | 0 | 8967 | 1676 | 0.09 |
| executor | perplexity/glm-5.3-flash@medium | 21 | 1404 | 0 | 0 | 9946 | 1156 | 0.01 |
| executor | perplexity/kimi-k3@low | 21 | 3120 | 0 | 1984 | 18805 | 0 | 0.29 |
| executor | xai/grok-4.7@low | 21 | 26691 | 0 | 24192 | 5982 | 2661 | 0.05 |

## Human test

Score these responses in human-test.csv, then run `bin/run-evaluation.py --agreement` on this folder.

- none

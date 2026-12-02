# Evaluation run pipeline-3142491288

| Executor | Judge | Responses | Pass | Mean total | Lowest criterion |
| -------- | ----- | --------- | ---- | ---------- | ---------------- |

Calls: 72, 0 failed. Cost: 2.54 USD.

## Tokens and cost

| Role | Model | Calls | Input | Cache write | Cache read | Output | Reasoning | Cost USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| executor | anthropic/claude-sonnet-5-5@medium | 12 | 69405 | 23355 | 46002 | 20627 | 10528 | 0.27 |
| executor | google/gemini-3.8-flash@medium | 12 | 49419 | 0 | 0 | 122048 | 115765 | 0.49 |
| executor | openai/gpt-6.1-sol@medium | 12 | 47748 | 12101 | 35611 | 9194 | 4895 | 0.13 |
| executor | perplexity/glm-5.3-flash@medium | 12 | 47700 | 0 | 18944 | 28317 | 21794 | 0.02 |
| executor | perplexity/kimi-k3@low | 12 | 48705 | 0 | 32384 | 80294 | 0 | 1.26 |
| executor | xai/grok-4.7@low | 12 | 61926 | 0 | 45568 | 51737 | 45914 | 0.37 |

## Human test

Score these responses in human-test.csv, then run `bin/run-evaluation.py --agreement` on this folder.

- none

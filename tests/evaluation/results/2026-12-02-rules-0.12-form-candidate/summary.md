# Evaluation run pipeline-3142398598

| Executor | Judge | Responses | Pass | Mean total | Lowest criterion |
| -------- | ----- | --------- | ---- | ---------- | ---------------- |

Calls: 126, 0 failed. Cost: 6.49 USD.

## Tokens and cost

| Role | Model | Calls | Input | Cache write | Cache read | Output | Reasoning | Cost USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| executor | anthropic/claude-sonnet-5-5@medium | 21 | 120930 | 17616 | 103230 | 67292 | 30724 | 0.73 |
| executor | google/gemini-3.8-flash@medium | 21 | 85827 | 0 | 2051 | 215229 | 193290 | 0.87 |
| executor | openai/gpt-6.1-sol@medium | 21 | 82776 | 12072 | 70641 | 28794 | 10867 | 0.33 |
| executor | perplexity/glm-5.3-flash@medium | 21 | 82695 | 0 | 63104 | 77806 | 55789 | 0.04 |
| executor | perplexity/kimi-k3@low | 21 | 84453 | 0 | 67838 | 225698 | 0 | 3.46 |
| executor | xai/grok-4.7@low | 21 | 107646 | 0 | 82688 | 163049 | 140061 | 1.07 |

## Human test

Score these responses in human-test.csv, then run `bin/run-evaluation.py --agreement` on this folder.

- none

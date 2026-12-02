# Evaluation run pipeline-3142186786

| Executor | Judge | Responses | Pass | Mean total | Lowest criterion |
| -------- | ----- | --------- | ---- | ---------- | ---------------- |

Calls: 126, 0 failed. Cost: 6.35 USD.

## Tokens and cost

| Role | Model | Calls | Input | Cache write | Cache read | Output | Reasoning | Cost USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| executor | anthropic/claude-sonnet-5-5@medium | 21 | 122359 | 17889 | 104386 | 84489 | 42586 | 0.90 |
| executor | google/gemini-3.8-flash@medium | 21 | 86247 | 0 | 0 | 220450 | 195171 | 0.89 |
| executor | openai/gpt-6.1-sol@medium | 21 | 83112 | 12120 | 70929 | 30305 | 9893 | 0.34 |
| executor | perplexity/glm-5.3-flash@medium | 21 | 83115 | 0 | 59392 | 72562 | 46253 | 0.04 |
| executor | perplexity/kimi-k3@low | 21 | 84747 | 0 | 68096 | 220974 | 0 | 3.39 |
| executor | xai/grok-4.7@low | 21 | 107898 | 0 | 71552 | 113846 | 91417 | 0.79 |

## Human test

Score these responses in human-test.csv, then run `bin/run-evaluation.py --agreement` on this folder.

- none

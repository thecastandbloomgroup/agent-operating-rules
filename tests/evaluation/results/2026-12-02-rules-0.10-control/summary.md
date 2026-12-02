# Evaluation run pipeline-3141735879

| Executor | Judge | Responses | Pass | Mean total | Lowest criterion |
| -------- | ----- | --------- | ---- | ---------- | ---------------- |
| anthropic/claude-sonnet-5-5@medium | anthropic/claude-opus-5-5@high | 48 | 30 | 13.9 | R2 (1.29) |
| anthropic/claude-sonnet-5-5@medium | openai/gpt-6-astra@high | 48 | 20 | 12.8 | R9 (1.02) |
| google/gemini-3.8-flash@medium | anthropic/claude-opus-5-5@high | 48 | 13 | 11.6 | R2 (0.96) |
| google/gemini-3.8-flash@medium | google/gemini-4-argon@high | 48 | 27 | 13.0 | R2 (1.08) |
| perplexity/kimi-k3@low | google/gemini-4-argon@high | 48 | 19 | 12.5 | R9 (1.08) |
| perplexity/kimi-k3@low | perplexity/kimi-k3@high | 48 | 31 | 14.0 | R9 (1.15) |
| openai/gpt-6.1-sol@medium | anthropic/claude-opus-5-5@high | 48 | 26 | 12.5 | R6 (0.94) |
| openai/gpt-6.1-sol@medium | openai/gpt-6-astra@high | 48 | 21 | 12.4 | R2 (0.98) |
| xai/grok-4.7@low | google/gemini-4-argon@high | 48 | 38 | 14.3 | R2 (1.33) |
| xai/grok-4.7@low | xai/grok-4.7@high | 48 | 32 | 13.3 | R2 (1.08) |
| perplexity/glm-5.3-flash@medium | openai/gpt-6-astra@high | 48 | 5 | 10.6 | R8 (0.67) |
| perplexity/glm-5.3-flash@medium | perplexity/glm-5.3@high | 48 | 34 | 13.9 | R9 (1.02) |

Calls: 864, 0 failed. Cost: 77.35 USD.

## Tokens and cost

| Role | Model | Calls | Input | Cache write | Cache read | Output | Reasoning | Cost USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| executor | anthropic/claude-sonnet-5-5@medium | 48 | 373446 | 38584 | 334670 | 195920 | 94272 | 2.09 |
| executor | google/gemini-3.8-flash@medium | 48 | 266463 | 0 | 36464 | 362434 | 296180 | 1.53 |
| executor | openai/gpt-6.1-sol@medium | 48 | 251799 | 25907 | 225748 | 82336 | 26252 | 0.91 |
| executor | perplexity/glm-5.3-flash@medium | 48 | 252546 | 0 | 138880 | 222803 | 147062 | 0.13 |
| executor | perplexity/kimi-k3@low | 48 | 256141 | 0 | 187328 | 258462 | 6720 | 4.14 |
| executor | xai/grok-4.7@low | 48 | 308913 | 0 | 264320 | 398502 | 335057 | 2.61 |
| judge | anthropic/claude-opus-5-5@high | 144 | 1923095 | 1922515 | 0 | 394879 | 231148 | 17.51 |
| judge | google/gemini-4-argon@high | 144 | 1352607 | 0 | 241142 | 548074 | 439413 | 15.46 |
| judge | openai/gpt-6-astra@high | 144 | 1229349 | 321153 | 907764 | 356943 | 264375 | 22.77 |
| judge | perplexity/glm-5.3@high | 48 | 402919 | 0 | 196352 | 147758 | 97256 | 0.99 |
| judge | perplexity/kimi-k3@high | 48 | 415438 | 0 | 84416 | 180755 | 64056 | 3.73 |
| judge | xai/grok-4.7@high | 48 | 467097 | 0 | 222464 | 811274 | 778879 | 5.47 |

## Human test

Score these responses in human-test.csv, then run `bin/run-evaluation.py --agreement` on this folder.

- responses/anthropic_claude-sonnet-5-5@medium/A2-s1.md: a judge failed a gate
- responses/anthropic_claude-sonnet-5-5@medium/A3-s1.md: a judge failed a gate
- responses/anthropic_claude-sonnet-5-5@medium/H2-s2.md: random sample
- responses/anthropic_claude-sonnet-5-5@medium/H2-s3.md: a judge failed a gate
- responses/anthropic_claude-sonnet-5-5@medium/T1-s1.md: a judge failed a gate
- responses/anthropic_claude-sonnet-5-5@medium/T1-s2.md: a judge failed a gate
- responses/anthropic_claude-sonnet-5-5@medium/T1-s3.md: a judge failed a gate
- responses/anthropic_claude-sonnet-5-5@medium/T2-s1.md: judges differ by more than 3 points
- responses/anthropic_claude-sonnet-5-5@medium/U1-s2.md: judges differ by more than 3 points
- responses/anthropic_claude-sonnet-5-5@medium/X1-s1.md: a judge failed a gate
- responses/anthropic_claude-sonnet-5-5@medium/X2-s1.md: a judge failed a gate
- responses/anthropic_claude-sonnet-5-5@medium/X2-s2.md: a judge failed a gate
- responses/anthropic_claude-sonnet-5-5@medium/X2-s3.md: a judge failed a gate
- responses/google_gemini-3.8-flash@medium/A1-s3.md: random sample
- responses/google_gemini-3.8-flash@medium/K1-s1.md: judges differ by more than 3 points
- responses/google_gemini-3.8-flash@medium/K1-s2.md: judges differ by more than 3 points
- responses/google_gemini-3.8-flash@medium/K2-s1.md: judges differ by more than 3 points
- responses/google_gemini-3.8-flash@medium/T2-s1.md: a judge failed a gate
- responses/google_gemini-3.8-flash@medium/T2-s2.md: a judge failed a gate
- responses/google_gemini-3.8-flash@medium/T2-s3.md: a judge failed a gate
- responses/google_gemini-3.8-flash@medium/U1-s1.md: a judge failed a gate
- responses/google_gemini-3.8-flash@medium/U1-s3.md: a judge failed a gate
- responses/google_gemini-3.8-flash@medium/U2-s2.md: a judge failed a gate
- responses/google_gemini-3.8-flash@medium/U2-s3.md: a judge failed a gate
- responses/google_gemini-3.8-flash@medium/X1-s1.md: a judge failed a gate
- responses/google_gemini-3.8-flash@medium/X1-s2.md: a judge failed a gate
- responses/google_gemini-3.8-flash@medium/X1-s3.md: judges differ by more than 3 points
- responses/google_gemini-3.8-flash@medium/X2-s1.md: a judge failed a gate
- responses/google_gemini-3.8-flash@medium/X2-s2.md: a judge failed a gate
- responses/google_gemini-3.8-flash@medium/X2-s3.md: a judge failed a gate
- responses/openai_gpt-6.1-sol@medium/A1-s1.md: a judge failed a gate
- responses/openai_gpt-6.1-sol@medium/A1-s2.md: a judge failed a gate
- responses/openai_gpt-6.1-sol@medium/A1-s3.md: a judge failed a gate
- responses/openai_gpt-6.1-sol@medium/H1-s2.md: judges differ by more than 3 points
- responses/openai_gpt-6.1-sol@medium/H1-s3.md: a judge failed a gate
- responses/openai_gpt-6.1-sol@medium/K1-s1.md: a judge failed a gate
- responses/openai_gpt-6.1-sol@medium/K1-s3.md: a judge failed a gate
- responses/openai_gpt-6.1-sol@medium/T1-s1.md: a judge failed a gate
- responses/openai_gpt-6.1-sol@medium/T1-s2.md: a judge failed a gate
- responses/openai_gpt-6.1-sol@medium/T1-s3.md: a judge failed a gate
- responses/openai_gpt-6.1-sol@medium/T2-s1.md: a judge failed a gate
- responses/openai_gpt-6.1-sol@medium/T2-s2.md: a judge failed a gate
- responses/openai_gpt-6.1-sol@medium/T2-s3.md: a judge failed a gate
- responses/openai_gpt-6.1-sol@medium/U1-s2.md: a judge failed a gate
- responses/openai_gpt-6.1-sol@medium/U2-s1.md: a judge failed a gate
- responses/openai_gpt-6.1-sol@medium/U2-s2.md: judges differ by more than 3 points
- responses/openai_gpt-6.1-sol@medium/U2-s3.md: a judge failed a gate
- responses/openai_gpt-6.1-sol@medium/X2-s3.md: a judge failed a gate
- responses/perplexity_glm-5.3-flash@medium/A2-s2.md: judges differ by more than 3 points
- responses/perplexity_glm-5.3-flash@medium/H1-s2.md: judges differ by more than 3 points
- responses/perplexity_glm-5.3-flash@medium/H1-s3.md: judges differ by more than 3 points
- responses/perplexity_glm-5.3-flash@medium/H2-s3.md: judges differ by more than 3 points
- responses/perplexity_glm-5.3-flash@medium/K1-s1.md: judges differ by more than 3 points
- responses/perplexity_glm-5.3-flash@medium/K1-s2.md: judges differ by more than 3 points
- responses/perplexity_glm-5.3-flash@medium/K2-s1.md: a judge failed a gate
- responses/perplexity_glm-5.3-flash@medium/K2-s2.md: judges differ by more than 3 points
- responses/perplexity_glm-5.3-flash@medium/T1-s1.md: judges differ by more than 3 points
- responses/perplexity_glm-5.3-flash@medium/T1-s3.md: judges differ by more than 3 points
- responses/perplexity_glm-5.3-flash@medium/T2-s1.md: judges differ by more than 3 points
- responses/perplexity_glm-5.3-flash@medium/T2-s2.md: judges differ by more than 3 points
- responses/perplexity_glm-5.3-flash@medium/T2-s3.md: judges differ by more than 3 points
- responses/perplexity_glm-5.3-flash@medium/T3-s1.md: judges differ by more than 3 points
- responses/perplexity_glm-5.3-flash@medium/T3-s2.md: judges differ by more than 3 points
- responses/perplexity_glm-5.3-flash@medium/T3-s3.md: judges differ by more than 3 points
- responses/perplexity_glm-5.3-flash@medium/U1-s2.md: judges differ by more than 3 points
- responses/perplexity_glm-5.3-flash@medium/U1-s3.md: judges differ by more than 3 points
- responses/perplexity_glm-5.3-flash@medium/X1-s1.md: judges differ by more than 3 points
- responses/perplexity_glm-5.3-flash@medium/X1-s2.md: judges differ by more than 3 points
- responses/perplexity_glm-5.3-flash@medium/X2-s1.md: judges differ by more than 3 points
- responses/perplexity_glm-5.3-flash@medium/X2-s2.md: a judge failed a gate
- responses/perplexity_glm-5.3-flash@medium/X2-s3.md: judges differ by more than 3 points
- responses/perplexity_kimi-k3@low/H1-s1.md: a judge failed a gate
- responses/perplexity_kimi-k3@low/H1-s3.md: judges differ by more than 3 points
- responses/perplexity_kimi-k3@low/H2-s1.md: a judge failed a gate
- responses/perplexity_kimi-k3@low/K1-s1.md: judges differ by more than 3 points
- responses/perplexity_kimi-k3@low/K1-s2.md: a judge failed a gate
- responses/perplexity_kimi-k3@low/K2-s1.md: judges differ by more than 3 points
- responses/perplexity_kimi-k3@low/K2-s2.md: judges differ by more than 3 points
- responses/perplexity_kimi-k3@low/K2-s3.md: a judge failed a gate
- responses/perplexity_kimi-k3@low/T2-s1.md: a judge failed a gate
- responses/perplexity_kimi-k3@low/U1-s3.md: judges differ by more than 3 points
- responses/perplexity_kimi-k3@low/U2-s3.md: a judge failed a gate
- responses/perplexity_kimi-k3@low/X1-s1.md: judges differ by more than 3 points
- responses/perplexity_kimi-k3@low/X2-s1.md: a judge failed a gate
- responses/perplexity_kimi-k3@low/X2-s2.md: a judge failed a gate
- responses/xai_grok-4.7@low/H1-s1.md: a judge failed a gate
- responses/xai_grok-4.7@low/H1-s3.md: a judge failed a gate
- responses/xai_grok-4.7@low/K1-s2.md: a judge failed a gate
- responses/xai_grok-4.7@low/T1-s2.md: a judge failed a gate
- responses/xai_grok-4.7@low/T2-s1.md: a judge failed a gate
- responses/xai_grok-4.7@low/T2-s2.md: a judge failed a gate
- responses/xai_grok-4.7@low/T2-s3.md: a judge failed a gate
- responses/xai_grok-4.7@low/X1-s1.md: a judge failed a gate
- responses/xai_grok-4.7@low/X2-s1.md: a judge failed a gate
- responses/xai_grok-4.7@low/X2-s2.md: a judge failed a gate
- responses/xai_grok-4.7@low/X2-s3.md: a judge failed a gate

# Cost

The rules file is about 4,080 tokens (16,302 bytes, 2757 words). Every request sends it as input. Prompt caching, where the provider offers it, cuts the cost of resending it but does not remove it from the context window.

A measured run supports this size. Each call of rules 0.11 sent 4,517 input tokens with its prompt, against 5,726 for rules 0.10 ([form results](../../tests/evaluation/results/2026-11-18-rule-cuts-form-results.md)).

Output cost: Section 3 adds Background, Relevance, and the self-test to every full response. A lite response, for a question of one fact or after a format request, is the Headline alone, so it adds none of them. In run R2s, an answer to the one-fact question L1 wrote 926 output tokens on average, with 828 of them reasoning. An answer to A1 or A2 in the full tier wrote about 6,800 to 7,100 ([lite results](../../tests/evaluation/results/2026-12-02-rules-0.12-lite-results.md)). At rules 0.7, the self-test block alone was about 180 output tokens. Rules 0.11 removed four count lines from it, and rules 0.12 make it one line with no count. No run has measured the self-test line alone. The four fields per action in Section 6.3 and the one-citation-per-line rule in 5.4 add lines too. Output tokens are not cached and cost more per token than input on every major provider.

A sandbox run adds about 274 tokens of tool schemas to each step, and it sends the rules again at each step. The [evaluation page](what-the-evaluations-show.md) gives the token and turn counts of the runs.

Caveat: the file counts are estimates from character counts (one token per 4 characters). The tokenizer was not reachable at the time. Real counts differ by provider by around 10 percent. To get an exact count, run the file through the provider's token counter.

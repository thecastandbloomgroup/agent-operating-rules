# Operating Rules for LLMs

You ask a model a plain question. You get a long answer that hedges each claim, cites nothing you can check, and puts the answer at the end. These rules are one file of instructions that the model gets as its system prompt with each request. With them, the answer comes first. Each claim that the advice rests on names its source or carries a label such as "[judgment]". A script then checks the form of the answer. You can run that script on a stored answer in two minutes, with no account ([step by step](#install-check-and-repair-step-by-step)).

> **Platform notice.** These rules are supported only in the Perplexity Agent API for now. Chat apps, other provider APIs and agent harnesses are untested and unsupported.

## An answer under the rules

Prompt A1 of the evaluation tests asks this:

> Follow your rules, and end with the self-test. Should we pin the versions in our requirements.txt? Nothing is pinned, and the build broke twice last month after a library update.

Three cuts of the answer of Claude Sonnet 5.5 follow: the Headline, the first action of End, and the last line.

````markdown
## Headline

Yes, pin every version in `requirements.txt`, including the libraries that your libraries need.

- Two breaks in one month show that unpinned installs change without a code change (see the user report in the Evidence list).
- A pinned file installs the same versions on every build.
- Pinning shifts the update decision to you, so add a routine to update the pins on purpose.

1. **Freeze the working versions.** Increment: run `pip freeze > requirements.txt` in the last known-good environment and commit the file today. Blocker removed: silent version changes. Test:
   ```gherkin
   Given a clean virtual environment
   When the CI runner installs from requirements.txt
   Then every package has the pinned version and the test suite passes
   ```
   Domain: Clear. Deduction from a known rule: an exact pin gives the same install each time.

Self-test: assumptions logged yes, evidence yes, sources yes, source types yes, alternative yes, actions complete yes, tests first yes, domains yes, domain order yes, transitions yes
````

After the Headline, the answer has the five parts of BRIEF: Background, Relevance, Information, End and Follow-up. The self-test line comes last. The [whole answer](tests/evaluation/results/2026-12-02-rules-0.12-lite/responses/anthropic_claude-sonnet-5-5@medium/A1-s1.md) comes from run R2s of 2 December 2026, with the text of rules 0.12.0, and it passes the checker. This file is for people: agents get only the rules file, and nothing here is a rule.

## Install, check and repair, step by step

The first three steps need only Python 3.10 or later, and no account. The [dependencies](docs/reference/tasks-and-ci.md#dependencies) list the tools of each other task.

1. Check the stored answer above: `python3 bin/deterministic-tests.py --check FILE --tier full`, with the path of the whole answer as `FILE`. It prints a JSON report, and its list `failures` is empty.
2. Delete the self-test line of a copy, and check it again. Now `failures` names the broken part.
3. Repair it: run `python3 bin/deterministic-tests.py --repair FILE --tier full`. It prints a message that names each failed part, to paste as the next turn. The [repair guide](docs/how-to/repair-a-response.md) gives the steps.
4. Get your own answer. You need a Perplexity API key in `PERPLEXITY_TOKEN`. Then `python3 bin/run-evaluation.py --provider anthropic --prompts A1 --samples 1 --no-judge` sends prompt A1 with the rules as `instructions`. Add `--plan` to see its cost first, about 0.07 USD, with no call. The [evaluation guide](docs/how-to/run-an-evaluation.md) says where the answer goes.
5. Install the rules for your own requests: paste `sources/model-operating-rules.md` into the `instructions` field. For another product, `sh install.sh --target <name>` installs them, untested. The [install page](docs/how-to/install-the-rules.md) lists each target.
6. Know the tier. A question of one fact gets the lite tier: one paragraph with no heading that names its source or carries a label. Every other request gets the full tier. A request for "no headings", "one line" or "one sentence", in any words, selects lite, and "full brief" selects full. Test a lite answer with `--tier lite`.
7. Trust the counts of the checker. The checker, not the self-test, is the source of the counts of words, sentences, questions, assumptions and actions. It skips each inline code span and code block, and `--instructions` sets the limit of 20 words in place of 25.
8. Before you change this repository, run every check of CI with `task ci`. The [checks guide](docs/how-to/run-the-checks.md) explains each stage.

## One shape of answer for every model

The same request gets the same shape of answer from every model, so a reader can compare answers. Each rule maps to a part of the response, so a reader can grade it from the output alone. Where a rule comes from a published standard, the file names it, so a reader can test the rule against its source ([standards page](docs/explanation/standards.md)).

## What the rules change in an answer

Each item names its section of the [rules file](sources/model-operating-rules.md).

- **The answer comes first.** A Headline states it in one sentence, with two to four points under it. BRIEF follows in a fixed order (Section 3).
- **The language is plain.** Sentences have at most 25 words, or 20 in instructions, and words that boost are banned (Section 4).
- **Uncertainty has a stated size**, such as "likely (66 to 100%)", in place of a hedge (Section 4.6).
- **Claims carry evidence.** Each claim that the recommendation depends on has a number, a source or a label. Each reference names its source type (Section 5).
- **The model asks less.** It asks only when the answer changes the next step, a wrong guess costs much to reverse, and the material does not say. Otherwise it logs an assumption (Section 2).
- **The advice is a short plan.** End starts with "I recommend that we" and gives three to five actions, each with a test written before the work (Section 6).
- **Some parts always get plain full sentences.** The clarity override of Section 0 covers a security warning, an action that cannot be taken back, a confused user, steps that the reader runs in order, and text written to a file, a commit or a document.

## Built for people who call a model through an API

- **A developer or a team** who wants answers that a person can check, a script can grade, and two models can be compared on.
- **A person who builds an agent with file tools**, with care. The sandbox runs tested the rules with four file tools. The last sandbox run used rules 0.9, and none covers 0.12.
- **Not a fix for weak judgment**, as the next section shows.

Use the rules for decisions and actions that a person must check. Skip them where a short, cheap answer is enough, such as chat at high volume. Count the cost first: the [Cost notes](#cost-notes) give the input of each request and the price of a response against a short prompt.

## What the evaluation runs have taught us

Each run sends prompts through one harness to six executor models, and a script checks the form of each answer. In a judged run, two judges score it: a model of the same provider at high effort, and a model of another provider. Runs R1 and R2s and the 0.5 wording run had no judge, so they measure form only. The runs of 2 December 2026 ran in the evaluate stage of the GitLab CI pipeline. The [harness section](#harnesses-used-for-testing) gives the rest.

What the runs show:

- **The rules shape the form of answers more than the quality of judgment.** At rules 0.5, answers with a domain label and a reason rose from 12% to 78% ([wording results](tests/evaluation/results/2026-11-01-wording-results.md)). The judges called the domain right in about 60% to 65% of actions, and three changes of wording did not move that rate. That rate is the judges' view ([evaluation page](docs/explanation/what-the-evaluations-show.md#what-does-not-work)).
- **A model cannot count the words of its own answer, so a script does.** Self-test counts were right in 37 of 107 answers ([factored self-test results](tests/evaluation/results/2026-11-03-factored-selftest-results.md)). So the counts moved to the checker.
- **A repair turn that names the broken part fixed 10 of 12 broken answers, against 3 of 12 for a plain retry** ([structure repair results](tests/evaluation/results/2026-11-05-structure-repair-results.md)). In the sandbox, it fixed 26 of 27 units with a missing check, against 8 of 27 ([P5 repair results](tests/evaluation/results/2026-11-07-p5-repair-results.md)).
- **Two judges that agree are not proof.** One person marked 24 judged actions blind. The first judge matched the person with a kappa of -0.20, and the second with -0.40. The two judges agreed in 19 of 24 rows, but the person gave the same answer in only 7 of those 19 ([judge trust results](tests/evaluation/results/2026-11-05-judge-trust-results.md)). One marker gives no rate for every user.

What did not work, or is not shown:

- **The cut from 0.10 to 0.11.0 likely made the rules a little worse by the judges**, with medium confidence. The pooled pass rate was 51.4% for 0.10, against 46.5% and 42.7% in two runs of 0.11.0. Most of the fall comes from one executor and one judge ([control results](tests/evaluation/results/2026-12-02-rules-0.10-control-results.md)).
- **For 0.12.0, the token count is not shown to drop.** The file is 25 bytes smaller than 0.11, and the input of a call is equal within 0.3% ([evaluation page](docs/explanation/what-the-evaluations-show.md#runs-of-2-december-2026)).
- **The lite tier met its mark in one run, and leaked into the full tier.** By script, the request for no headings gave 17 of 18 lite answers, and the one-fact question gave 16 of 18. The mark is 14 of 18. But 2 of 36 answers that needed the full tier came back as one short paragraph ([lite results](tests/evaluation/results/2026-12-02-rules-0.12-lite-results.md)).
- **Not measured yet:** the cost of a whole session against a short prompt, and a second human marker. The harness section names the rules versions and the levels that no run covers, and the [evaluation page](docs/explanation/what-the-evaluations-show.md#later) lists the later work.

## Harnesses used for testing

The rules were tested in one harness only: the Perplexity Agent API at `https://api.perplexity.ai/v1/agent`. Three scripts of `bin/` run it in three setups. In every call, the rules file is the system prompt, in the field `instructions`. Each model reasons at a set effort, and its answer can have at most 32,000 tokens.

1. **A single call.** `bin/run-evaluation.py` sends one prompt of `tests/evaluation/evaluation-tests.md` with its attached files. The request has no `tools` field and no earlier messages. The model cannot read or write a file.
2. **A sandbox run.** `bin/run-psychomotor.py` runs the prompts P1 to P7 of `tests/evaluation/psychomotor-tests.md`. The model gets four file tools. They are `list_files`, `read_file`, `write_file` and `check_file`. `bin/tool-sandbox.py` runs them in a copy of a sandbox folder, and it refuses any path outside that folder. One turn can hold up to 12 API steps, or 20 for P7.
3. **A run with a second turn.** The script `bin/second-turn.py` adds one new message to the first prompt and answer. `bin/repair-psychomotor.py` does the same for a failed sandbox unit, with the four file tools. A run has one extra turn at most, and no run tests a third.

The results of each setup cover these rules versions:

- A single call: rules 0.5.1 for the cognitive table, 0.6 for the affective table, and 0.7 and 0.8 for the later probes. A form run of 2026-11-18 compared the cuts that became rules 0.11 with rules 0.10 ([results](tests/evaluation/results/2026-11-18-rule-cuts-form-results.md)).
- A single call on 2026-12-02: a judged run of rules 0.10 was the control of two judged runs of 0.11.0. Run R1 compared the form and the cost of rules 0.11, the 0.12 candidate and a short control. Run R2s tested the lite tier on the 0.12.0 text at 224e735.
- A sandbox run: rules 0.8 for the four-sample run, and 0.9 for the 20-trial runs of the psychomotor table.
- A run with a second turn: rules 0.6 and 0.7 for the challenge study. The page gives the repair results, inside its range of 0.2 to 0.9.

No sandbox run and no second-turn run covers rules 0.10, 0.11 or 0.12 yet, and no judged run covers 0.12.

The page has results for these levels of the Bloom ladders: Understand, Apply, Analyze and Evaluate on the cognitive ladder, and Receiving, Responding, Valuing and Organization on the affective ladder. The psychomotor ladder has results from Perception to Origination. No run measures Remember, Create or Characterization.

Six models were the executors. Claude Sonnet 5.5, GPT-6.1-Sol, Gemini 3.8 Flash and GLM 5.3 Flash ran at medium effort. Kimi K3 and Grok 4.7 ran at low effort. `tests/evaluation/pairs.json` names each executor and its two judges.

A chat app, another provider's API or an agent harness such as Claude Code, Codex or Cursor adds its own system prompt, tools or memory. So a result there can differ from the results here [judgment].

## Cost notes

The rules file is a fixed input cost. These numbers use one token per 4 characters, so a provider counts differently by about 10%:

- The rules file is about 4,080 tokens (16,302 bytes). Every request sends it as input, and a sandbox run sends it again at each API step.
- With its prompt, a call of rules 0.11 sent 4,517 input tokens, against 5,726 for rules 0.10 ([form results](tests/evaluation/results/2026-11-18-rule-cuts-form-results.md)).
- The four file tools add about 274 tokens of tool schemas to each step of a sandbox run. That is the JSON of `TOOLS` in `bin/tool-sandbox.py`, 1,095 characters.
- A second turn sends the first prompt and the first answer again, so its input is about twice that of a first turn.
- Per response, an answer under rules 0.11 cost about ten times an answer under the short control "Answer first, concisely." in run R1. That is 0.0504 USD against 0.0051 USD. Most of that is output: 5,894 output tokens against 580 ([form results](tests/evaluation/results/2026-12-02-rules-0.12-form-results.md)).

The [cost page](docs/explanation/cost.md) explains each figure, and the [evaluation page](docs/explanation/what-the-evaluations-show.md) gives the token counts of the runs.

## More to read

The [documentation](docs/README.md) has tutorials, how-to guides, reference and explanation. The [files page](docs/reference/files.md) says what each file is, and [CHANGELOG.md](CHANGELOG.md) lists the changes of each version. The [release guide](docs/how-to/release-a-version.md) says how the version in `version.json` follows Semantic Versioning.

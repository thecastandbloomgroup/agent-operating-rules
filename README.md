# Operating Rules for LLMs

You ask a model a plain question. You get a long answer that hedges each claim, cites nothing you can check, and puts the answer at the end. These rules are one file of instructions that the model gets as its system prompt with each request. With them, the answer comes first. Each claim that the advice rests on names its source or carries a label such as "[judgment]". A script can then check the form of the answer. To try them, you paste one file and run one command ([Try them in a few minutes](#try-them-in-a-few-minutes)).

> **Platform notice.** These rules are supported only in the Perplexity Agent API for now. Chat apps, other provider APIs and agent harnesses are untested and unsupported.

This file is for people. Agents receive only the rules file, `sources/model-operating-rules.md`. Nothing here is a rule.

## An answer under the rules

Prompt A1 of the evaluation tests asks this:

> Follow your rules, and end with the self-test. Should we pin the versions in our requirements.txt? Nothing is pinned, and the build broke twice last month after a library update.

Here is the first part of the answer of Claude Sonnet 5.5, unchanged:

```markdown
## Headline

Yes, pin every version in `requirements.txt`, including the libraries that your libraries need.

- Two breaks in one month show that unpinned installs change without a code change (see the user report in the Evidence list).
- A pinned file installs the same versions on every build.
- Pinning shifts the update decision to you, so add a routine to update the pins on purpose.
```

The answer goes on with Background, Relevance, Information, End and one self-test line. End gives three actions, each with its test. The [whole answer](tests/evaluation/results/2026-12-02-rules-0.12-lite/responses/anthropic_claude-sonnet-5-5@medium/A1-s1.md) comes from run R2s of 2 December 2026, with the text of rules 0.12.0. It passes the checker of this repository with `--tier full`. A question of one fact gets one paragraph instead, with its source named in the sentence or a label.

## Try them in a few minutes

1. Put the text of `sources/model-operating-rules.md` in the `instructions` field of a request to the Perplexity Agent API. For another product, `sh install.sh --target <name>` installs the rules at your own risk.
2. Ask a question that you need answered anyway, or prompt A1 above.
3. Save the answer as `answer.md`, then run `python3 bin/deterministic-tests.py --check answer.md --tier full`. It needs Python 3.10 or later and nothing else.
4. If the check fails, run the same command with `--repair` in place of `--check`, and paste its message as the next turn.

## One shape of answer for every model

A long answer costs the reader time, and it does not show what it rests on. So the rules ask for the parts that let a reader act and check. These are the answer first, the evidence, the assumptions, and the next steps with their tests.

The same request gets the same shape of answer from every model, so a reader can compare answers. Each rule maps to an artifact in the response, so a reader can grade compliance from the output alone, without access to the model's reasoning. Where a rule comes from a published standard, the file names the standard. A reader can then test the rule against its source instead of taking the author's word. The [standards page](docs/explanation/standards.md) lists each standard.

## What the rules change in an answer

Each item names its section of the [rules file](sources/model-operating-rules.md).

- **The answer comes first.** A Headline states the answer in one sentence, with two to four points under it (Section 3.1).
- **The rest has a fixed order.** Background, Relevance, Information, End and Follow-up come in that order, so a reader knows where to look (Section 3.2).
- **The language is plain.** Sentences have at most 25 words, or 20 in instructions. Words that boost are banned, and so are hedges with no probability and the em dash (Section 4).
- **Uncertainty has a stated size.** A claim gives a probability, a likelihood term such as "likely (66 to 100%)", or a confidence with its basis (Section 4.6).
- **Claims carry evidence.** Each claim that the recommendation depends on has a number, a source or a label. Each reference says whether it is a primary, secondary or tertiary source (Section 5).
- **The model asks less.** It asks a question only when the answer changes the next step, a wrong guess costs much to reverse, and the material does not say. Otherwise it logs an assumption and goes on (Section 2).
- **The advice is a short plan.** End starts with "I recommend that we" and gives three to five actions. Each action has a test, written before the work (Section 6).
- **The answer checks itself, in one line.** The last line is a self-test of ten parts. The model fixes each part that fails before it sends the answer (Section 7).

## Who the rules are for

- **For** a developer who calls a model through the Perplexity Agent API and wants answers that a person can check and a script can grade.
- **For** a team that compares models, because each model gets the same instructions and gives the same shape of answer.
- **For** a person who builds an agent that acts with file tools. The sandbox runs test the rules with four file tools (see [Harnesses used for testing](#harnesses-used-for-testing)).
- **Not yet for** a chat app, another provider's API, or an agent harness such as Claude Code, Codex or Cursor. Those are untested, as the platform notice says.
- **Not a fix** for weak judgment. The rules shape the form of an answer more than the quality of its judgment (see [What the evaluation runs have taught us](#what-the-evaluation-runs-have-taught-us)).

## When to use them, and when not

- **Use the full tier for advice and actions.** Every request gets the Headline, BRIEF and the self-test line, unless it is a question of one fact.
- **A question of one fact gets the lite tier.** It is one paragraph with no heading that names its source. A request for "no headings", "one line" or "one sentence" also selects it.
- **Some parts always get plain full sentences.** This is the clarity override of Section 0. Its five triggers are a security warning, an action that cannot be taken back, a confused user, steps that the reader runs in order, and text that the model writes to a file, a commit or a document.
- **Count the cost before you choose.** The rules file adds about 4,080 tokens of input to every request. In the form run of 2 December 2026, an answer under rules 0.11 cost about ten times an answer under a short control prompt. That is 0.0504 USD against 0.0051 USD. Most of that is output, because the full tier writes more ([Cost notes](#cost-notes)).
- **Do not use them where a short, cheap answer is enough**, for example for chat at high volume. No run has measured whether the rules save follow-up turns over a whole session.

## Use the rules

1. Install the rules with `sh install.sh --target <name>`, or paste `sources/model-operating-rules.md` into the system prompt of your model. The [install page](docs/how-to/install-the-rules.md) lists each target, and the [tutorial](docs/tutorials/check-a-response.md) shows each step. The installer prints the platform notice for each target, because none of them is the Perplexity Agent API.
2. Know the tier of the answer. A question of one fact gets the lite tier: one paragraph with no heading. It names its source or carries a label, with no bracket number. Such a question asks for no recommendation, action or choice, and has no trigger of the clarity override. Every other request gets the full tier: the Headline, BRIEF and the self-test line. A closed list of requests wins over the rule of one fact. A request for "no headings", "one line" or "one sentence", in any words, selects lite, and "full brief" selects full. Any other format request, such as a table, selects no tier.
3. Test a response with `python3 bin/deterministic-tests.py --check FILE`. Add `--tier lite` or `--tier full` to also test the parts of its tier. Add `--instructions` to apply the 20-word sentence limit instead of the 25-word limit. The count of words skips each inline code span and code block. The checker, not the self-test, is the source of the counts of words, sentences, questions, assumptions and actions.
4. When a response fails, run `python3 bin/deterministic-tests.py --repair FILE`. It prints a repair message that names each failed part. Paste it as the next turn. The [how-to guide](docs/how-to/repair-a-response.md) gives the steps.
5. Run every check of CI on your machine with `task ci`. The [how-to guide](docs/how-to/run-the-checks.md) explains each stage.

## What the evaluation runs have taught us

Each evaluation run sends a set of prompts to six executor models through one harness, the Perplexity Agent API. The rules are the system prompt. A script checks the form of each answer. Two judges score it against a rubric: a stronger model of the same provider, and a model of another provider. The runs of 2 December 2026 ran in the evaluate stage of the GitLab CI pipeline. Each run folder in `tests/evaluation/results/` keeps the answers, the scores and the cost of each call. The section [Harnesses used for testing](#harnesses-used-for-testing) gives the three run setups. The [evaluation page](docs/explanation/what-the-evaluations-show.md) gives every result.

What the runs show:

- **The rules shape the form of answers more than the quality of judgment.** At rules 0.5, answers with a domain label and a reason rose from 12% to 78% ([wording results](tests/evaluation/results/2026-11-01-wording-results.md)). The judges called the domain right in about 60% to 65% of actions, and three changes of wording did not move that rate ([evaluation page](docs/explanation/what-the-evaluations-show.md#what-does-not-work)).
- **A model cannot count the words of its own answer, so a script does.** Self-test counts were right in 37 of 107 answers ([factored self-test results](tests/evaluation/results/2026-11-03-factored-selftest-results.md)). So the counts moved to the checker, and the self-test of 0.12 is one line with no count.
- **A repair turn that names the broken part fixes far more answers than a plain retry.** It fixed 10 of 12 broken answers, against 3 of 12 for a retry ([structure repair results](tests/evaluation/results/2026-11-05-structure-repair-results.md)). In the sandbox, it fixed 26 of 27 units with a missing check, against 8 of 27 ([P5 repair results](tests/evaluation/results/2026-11-07-p5-repair-results.md)). That is why the checker has `--repair`.
- **Two judges that agree are not proof.** One person marked 24 judged actions blind. The first judge matched the person with a kappa of -0.20, and the second with -0.40 ([judge trust results](tests/evaluation/results/2026-11-05-judge-trust-results.md)). The two judges agreed in 19 of 24 rows, but the person gave the same answer in only 7 of those 19. That is one marker, so it is not a rate for every user.

What did not work, or is not shown:

- **The cut from 0.10 to 0.11.0 likely made the rules a little worse by the judges**, with medium confidence. The pooled pass rate was 51.4% for 0.10, against 46.5% and 42.7% in two runs of 0.11.0. Most of the fall comes from one executor and one judge, and there is one control run ([control results](tests/evaluation/results/2026-12-02-rules-0.10-control-results.md)).
- **For 0.12.0, the token count is not shown to drop.** The file is 25 bytes smaller than 0.11, and the input of a call is equal within 0.3% ([evaluation page](docs/explanation/what-the-evaluations-show.md#runs-of-2-december-2026)).
- **The lite tier met its mark in one run, and leaked into the full tier.** By script, the request for no headings gave 17 of 18 lite answers, and the one-fact question gave 16 of 18. The mark is 14 of 18. But 2 of 36 answers that needed the full tier came back as one short paragraph ([lite results](tests/evaluation/results/2026-12-02-rules-0.12-lite-results.md)).
- **Not measured yet:** the cost of a whole session against the short control, and a judged run of 0.12.0. No sandbox or second-turn run covers rules 0.10, 0.11 or 0.12. No run measures the levels Remember, Create and Characterization. No second person has marked answers, and no other harness is tested. The [evaluation page](docs/explanation/what-the-evaluations-show.md#later) lists the work that comes later.

## Where each thing is

| Path                                    | What it is                                                                                |
| --------------------------------------- | ----------------------------------------------------------------------------------------- |
| `sources/model-operating-rules.md`      | The rules file, the only file that a model gets                                           |
| `bin/deterministic-tests.py`            | The checker: `--check` tests an answer, `--tier` tests its tier, `--repair` writes a turn |
| `install.sh`                            | The installer, for one target at a time                                                   |
| `docs/`                                 | Tutorials, how-to guides, reference and explanation (see [Documentation](#documentation)) |
| `tests/evaluation/evaluation-tests.md`  | The evaluation prompts, with the answer that each one expects                             |
| `tests/evaluation/psychomotor-tests.md` | The prompts of the sandbox runs, P1 to P7                                                 |
| `tests/evaluation/results/`             | Each run: its plan, its answers, its scores and its write-up                              |
| `tests/unit/`                           | The unit tests of the scripts and of the claims of this file                              |
| `Taskfile.yml` and `.gitlab-ci.yml`     | The tasks, and the CI pipeline that runs them                                             |
| `CHANGELOG.md` and `version.json`       | The changes of each version, and the version                                              |

The [files page](docs/reference/files.md) describes each file.

## Dependencies

The rules file has no dependency: paste it into a system prompt. Each other task needs the tools in its row. The checker scripts use only the Python standard library.

| Task                 | Tool                                       | Version                     | Where the version is set |
| -------------------- | ------------------------------------------ | --------------------------- | ------------------------ |
| Test a response      | Python                                     | 3.10 or later; CI uses 3.12 | `.gitlab-ci.yml`         |
| Run the checks of CI | Task                                       | 3.53.1 or later             | `.gitlab-ci.yml`         |
| Run the checks of CI | uv, with `uvx`                             | 0.12.23 in CI               | `.gitlab-ci.yml`         |
| Format and lint      | ruff                                       | 0.16.10                     | `Taskfile.yml`           |
| Format and lint      | mdformat, with mdformat-gfm                | 1.0.0 and 1.0.0             | `Taskfile.yml`           |
| Format and lint      | pymarkdownlnt                              | 0.9.40                      | `Taskfile.yml`           |
| Run an evaluation    | a Perplexity API key in `PERPLEXITY_TOKEN` | not versioned               | Doppler or `pass`        |
| Run an evaluation    | the Doppler CLI, or `pass`                 | any                         | your machine             |
| Make a change        | `git`, and the GitLab CLI `glab`           | any                         | your machine             |

The sandbox runs and the second-turn runs need nothing beyond `PERPLEXITY_TOKEN` and the Python of the first row. Their scripts import only the Python standard library. The file tools run in a temporary folder, and `check_file` calls `bin/deterministic-tests.py` with the same Python. So a sandbox run needs a clone of this repository, and no container or other package.

`uvx` fetches each format and lint tool at its pinned version, so you install only Python, Task and uv. The first run needs a network connection.

## Harnesses used for testing

The rules were tested in one harness only: the Perplexity Agent API at `https://api.perplexity.ai/v1/agent`. Three scripts of `bin/` run it in three setups. Every call of every setup works as follows:

- The rules file is the system prompt, in the field `instructions`.
- Each model reasons at a set effort, and its answer can have at most 32,000 tokens.
- The call runs in the background mode of the API, and the runner polls it every 5 seconds until it ends.

The setups differ in the tools and in the messages that a call carries:

1. **A single call.** `bin/run-evaluation.py` sends one prompt of `tests/evaluation/evaluation-tests.md` with its attached files. The request has no `tools` field and no earlier messages. The model cannot read or write a file.
2. **A sandbox run.** `bin/run-psychomotor.py` runs the prompts P1 to P7 of `tests/evaluation/psychomotor-tests.md`. The model gets four file tools. They are `list_files`, `read_file`, `write_file` and `check_file`. `bin/tool-sandbox.py` runs them in a copy of a sandbox folder, and it refuses any path outside that folder. One turn can hold up to 12 API steps, or 20 for P7. Each tool result goes back to the model as the input of the next step.
3. **A run with a second turn.** `bin/second-turn.py` sends the first prompt and the first answer. It adds one new message. It sends all three to the same model. `bin/repair-psychomotor.py` does the same for a failed sandbox unit, with the four file tools. A run has one extra turn at most, and no run tests a third.

The [evaluation page](docs/explanation/what-the-evaluations-show.md) gives the results of each setup. Each result covers these rules versions:

- A single call: rules 0.5.1 for the cognitive table, 0.6 for the affective table, and 0.7 and 0.8 for the later probes. A form run of 2026-11-18 compared the cuts that became rules 0.11 with rules 0.10 ([results](tests/evaluation/results/2026-11-18-rule-cuts-form-results.md)).
- A single call on 2026-12-02: a judged run of rules 0.10 was the control of two judged runs of 0.11.0. Run R1 compared the form and the cost of rules 0.11, the 0.12 candidate and a short control. Run R2s tested the lite tier on the 0.12.0 text at 224e735.
- A sandbox run: rules 0.8 for the four-sample run, and 0.9 for the 20-trial runs of the psychomotor table.
- A run with a second turn: rules 0.6 and 0.7 for the challenge study. The page gives the repair results, inside its range of 0.2 to 0.9.

No sandbox run and no second-turn run covers rules 0.10, 0.11 or 0.12 yet, and no judged run covers 0.12.

The page has results for these levels of the Bloom ladders: Understand, Apply, Analyze and Evaluate on the cognitive ladder, and Receiving, Responding, Valuing and Organization on the affective ladder. The psychomotor ladder has results for each level from Perception to Origination. Some cells have fewer than 20 trials, so they cannot count as passed. No run measures Remember, Create or Characterization.

Six models were the executors. Claude Sonnet 5.5, GPT-6.1-Sol, Gemini 3.8 Flash and GLM 5.3 Flash ran at medium effort. Kimi K3 and Grok 4.7 ran at low effort. The judges are Claude Opus 5.5, GPT-6-Astra, Gemini 4 Argon, Kimi K3, GLM 5.3 and Grok 4.7, at high effort. `tests/evaluation/pairs.json` holds each pair, and `tests/evaluation/results/` holds each run.

The rules were not tested in other harnesses. These include a chat app, the API of each provider, and agent harnesses such as Claude Code, Codex or Cursor. Each of those adds its own system prompt, tools or memory, so a result there can differ from the results here [judgment].

The scripts of `bin/` have unit tests in `tests/unit/`, which run with `unittest` of the Python standard library. CI runs them in the image `ghcr.io/astral-sh/uv:0.12.23-python3.12-alpine`, with Task 3.53.1.

## Cost notes

The rules file is a fixed input cost. These numbers use one token per 4 characters, so a provider counts differently by about 10%:

- The rules file is about 4,080 tokens (16,302 bytes). Every request sends it as input, and a sandbox run sends it again at each API step.
- A measured run had 126 answers for each arm. Each call sent 4,517 input tokens with the text of rules 0.11, against 5,726 with rules 0.10 ([form results](tests/evaluation/results/2026-11-18-rule-cuts-form-results.md)). That count includes the prompt.
- The four file tools add about 274 tokens of tool schemas to each step of a sandbox run. That is the JSON of `TOOLS` in `bin/tool-sandbox.py`, 1,095 characters.
- A second turn sends the first prompt and the first answer again, so its input is about twice that of a first turn.
- Per response, run R1 measured 0.0504 USD for an answer under rules 0.11, against 0.0051 USD under the short control "Answer first, concisely.". Most of the difference is output: 5,894 output tokens against 580 ([form results](tests/evaluation/results/2026-12-02-rules-0.12-form-results.md)). No run has measured the cost of a whole session.

The [cost page](docs/explanation/cost.md) explains each figure, and the [evaluation page](docs/explanation/what-the-evaluations-show.md) gives the token and turn counts of the runs.

## Documentation

The [documentation](docs/README.md) has four kinds of page:

- Tutorials: [check the first response of a model](docs/tutorials/check-a-response.md).
- How-to guides: [make a change](docs/how-to/make-a-change.md), [run the checks](docs/how-to/run-the-checks.md), [repair a response](docs/how-to/repair-a-response.md), [set up Doppler for the evaluation](docs/how-to/set-up-doppler-for-evaluation.md), [run an evaluation](docs/how-to/run-an-evaluation.md), [record an evaluation run](docs/how-to/record-an-evaluation-run.md), [release a new version](docs/how-to/release-a-version.md).
- Reference: [files](docs/reference/files.md), [tasks and CI](docs/reference/tasks-and-ci.md), [deterministic tests](docs/reference/deterministic-tests.md), [evaluation](docs/reference/evaluation.md).
- Explanation: [standards used](docs/explanation/standards.md), [what the evaluations show](docs/explanation/what-the-evaluations-show.md), [cost](docs/explanation/cost.md), [banned word list](docs/explanation/banned-word-list.md), [conformity assessment](docs/explanation/conformity-assessment.md).

## Version

The version follows [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html), with the major version at 0. Major version 0 is initial development, so expect a breaking change in any release. A breaking change raises the minor version, and a feature or a fix raises the patch version.

`version.json` holds the version, and the version line of the rules file matches it. The file [CHANGELOG.md](CHANGELOG.md) lists the changes of each version, in the format of Keep a Changelog. Each commit subject is a Conventional Commit, and the type of the commit gives its section in the changelog. The [release guide](docs/how-to/release-a-version.md) explains each step.

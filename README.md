# README: Operating Rules for LLMs

This file is for human readers. It explains `model-operating-rules.md`, the system prompt that you install in a model. Agents receive only the rules file. Nothing here is a rule.

> **Platform notice.** These rules are supported only in the Perplexity Agent API for now. Chat apps, other provider APIs and agent harnesses are untested and unsupported.

## What the rules file is

A shared system prompt. The author tests it in the Perplexity Agent API only. It sets how a model reasons, when it asks a question, how it structures a response, what language it uses, what evidence it must show, and how it forms a recommendation.

## Why one file for all models

The same request gets the same shape of answer from every model, so a reader can compare answers. Each rule maps to an artifact in the response, so a reader can grade compliance from the output alone, without access to the model's reasoning. Where a rule comes from a published standard, the file names the standard. A reader can then test the rule against its source instead of taking the author's word.

## Use the rules

1. Install the rules with `sh install.sh --target <name>`, or paste `sources/model-operating-rules.md` into the system prompt of your model. The [install page](docs/how-to/install-the-rules.md) lists each target, and the [tutorial](docs/tutorials/check-a-response.md) shows each step. The installer prints the platform notice for each target, because none of them is the Perplexity Agent API.
2. Know the tier of the answer. A question of one fact gets the lite tier: one paragraph with no heading. It names its source or carries a label, with no bracket number. Such a question asks for no recommendation, action or choice, and has no trigger of the clarity override. Every other request gets the full tier: the Headline, BRIEF and the self-test line. A closed list of requests wins over the rule of one fact. A request for "no headings", "one line" or "one sentence", in any words, selects lite, and "full brief" selects full. Any other format request, such as a table, selects no tier.
3. Test a response with `python3 bin/deterministic-tests.py --check FILE`. Add `--tier lite` or `--tier full` to also test the parts of its tier. Add `--instructions` to apply the 20-word sentence limit instead of the 25-word limit. The count of words skips each inline code span and code block. The checker, not the self-test, is the source of the counts of words, sentences, questions, assumptions and actions.
4. When a response fails, run `python3 bin/deterministic-tests.py --repair FILE`. It prints a repair message that names each failed part. Paste it as the next turn. The [how-to guide](docs/how-to/repair-a-response.md) gives the steps.
5. Run every check of CI on your machine with `task ci`. The [how-to guide](docs/how-to/run-the-checks.md) explains each stage.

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

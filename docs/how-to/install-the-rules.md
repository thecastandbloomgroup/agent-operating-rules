# How to install the rules

This page says how to install `sources/model-operating-rules.md` as the system prompt of a model. The rules are supported only in the Perplexity Agent API for now. Chat apps, other provider APIs and agent harnesses are untested and unsupported. So every target below except that API is an install at your own risk. The rules file has no dependency, so the install is a paste or one pointer file. The [cost page](../explanation/cost.md) gives the price: about 4,070 tokens of input on every request.

## The two install forms

1. **A pointer.** The harness reads a file that imports the rules file. Only Claude Code supports this today. The pointer follows every change to the rules file at once.

2. **A copy.** Paste the full text of the rules file where the product reads instructions. A copy goes stale when the rules change, so check it on each release:

   ```sh
   diff sources/model-operating-rules.md <your copy>
   ```

## Install with one command

`install.sh` at the repository root does either form for one target:

```sh
sh install.sh --target codex --dir <your project>
```

From outside a clone, pipe it from curl and name the repository. The clone uses your git access, so a private repository works:

```sh
curl -fsSL <raw url of install.sh> | sh -s -- --repo <repository url> --target codex
```

The script detects Claude Code from its environment, and every other target needs `--target`. It never overwrites a file that has other content. The script prints the platform notice for each target, because none of them is the Perplexity Agent API.

## Per target

Only the first row is supported. Each other row is untested.

| Target                       | Where the rules go                                                                    | Form    |
| ---------------------------- | ------------------------------------------------------------------------------------- | ------- |
| Perplexity Agent API         | The `instructions` field of each request, as `bin/run-evaluation.py` does             | Copy    |
| Another provider's API       | The `instructions` or `system` field of each request                                  | Copy    |
| Claude Code                  | `CLAUDE.md` in the repository root, with the line `@sources/model-operating-rules.md` | Pointer |
| Claude Code, every project   | `~/.claude/CLAUDE.md`, with an absolute import path                                   | Pointer |
| Claude, a Project in the app | The project instructions field                                                        | Copy    |
| OpenAI Codex CLI             | `AGENTS.md` in the repository root                                                    | Copy    |
| opencode                     | `AGENTS.md` in the project root. It reads `CLAUDE.md` only when no `AGENTS.md` exists | Copy    |
| Gemini CLI                   | `GEMINI.md` in the repository root                                                    | Copy    |
| Cursor                       | A rule file under `.cursor/rules/`, set to always apply                               | Copy    |
| GitHub Copilot               | `.github/copilot-instructions.md`                                                     | Copy    |

The file names above come from the docs of each product on 2026-11-05. Check the product's own page when an install does not take.

## This repository

This repository installs the rules for Claude Code through `CLAUDE.md`, as a pointer. So every session that changes the rules also runs under them, and a rule that hurts the work shows up here first. The README notes that no harness result existed before this install, so treat early sessions as the first trial. The [memory page](../explanation/memory.md) says where each type of memory lives, and the rules file holds none.

## Repair a broken answer

A probe showed that a named second turn repairs dropped structure: 10 of 12 answers, against 3 of 12 for a plain retry. So when an answer of a run breaks the structure, send the repair:

```sh
python3 bin/script-checks.py <run folder>
python3 bin/second-turn.py <run folder> --mode structure \
  --checks script-checks.csv --run-id <new id>
```

The second command sends one turn per broken answer, and each turn names the broken parts. The [probe results](../../tests/evaluation/results/2026-11-05-structure-repair-results.md) give the marks.

A second probe showed the same for tool work. A turn that names the missing check repaired 26 of 27 units that left a write unchecked. A plain retry repaired 8 of 27. So when a psychomotor unit fails with "no check ran after the last write", send the repair:

```sh
python3 bin/check-psychomotor.py <run folder>
python3 bin/repair-psychomotor.py <run folder> --mode named --run-id <new id>
```

Each unit starts again from the end state of its sandbox, and the turn names `check_file`. The [P5 repair results](../../tests/evaluation/results/2026-11-07-p5-repair-results.md) give the marks.

## Caveats

- An agent harness adds its own system prompt, tools, and memory on top of the rules. The evaluation results come from the bare API, so a harness result can differ [judgment].
- The rules ask for the full response structure on every answer. In a harness, that costs output tokens on each turn. The [token section](../explanation/what-the-evaluations-show.md) of the evaluations page gives the counts.
- Install one copy per target, not two. A harness that reads both a project file and a global file gets the rules twice. The models do not handle a duplicate well [judgment].

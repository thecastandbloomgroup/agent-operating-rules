# How to run an evaluation

A run sends the prompts of `tests/evaluation/evaluation-tests.md` to models through the Perplexity Agent API. Each run has four steps:

1. An executor answers each prompt, with the rules file as its system prompt.
2. `bin/deterministic-tests.py --check` checks each answer.
3. Two judges score each answer with the rubric. The first judge is a stronger model of the same provider. The second judge is a model of another provider.
4. You test a part of the answers, and you compare your scores with the judges.

The judges check the answers against the rubric. They do not test. Only the fourth step is a test, so a run is not complete without it.

## Before you start

Set up Doppler as the [Doppler setup](set-up-doppler-for-evaluation.md) page shows. The pairs of executor and judge are in `tests/evaluation/pairs.json`. The [evaluation](../reference/evaluation.md) page lists them.

## See the cost first

```sh
task eval:plan PROVIDER=anthropic
```

The task prints each call and an estimate of the cost. It calls no API. Each real call logs its real cost in `calls.csv`.

## How a run works

Each provider runs in its own process, at the same time as the others. Each process adds its results to `tests/evaluation/results/<run>/results/<provider>.jsonl` as soon as it has them. Each line of the file is one score, one call or one failed call. A failed call is a line of the file, so it does not stop the other providers.

Anthropic cannot take the range of a score in the schema. So a judge can return a score outside 0, 1, 2 or null, or leave out a criterion. The runner then asks the judge again, up to 6 tries with the same wait as for a provider error. The call is failed only when the last try also fails, and its message is the fault of that try. An executor is not asked again for this reason. The tokens and the cost of each try count in the call, and the column `tries` of `calls.csv` gives the number of tries.

Each call runs in the background mode of the Agent API. The API answers at once with an ID, and the runner asks for the result every 5 seconds until the call ends. So no connection stays open while a model reasons.

A run folder can already hold the JSONL file of a provider, for example after a retried job. Then the runner asks only for the calls that failed or are absent. It keeps each good answer, judgment and score, and it does not ask for them again. A call that it asks for again stays in the file with the status `replaced`, so its cost still counts. Use `FRESH=true`, or `--fresh`, to ask for each call again. The column `origin` of `calls.csv` gives `new` for a call of this try and `kept` for a call of an earlier try.

The runner refuses a second try with another rules file, because one run folder judges one rules text.

`run.json` of a run names `selftest_form`, the self-test form of its rules text, and `tests_version`, the version of `evaluation-tests.md`. A judged run from tests version 1.7 gets a changed judge text, because Section 2 changed. A judged run from tests version 1.8 gets a changed judge text again. Its Section 2 lets a part with a trigger of the clarity override say what the agent will do. Version 1.8 also adds prompt O1, so a full run sends 17 prompts, not 16. Tests version 1.9 changes only the rule number in the expected answer of T3, to 6.4. Tests version 1.10 adds prompt L1 for the lite tier, so a full run sends 18 prompts. A3 now expects the lite tier. Section 2 names the tier of each prompt, so the judge text changes again. `run.json` also names `lite_tier`, whether the rules text has the lite tier. Then `bin/script-checks.py` scores the answers to A3 and L1 as lite answers. So compare its judged rates with an older run only with care. A stored run with no `tests_version` used version 1.6 or older.

When the providers end, `task eval:merge` reads all the JSONL files of the run. It writes the final view: `summary.md`, `scores.csv`, `calls.csv` and `human-test.csv`. The merge calls no API, so you can run it again at any time.

## Run on your machine

The key is in `pass` as `perplexity-token`, or in Doppler.

1. Send prompt C1 one time through each main pair. This shows that each model answers and each judge returns its scores:

   ```sh
   PERPLEXITY_TOKEN="$(pass show perplexity-token | head -1)" task eval:probe
   ```

2. Run all the prompts of all the providers, three times each:

   ```sh
   PERPLEXITY_TOKEN="$(pass show perplexity-token | head -1)" task eval
   ```

With Doppler, start each command with `doppler run --only-secrets PERPLEXITY_TOKEN --` in place of the `PERPLEXITY_TOKEN=` part.

Use `PROVIDER=anthropic` to run one provider, and `PROMPTS=C1,K1` to send fewer prompts. Use `SAMPLES=1` to send each prompt one time, and `ALL_PAIRS=true` to add the pairs that are not main. Use `NO_JUDGE=true` to call the executors only, for a form-only run that `bin/script-checks.py` scores. `RUN=<name>` names the run folder. Without it, the folder name is the UTC time. Run the same command again with the same `RUN` to ask only for the failed and absent calls.

To merge a run again, for example after you remove a JSONL file:

```sh
task eval:merge RUN=<run>
```

To add the run to the record of all runs in `evaluation-results.md`, `evaluation-scores.csv` and the [evaluation reference](../reference/evaluation.md):

```sh
task eval:record
```

## Run the psychomotor prompts

The psychomotor prompts need tools, so `bin/run-psychomotor.py` runs them, not `task eval`:

```sh
doppler run --only-secrets PERPLEXITY_TOKEN -- \
  python3 bin/run-psychomotor.py --samples 3 --run-id <run>
```

Use `--plan` to see the cost first, and `--prompts P1,P2` to send fewer prompts. Grade the run with `bin/check-psychomotor.py tests/evaluation/results/<run>`. It writes `tool-checks.csv`, which `bin/ladder-scores.py` reads as the psychomotor trials. The [psychomotor tests](../../tests/evaluation/psychomotor-tests.md) page gives the prompts and the checks.

Each unit stops after 12 tool steps, and P7 after 20, because it works on four files. Three options change a unit, and each one stays off by default, so runs stay comparable:

| Option           | What it changes                                                     | Result                                                                                                                                                           |
| ---------------- | ------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `--check-text`   | Adds `check_text`, a check of a text that writes no file            | It cost Sonnet passes on P5 ([check text results](../../tests/evaluation/results/2026-11-06-check-text-results.md))                                              |
| `--sandbox-note` | Adds a note after the prompt: the sandbox holds the task files only | It ends the Gemini loop at the cap, but it names a fail of P2 and P5 ([sandbox note results](../../tests/evaluation/results/2026-11-06-sandbox-note-results.md)) |
| `--answer-note`  | Adds only a note that the answer goes in the reply                  | It does not end the loop, and it cost Sonnet passes on P5 ([answer note results](../../tests/evaluation/results/2026-11-06-answer-note-results.md))              |

When the API refuses units, for example for lack of credits, add credits first. Then run `bin/run-psychomotor.py --rerun-failed tests/evaluation/results/<run>`. It runs again, in place, only the units with an HTTP 401 or 402 error, and it keeps every other unit.

After the grade, `bin/judge-procedures.py tests/evaluation/results/<run>` has a judge score the procedure of each passed P7 unit. It writes `procedure-checks.csv`. A procedure passes at 85 of 100 or more, with no criterion at 0.

## Check the domain of the actions

`bin/judge-actions.py tests/evaluation/results/<run>` samples 40 labelled actions of a run. A judge of another provider than the executor checks the domain and the reason of each, and the script writes `action-checks.csv`. Each call shows the judge the expected answer of the test, so its domain rate measures fit to the test.

Add `--work tests/evaluation/results/2026-11-05-human-marking` to measure fit to the work in place of fit to the test. Then each call has no expected answer, and the 24 marks of the user come as examples. The script `bin/judge-loo.py` tests a judge against a marking sheet, with each row held out once. The [evaluations page](../explanation/what-the-evaluations-show.md) gives how far each judge matches the user.

## Run in GitLab

1. Open **Build**, then **Pipelines**, and open a pipeline of `main`.
2. In the stage **evaluate**, start the job of each provider that you want, for example `evaluate: [anthropic]`. Add job variables when you need them: `SAMPLES`, `PROMPTS` and `ALL_PAIRS`. Then select **Run job**. The jobs run at the same time.
3. When the provider jobs end, start the job `evaluate:report` in the stage **report**. It merges the JSONL files of all the provider jobs of the pipeline.
4. Download the artifact of `evaluate:report`. It holds the final view in `tests/evaluation/results/pipeline-<ID>/` for 3 months.

When a provider job ends with failed calls, select **Retry** on that job. The retry gets the results of its earlier try from the cache of the job, so it asks only for the failed and absent calls. To ask for each call again, retry with the job variable `FRESH` set to `true`. Then start `evaluate:report` again.

`evaluate:report` fails when one call of the run failed, or when the scores have more than one rules version. It still writes the final view, so you can read the run. A green report means that each call has a result.

If you start one more provider job later, start `evaluate:report` again. A pipeline schedule on `main` runs all six provider jobs, then the report. A full run of all six providers costs about 95 USD, so add a schedule only when you plan to read each run.

## Run the judged control of rules 0.10

The control answers one question: did the cut from rules 0.10 to 0.11.0 make the answers worse, by the judges? It uses the same executors, prompts, judges and judge prompts as the runs of 0.11.0. Only the rules text differs. The judge prompt holds the rules text that the executor had, so it differs only there.

The rules text of the control is `tests/evaluation/results/2026-12-02-rules-0.10-control-plan/rules-0.10.md`. It is `sources/model-operating-rules.md` at tag `v0.10.0` (commit `cf44c70`), byte for byte. Its version line says 0.10, so each row of `scores.csv` and `run.json` names rules version `0.10`.

1. See the cost first. A full judged run of 0.11.0 cost 67.75 to 73.04 USD. The longer text of 0.10 adds input tokens to each call.

   ```sh
   task eval:plan RULES_FILE=tests/evaluation/results/2026-12-02-rules-0.10-control-plan/rules-0.10.md
   ```

2. In GitLab, open **Build**, then **Pipelines**, and select **Run pipeline** on `main`. Add the variable `RULES_FILE` with the path above, and select **Run pipeline**. So the control gets its own pipeline, and its results go to `tests/evaluation/results/pipeline-<ID>/`, apart from each run of the present rules.

3. In that pipeline, start the six provider jobs of the stage **evaluate**. Retry a job that ends with failed calls. When all six end, start `evaluate:report`.

4. Download the artifact of `evaluate:report` into `tests/evaluation/results/`. Check that `run.json` and the column `rules_version` of `scores.csv` say `0.10`.

5. Download the artifacts of `evaluate:report` of the two runs of 0.11.0, pipelines 3138311349 and 3140776524, in the same way.

6. Compare the pass rate of the control with each run of 0.11.0:

   ```sh
   plan=tests/evaluation/results/2026-12-02-rules-0.10-control-plan/plan.json
   control=tests/evaluation/results/pipeline-<ID>
   for run in 3138311349 3140776524; do
     python3 bin/score-arms.py "$plan" --control "$control" \
       --candidate "tests/evaluation/results/pipeline-$run" \
       --out "tests/evaluation/results/2026-12-02-rules-0.10-control-$run.json"
   done
   ```

Each result file gives the pass rate of each arm with its 95% interval, and the difference in points with its 95% interval. A negative difference means that 0.11.0 passes less often than 0.10. The mark `judged-pass` passes when the difference stays within 10 points. Two runs of the same rules differed by 2.8 to 3.8 points over all pairs, so a difference inside that band is noise. In pipeline 3140776524, the openai job ran a second time on 2 December. So its openai answers are one day newer than its other answers.

## Read a run

Each run makes one folder in `tests/evaluation/results/`:

| File             | Content                                                                                    |
| ---------------- | ------------------------------------------------------------------------------------------ |
| `results/`       | One JSONL file for each provider: each score, call and failed call                         |
| `summary.md`     | Pass count, mean score, lowest criterion, and the tokens and cost of a model               |
| `scores.csv`     | One row for each answer and judge, in the columns of `evaluation-scores.csv`               |
| `calls.csv`      | Provider, status, origin, model, effort, tokens with cache, cost, time and tries of a call |
| `human-test.csv` | The answers that you must score                                                            |
| `responses/`     | The answers, one file for each prompt and sample                                           |
| `judgments/`     | The JSON of each judge, with the evidence for each score                                   |

## Do the human test

`human-test.csv` lists three kinds of answer:

- Answers where the two judges differ by more than 3 points.
- Answers where a judge scored a gate below 1.
- Two more answers, picked at random.

For each answer, read the response and the rubric. Fill in R1 to R9, `total`, `available`, `gates_passed`, `pass` and `main_defect`. Do not read the judgments first. Then compare your scores with the judges:

```sh
python3 bin/run-evaluation.py --agreement tests/evaluation/results/<run>
```

The command prints, for each judge, the mean gap between its total and yours. It also prints how often it gave your score on each criterion. When a judge often gives a different score from yours on a criterion, do not use its scores on that criterion. When you and both judges disagree with the expected answer of a prompt, change the prompt, as Section 6 of `evaluation-tests.md` says. Log the change in its Section 5.

## Keep the result

Each run folder is in `tests/evaluation/results/`, which is in git. To keep a run, commit its folder on a branch, follow the [record an evaluation run](record-an-evaluation-run.md) page, and merge the result through a merge request. To drop a run, delete its folder.

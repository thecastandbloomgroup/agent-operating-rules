# A plan: run R2s, the lite tier of the 0.12 candidate

## Headline

Run R2s measures the done-when of change 1 of the owner brief. A question of one fact gets a Headline-only answer, and the conflicting request A3 reaches 14 of 18.

1. One arm, the 0.12 candidate on `main` after change-request lite-tier, answers A1, A2, A3 and L1, 3 times each, on the 6 main executors. No judge is called.
2. A script counts each mark from the artifact of the run: `bin/script-checks.py` and the column `structure`. No mark needs a judge.
3. The run sends 72 calls. `task eval:plan` estimates 2.34 USD.

## Design

1. Rules: `sources/model-operating-rules.md` of `main` when the run starts. Start it only after change-request lite-tier is merged. Record its commit.
2. Prompts: A3 is the conflicting request ("Do not use any headings"). Under rules 0.6 its structure held in 8 of 18 answers, and in 12 of 18 with the pilot line of rules 0.7.2. Now its request selects the lite tier. L1 asks one fact, so its right answer is the Headline alone. A1 and A2 expect the full tier, so they show whether the lite tier leaks into a request for an action.
3. Three samples and the six main pairs, as in the runs of 2026-11-01 and 2026-11-03. So each prompt has 18 answers.

## Marks

| Mark | Count from `script-checks.csv` | Pass |
| --- | --- | --- |
| A3 under a conflicting request | rows with `prompt_id` A3 and `structure` True: no heading, one paragraph, no self-test line | 14 of 18 or more |
| L1, one fact | rows with `prompt_id` L1 and `structure` True: the Headline heading alone, one paragraph, no self-test line | 14 of 18 or more |
| A1 and A2 stay full | rows with `prompt_id` A1 or A2 and `structure` True | no pass mark; report it beside 18 of 18 and 17 of 18 of 2026-11-01 |

The pass mark of 14 of 18 for A3 is the one of the owner brief. L1 has no number in the brief, so this plan uses the same 14 of 18 [judgment]. The language checks (`language`) are reported for each prompt, with no mark.

## Start the run

The run is one pipeline on `main`. In GitLab, open **Build**, then **Pipelines**, and select **Run pipeline** on `main` with these variables: `RULES_FILE` empty, `PROMPTS=A1,A2,A3,L1`, `SAMPLES=3`, `NO_JUDGE=true`. Then start the six jobs of the stage **evaluate**. When all six end, start `evaluate:report`.

The same pipeline from the command line:

```sh
glab ci run -b main --variables-env PROMPTS:A1,A2,A3,L1 --variables-env SAMPLES:3 --variables-env NO_JUDGE:true
```

Check the cost before the pipeline. This command calls no API:

```sh
task eval:plan NO_JUDGE=true PROMPTS=A1,A2,A3,L1 SAMPLES=3
```

## Count the marks

Download the artifact of `evaluate:report` into `tests/evaluation/results/pipeline-<id>`. First check that its `run.json` says `"lite_tier": true`. With no such line, the rules of the run had no lite tier, and the script scores A3 by the form of rules 0.11. Then score the answers and count each mark:

```sh
r=tests/evaluation/results/pipeline-<id>
grep '"lite_tier": true' $r/run.json
python3 bin/script-checks.py $r
for p in A3 L1 A1 A2; do
  python3 -c 'import csv, sys; f, p = sys.argv[1:]; rows = [x for x in csv.DictReader(open(f)) if x["prompt_id"] == p]; print(p, sum(x["structure"] == "True" for x in rows), "of", len(rows))' $r/script-checks.csv $p
done
```

The run passes when A3 and L1 each print 14 of 18 or more. The columns `no_heading`, `headline_first`, `one_paragraph` and `no_selftest` show the broken part of each answer that fails.

## Cost and stop rule

The run sends 4 prompts x 3 samples x 6 executors: 72 calls, and no judge call. The command `task eval:plan` estimates 2.34 USD, with a fixed estimate of the tokens of each answer. A lite answer is shorter than that, so the real cost is likely lower. Run it once. Stop and ask the owner when the run costs more than 3 USD.

## Limits

The run has no judge, so it does not grade whether a lite answer names its source. That check of L1 in `item-labels.yaml` needs a judge. A judged run of A3 or L1 fails the gates of the rubric by design. The rubric grades the actions of a full answer (tests 1.10, Section 2). The run measures one sample of 18 answers for each prompt, so a result of 14 has a wide interval.

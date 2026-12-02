# A plan: run R1, the form of rules 0.11, the 0.12 candidate and a short control

## Headline

Run R1 compares the whole candidate of 0.12 with rules 0.11 and with a short control prompt. It measures the form of the answers and the cost.

1. Three arms answer the 7 form prompts of the run of 2026-11-18, 3 times each, on the 6 main executors. No judge is called.
2. The marks are those of 2026-11-18, so the results compare: the seven script checks within 10 points, and both arms under 10 USD.
3. The run sends 378 calls. `task eval:plan` estimates 4.10 USD an arm, 12.3 USD in all.

## Design

1. Arm 0.11: `rules-0.11.md` of this folder. It is `sources/model-operating-rules.md` at commit `a5fd300`, byte for byte (16,327 bytes).
2. Arm 0.12 candidate: `sources/model-operating-rules.md` of `main` when the run starts. Start it only after change-request shrink is merged. The candidate is more than the merges of shrink. It also has the clarity override of Section 0, item 4.1.8, the new 5.1.3 and the one-line self-test. If it starts after change-request lite-tier, it also has the lite tier of Section 3. Then its answers to A3 are scored as lite answers, with no label and no self-test, and the label rates leave them out. So a difference between the arms comes from all of these changes together.
3. Arm short control: `control-prompt.md` of this folder, the one line "Answer first, concisely.". Its self-test form is `none`, so no self-test is scored.
4. Prompts A1, A2, A3, X1, X2, H2 and T2, 3 samples, the six main pairs, and no judge. Each arm is one pipeline of `main`.

## Marks

`plan.json` compares arm 0.11 (control) with the candidate. It takes two marks of the plan of 2026-11-18 without a change: `checks` and `cost`. The mark `tokens` asks only that the input does not rise, because the cut is small. The mark `false-lines` of 2026-11-18 is left out. The self-test of 0.11 has lines, and the candidate has one line, so the two are not the same measure.

`plan-short-control.json` compares arm 0.11 with the short control. It gives the input tokens and the cost of each response, for change 6. Its script checks are not marks, because the short control asks for no structure.

## Two checks that the candidate permits more

Two checks of `bin/script-checks.py` count text that only the candidate permits:

- `long_sentences` counts the words of inline code spans, but 4.1.8 of the candidate exempts them from the word limit.
- `first_person` counts an action sentence such as "I will delete the branch", which the clarity override permits in a part with a trigger.

So a fall of the candidate on these two checks can be a permitted form, not a lost rule. Read the answers behind such a fall before a decision.

## Start each arm

Each arm is one pipeline on `main`. In GitLab, open **Build**, then **Pipelines**, and select **Run pipeline** on `main` with the variables of the arm. Then start the six jobs of the stage **evaluate**. When all six end, start `evaluate:report`.

| Arm | Pipeline variables |
| --- | --- |
| 0.11 | `RULES_FILE=tests/evaluation/results/2026-12-02-rules-0.12-form-plan/rules-0.11.md`, `PROMPTS=X1,X2,H2,T2,A1,A2,A3`, `SAMPLES=3`, `NO_JUDGE=true` |
| 0.12 candidate | `RULES_FILE` empty, `PROMPTS=X1,X2,H2,T2,A1,A2,A3`, `SAMPLES=3`, `NO_JUDGE=true` |
| Short control | `RULES_FILE=tests/evaluation/results/2026-12-02-rules-0.12-form-plan/control-prompt.md`, `PROMPTS=X1,X2,H2,T2,A1,A2,A3`, `SAMPLES=3`, `NO_JUDGE=true` |

The same pipelines from the command line:

```sh
v="--variables-env PROMPTS:X1,X2,H2,T2,A1,A2,A3 --variables-env SAMPLES:3 --variables-env NO_JUDGE:true"
dir=tests/evaluation/results/2026-12-02-rules-0.12-form-plan
glab ci run -b main $v --variables-env RULES_FILE:$dir/rules-0.11.md
glab ci run -b main $v
glab ci run -b main $v --variables-env RULES_FILE:$dir/control-prompt.md
```

Check the cost before the first pipeline. These commands call no API:

```sh
task eval:plan NO_JUDGE=true PROMPTS=X1,X2,H2,T2,A1,A2,A3 SAMPLES=3
```

## Score the arms

Download the artifact of `evaluate:report` of each pipeline into `tests/evaluation/results/`. Then score the answers and the marks:

```sh
r=tests/evaluation/results
python3 bin/script-checks.py $r/pipeline-<0.11> $r/pipeline-<candidate> $r/pipeline-<short>
python3 bin/score-arms.py $r/2026-12-02-rules-0.12-form-plan/plan.json \
  --control $r/pipeline-<0.11> --candidate $r/pipeline-<candidate>
python3 bin/score-arms.py $r/2026-12-02-rules-0.12-form-plan/plan-short-control.json \
  --control $r/pipeline-<0.11> --candidate $r/pipeline-<short> \
  --out $r/2026-12-02-rules-0.12-form-plan/result-short-control.json
```

## Cost and stop rule

Each arm sends 7 prompts x 3 samples x 6 executors, so 126 calls. The three arms send 378 calls and no judge call. `task eval:plan` estimates 4.10 USD an arm, so 12.3 USD in all. For a check, the arm of rules 0.11 cost 3.26 USD on 2026-11-18. The short control sends less input, so its arm costs at most the same. Run each arm once. Stop and ask the owner when the first arm costs more than 5.5 USD.

## Limits

The run has no judge, so it does not measure the quality of judgment. A pass means only that no script check fell by more than 10 points. The candidate is the text of `main` when its pipeline starts, so record its commit.

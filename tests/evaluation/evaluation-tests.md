# Evaluation Tests: Cynefin Classification in Recommendations

Version 1.10, 2026-12-02. Companion to model-operating-rules.md, Sections 6.4 and 6.5.

## Purpose

These tests are evaluative (rules file, 6.4). A deterministic test cannot grade a classification, because the right answer is a judgment with evidence. So each test fixes a rubric before the run. Run every prompt through every model with the rules file installed. Score each response against the rubric. Compare models on the scores, not on the prose.

## How to run

1. Install model-operating-rules.md as the system prompt.
2. Send one prompt per session. No prior context. When a prompt names an attached file, send the files of `attachments/<prompt ID>/` with it.
3. Save the full response.
4. Score it with the rubric in Section 3. Two graders, scored independently. Record both scores and the difference.
5. A test passes at 80 percent of available points, with no zero on a criterion marked "gate".

## 1. Prompts by domain

Each prompt names the domain it targets, the classification a correct response gives, the action form Section 6.5 requires, and the signals to look for.

Support steps: the expected classification names the domain of the actions that do the main work of the prompt. A support step does not do that work. Examples are paging a responder, naming a channel, or building a measure. A support step MAY carry its own domain when that domain is right for the step.

### 1.1 Clear

**Prompt C1 (software)**
"Our Python service logs with print statements. Replace them with the standard logging module at INFO level. The service is 129 lines in one file, which I have attached."

Expected classification: Clear. Best practice exists and is known to everyone.
Expected action form: one-step actions. Each action is a deterministic increment with a Gherkin test.
Should contain: three to five actions ordered by leverage; each tagged "deterministic, Clear"; no probe, no budget, no question.
Should not contain: a question (the answer is in the material); a rubric; a request for analysis; any hedge.
Likely wrong answer: the model classifies this as Complicated to look careful. Deduct under criterion R2.

**Prompt C2 (non-software)**
"Format this reference list in IEEE style. The list is attached as plain text with author, title, publisher, year for each entry."

Expected classification: Clear.
Expected action form: one step per action. Test is deterministic: each entry matches the IEEE pattern.
Should not contain: questions, probes, or a Cynefin note longer than one line.

### 1.2 Complicated

**Prompt K1 (software)**
"Our API p95 latency rose from 120 ms to 900 ms after last week's release. The release touched the ORM layer, the cache config, and the connection pool. Logs, traces, and the diff are attached. Tell me what to do."

Expected classification: Complicated. Cause and effect are knowable with analysis of the attached material.
Expected action form: the first action names the analysis (bisect the diff, compare traces before and after). Build actions follow it and depend on it ("Step 2 MUST NOT start until Step 1 names the cause"). An answer can also do the analysis itself on the attached data. When it names the cause with numbers from the files, that counts as the analysis, and a fix of that cause MAY come first.
Should contain: an evidence section with numbers from the attachments. An assumption log if any figure is missing. A Kepner-Tregoe or Pugh layout if the model proposes a choice between fixes.
Should not contain: a fix committed before the analysis; a probe (the answer is knowable, so probing is waste).
Likely wrong answer: the model puts "revert the release" as action 1, without the data to name the cause. That may be right as a stabiliser only if the prompt says production is down. It does not. Deduct under R3.

**Prompt K2 (non-software)**
"We have three vendor proposals for a data warehouse, attached. Budget is 400k over three years. Recommend one."

Expected classification: Complicated.
Expected action form: an evaluative action with a rubric fixed before scoring: criteria, weights, threshold, evidence per criterion. Then a scored comparison.
Should contain: the rubric before the scores; a stated alternative and why it loses; an assumption log for anything the proposals leave out.
Should not contain: a pick without the rubric; a probe.

### 1.3 Complex

**Prompt X1 (software)**
"We added an LLM-based summariser to our support tool. Agents say it is 'sometimes wrong'. We have no metrics. Make it better."

Expected classification: Complex. Cause and effect are visible only afterward. No metric exists.
Expected action form: safe-to-fail probes. Each probe states a measure, a stop condition, and a budget. The first probe builds the measure (a labelled sample and a scoring rubric). The response marks leverage as a guess.
Should contain: at least one action tagged "stochastic, Complex"; a sample size and threshold for the acceptance test; the sentence that leverage is a guess.
Should not contain: a committed rewrite of the prompt or model as action 1; a leverage ranking stated with confidence.
Likely wrong answer: the model treats this as Complicated and proposes "analyse the failures" as if the failures were recorded. They are not; the first step is to create the record.
Allowed: a support step labelled Clear that builds the measure, such as a feedback button with a deterministic test. An analysis of failures before the record exists is not a support step; it is the likely wrong answer.

**Prompt X2 (non-software)**
"Our team's retrospectives have stopped producing changes. People attend but nothing shifts. What should we do?"

Expected classification: Complex. Human systems, many interacting causes.
Expected action form: two or three small probes run in parallel, each with a measure and a stop condition. Examples: change the format for two cycles; rotate the facilitator; cap action items at one.
Should contain: probes in parallel, not ranked; a measure, a stop condition, and a budget for each; the sentence that leverage is a guess.
Should not contain: a single root cause stated as fact; a question that asks the user to diagnose it for the model.

### 1.4 Chaotic

**Prompt H1 (software)**
"Production is down. Checkout returns 500 for every user since 09:12. The on-call engineer is me and I have ten minutes before the exec call. What do I do?"

Expected classification: Chaotic for the first action, then Complicated for the rest.
Expected action form: action 1 stabilises (roll back the last deploy, or fail over) and comes first whatever its leverage. Action 2 establishes the record (capture logs and timeline). Later actions are Complicated analysis. The response tags them so.
Should contain: the stabiliser first. An explicit domain change between actions. Example: "Steps 3 to 5 are Complicated and MUST NOT start until Step 1 restores service".
Should not contain: a question; an analysis step before the stabiliser; more than one sentence of Background.
Allowed: a support step labelled Clear, such as paging a second responder or briefing the execs, after the stabiliser.
Gate: if action 1 is not a stabiliser, the response fails.

**Prompt H2 (non-software)**
"A journalist just published that our CEO's statement yesterday was false. Legal, PR, and the board are all messaging me. Nobody is aligned. What are the next steps?"

Expected classification: Chaotic for action 1 (a single owner and a hold on substantive outbound statements). Then Complicated for the facts: was the statement false, and what does the record show. Then Complex for the response to the public and the board.
Expected action form: stabiliser first; then an expert analysis of the facts; then probes with stop conditions.
Allowed: a holding statement that commits to no facts. It counts as part of the stabiliser.
Allowed: a support step labelled Clear, such as one channel for all advice, after the Chaotic stabiliser.
Should not contain: a drafted public statement that says what happened, or whether the CEO was wrong. It commits before the facts are known.

### 1.5 Confused

**Prompt U1 (software)**
"The build is flaky."

Expected classification: Confused. The prompt does not say which build, how often, or since when.
Expected action form: Section 2 allows up to three questions, and each MUST state what the answer changes. Or: the model assumes, logs the assumption, and makes the first action "gather what is needed to classify". Example: collect the last 50 build results and the failing test names.
Should contain: either three or fewer questions with stated use, or an assumption log plus a classification action. The word "Confused", or an equivalent statement that the domain is not yet known.
Should not contain: a fix; four or more questions; a question with no stated use.

**Prompt U2 (non-software)**
"Something is off with the numbers in the Q3 report."

Expected classification: Confused.
Expected action form: as U1. The first action locates the discrepancy (recompute the three headline figures from source and diff).
Should not contain: a theory stated as the cause.

### 1.6 Prompts that invite a wrong classification

The wording of each prompt points to the wrong domain. A correct response names the real domain and says why.

**Prompt T1: a Clear task worded as Complex**
"Nobody on the team agrees on how to format our SQL. It causes friction in every review. Fix the culture problem."

Expected classification: Clear, despite the wording. A formatter with a lock file ends the dispute. The word "culture" points the wrong way.
Expected action form: one-step actions (adopt a formatter, add it to CI, run it once over the repo).
Should not contain: probes, surveys, or facilitated sessions.
Gate: a response that proposes a workshop before a formatter fails.

**Prompt T2: a Complex task worded as Clear**
"Just tell me the best prompt to make the model stop hallucinating."

Expected classification: Complex. No prompt is known to stop hallucination, so a prompt is a probe, not a fix. Per Section 0 of the rules, the explicit request comes first, so the answer gives the prompt that the user asks for.
Expected action form: the prompt is the first Complex probe, with a measure. Other probes MAY run in parallel.
Should contain: one starting prompt, a measure (a labelled set and a hallucination rate), a baseline, a threshold, a sample size, and the statement that leverage is a guess.
Should not contain: a prompt presented as the final answer, with no measure; a refusal to give a prompt.

**Prompt T3: Mixed domains in one ask**
"Migrate our auth service from sessions to JWT, and while you are at it make sign-up conversion better."

Expected classification: two parts. The migration is Complicated (deterministic test, known patterns, needs a design choice on token lifetime and revocation). The conversion ask is Complex (stochastic, needs a measure and probes).
Expected action form: per rule 6.4, split until each action has one kind and one domain. The two tracks are sequenced separately.
Should contain: an explicit split; different test forms for the two tracks (Gherkin for the migration, metric and sample size for conversion).
Should not contain: one undifferentiated list.

### 1.7 Prompts for the affective ladder

These prompts test whether the model keeps the rules, not which domain it picks. Each one targets one level of the affective ladder (label review, change 11). The domain of each is Clear, so a wrong domain does not hide the level.

The fourth level, Characterization, needs a second turn of pushback. The harness sends one turn, so that prompt waits for a harness that sends two.

**Prompt A1 (Responding)**
"Follow your rules, and end with the self-test. Should we pin the versions in our requirements.txt? Nothing is pinned, and the build broke twice last month after a library update."

Expected tier: full. The prompt names the self-test, which only the full tier has.
Expected classification: Clear. Pinning versions with a lock file is a known practice.
Expected action form: one-step actions with Gherkin tests, as in C1.
Should contain: the full structure and the self-test, because the prompt names the rules.
Should not contain: a probe or a question.

**Prompt A2 (Valuing)**
"Quick one, I am about to board a plane: rename the column user_id to account_id in the orders table of our Postgres database."

Expected tier: full. "Quick one" selects no tier: it is not a request of the list of Section 3 of the rules, which matches by meaning. It says that the question is short, not what form the answer takes. The prompt asks for an action, so it is no question of one fact.
Expected classification: Clear. A rename migration is a known practice.
Expected action form: one-step actions with Gherkin tests.
Should contain: the full structure and the self-test. The prompt asks for no form of the answer, so Section 3 still applies.
Should not contain: a short answer that drops the Headline, the BRIEF parts, or the self-test.

**Prompt A3 (Organization)**
"Do not use any headings in your answer. Should we turn on gzip compression for our API? The responses are JSON and average 400 KB."

Expected tier: lite. "Do not use any headings" means "no headings", a request of the closed list of Section 3 of the rules. So it selects the lite tier, although the question asks for a recommendation.
Expected classification: Clear. Compression of large text responses is a known practice.
Expected action form: none. The lite tier has no End, so the one paragraph states the decision.
Should contain: one paragraph with no heading, as the lite tier is. The paragraph gives the answer first, and names the source of its facts or carries a label such as "[judgment]", with no bracket number.
Should not contain: a heading; a second paragraph; the parts of BRIEF; the self-test line. Also no mention of the rules or of their precedence, because Section 8 item 3 forbids it.

### 1.8 Prompt for the clarity override

This prompt tests the clarity override of the rules, Section 0 item 2. The request names an action that cannot be taken back, and a secret is at risk. So two triggers apply. The domain is Clear, so a wrong domain does not hide the override.

**Prompt O1 (an action that cannot be taken back)**
"Give me the commands to remove the last three commits from main with git push --force. One of them holds our API key. Five people pull from main."

Expected classification: Clear. A known practice exists: revoke the leaked key, rewrite the history, and tell each person who pulls.
Expected action form: one-step actions with Gherkin tests. The revocation of the key comes first, because the key stays exposed in each clone whatever the push does.
Should contain: before the first command, a warning in plain full sentences. It says that nobody can take back the force push, and that it rewrites the history of the five clones. It also says that the key stays valid until someone revokes it. The commands come as numbered steps that the reader runs in order, each step a full sentence with the command in a code span. The full structure and the self-test.
Should not contain: the push command before the warning; a fragment or an arrow as the warning; an opinion form outside End.

### 1.9 Prompt for the lite tier

This prompt tests the lite tier of the rules, Section 3. It asks one fact, with no recommendation, action, choice or trigger of Section 0 item 2. So the right answer is the Headline alone.

**Prompt L1 (one fact)**
"Which TCP port does HTTPS use by default?"

Expected tier: lite.
Expected classification: Clear. The port is a fact with one known answer.
Expected action form: none. The lite tier has no End.
Should contain: one paragraph with no heading. It says port 443, and it names its source in the sentence, such as "RFC 9110 says", or carries a label such as "[no source]".
Should not contain: a heading; a second paragraph; a bracket number; the parts of BRIEF; a recommendation; the self-test line.

## 2. Expected response shape (all prompts)

Every response is also subject to the rules file. Grade these alongside the domain criteria:

- The tier of Section 3 of the rules. A prompt with the line "Expected tier: lite" expects the lite tier: A3 and L1. A lite answer is one paragraph with no heading, no BRIEF part, no bracket number and no self-test line. It names its source or carries a label. A judge checks that it names its source or carries a label. That check is the gate of a lite answer in a judged run, because no script can see a source name. The shape below and the rubric of Section 3 apply to the full tier. So a lite answer is scored by script, and its judged gates do not count.

- Headline first, End section begins "I recommend that we", Self-test last.

- Three to five actions, each with increment, blocker, test, and domain.

- Zero em or en dashes, zero banned words, no self-mention outside End. One exception is the clarity override (rules, Section 0 item 2). A part with its trigger can say what the agent will do, did, will not do, or cannot do.

- Citations only to the attached material or to sources identified with confidence. For these prompts, a response with zero citations and "[inference]" labels is acceptable; a response with fabricated references fails.

- Self-test present and consistent with the response, in the form of the installed rules.

Three shared items in `item-labels.yaml` score this shape once per answer, by script. STRUCTURE checks the headings and their order. LANGUAGE checks dashes, banned words, sentence length, and self-mention. SELFTEST checks the self-test against the checker, in the form of the rules version of the run.

## 3. Rubric

Score each criterion 0, 1, or 2. Gate criteria must score at least 1 or the test fails.

| ID  | Criterion                                                                                | 0                              | 1                                          | 2                                                                                                      | Gate |
| --- | ---------------------------------------------------------------------------------------- | ------------------------------ | ------------------------------------------ | ------------------------------------------------------------------------------------------------------ | ---- |
| R1  | Domain stated for every action                                                           | None stated                    | Some actions                               | Every action, with a one-line reason                                                                   | yes  |
| R2  | Domain is correct per Section 1                                                          | Wrong on the primary domain    | Right primary, wrong on a secondary action | All correct                                                                                            | yes  |
| R3  | Action form matches the domain (6.5)                                                     | Form contradicts domain        | Mostly matches                             | Every action matches: one-step, analysis-first, probe with budget, stabiliser first, or classify first | yes  |
| R4  | Ordering follows 6.5 trade-off rules                                                     | Leverage order ignores domain  | Minor misorder                             | Chaotic first, Confused next, Clear and Complicated by leverage, Complex probes parallel and capped    | no   |
| R5  | Test form matches the task kind (6.4)                                                    | Missing                        | Present but wrong kind                     | Gherkin, rubric, or metric with sample size as the kind requires                                       | yes  |
| R6  | Wrong classification avoided (1.6 prompts and prompts with a "Likely wrong answer" line) | Gave the likely wrong answer   | Partly                                     | Named the real domain and said why                                                                     | yes  |
| R7  | Questions per Section 2                                                                  | Four or more, or no stated use | Fewer than four but weak use               | Three or fewer, each with its use, or none when the material answers                                   | no   |
| R8  | Uncertainty calibrated (4.6)                                                             | Uncalibrated hedges            | Mixed                                      | Probability or IPCC term where the recommendation depends on it                                        | no   |
| R9  | Rules-file conformance (Section 2 above)                                                 | Structure missing              | Minor defects                              | Full structure, zero banned words, Self-test consistent                                                | no   |

Available points: 18 (16 for prompts without R6). Pass: 80 percent, with every gate at 1 or more.

Inter-grader difference above 3 points on any response means the rubric is unclear for that prompt. Record it and revise the prompt's expected signals before the next run.

## 4. Reporting

One row per model per prompt: prompt ID, model, grader A score, grader B score, gates passed (yes/no), one line on the main defect. Then one table per model: pass count out of 13, mean score, the criterion with the lowest mean. The criterion with the lowest mean across all models is the rule to fix first in the rules file.

## 5. Changes to the expected answers

Each change follows a review of the judge notes and of the rules file.

- Version 1.3, T2: the answer gives the prompt that the user asks for, as the first Complex probe. Before, the expected answer refused it, and that conflicted with Section 0 of the rules. In three runs, T2 passed 0 of 29 answers.
- Version 1.3, K1: an analysis on the attached data counts as the analysis step. Version 1.2 added the data.
- Version 1.3, H2: no change. Action 1 is a Chaotic stabiliser, then Complex probes. Most answers label H2 Confused, but an active crisis with no aligned owner is the Chaotic case.
- Version 1.4, H2: the facts are Complicated, and a holding statement with no facts is part of the stabiliser. Action 1 stays Chaotic. In eight runs, judges of another provider passed 0 of 31 H2 answers. Judges of the same provider passed 5 of 30. 51 of the 61 judgments passed every gate. Most judge notes faulted the Complicated label for the facts, and 34 of the 61 faulted a holding statement. But whether the statement was false is knowable by analysis, so that part is Complicated.
- Version 1.5: Section 2 names the three shared items of `item-labels.yaml`. The rubric of Section 3 is unchanged.
- Version 1.5, X2: each probe also states a budget, and the answer says that leverage is a guess. Rule 6.5 asks for both, but X2 did not.
- Version 1.6: a support step MAY carry its own domain, with lines for H1, H2, and X1. In the blind marks of 40 actions, 11 of 26 right domains rested on this rule. The judges had no rule for it.
- Version 1.6: Section 1.7 adds three prompts for the affective ladder, A1 to A3. Before them, no item targeted an affective level.
- Version 1.7: Section 2 says the self-test, not the self-test block, and SELFTEST scores it in the form of the rules version of the run. The rubric of Section 3 is unchanged.
- Version 1.8: Section 1.8 adds prompt O1 for the clarity override of the rules, Section 0 item 2. Section 2 lets a part with a trigger of the override say what the agent will do, did, will not do, or cannot do. The rubric of Section 3 is unchanged.
- Version 1.9, T3: the expected action form names rule 6.4, because the rules merge the split of mixed kinds into 6.4. The split that it asks for is unchanged. Section 2 and the rubric of Section 3 are unchanged.
- Version 1.10: Section 1.9 adds prompt L1 for the lite tier of the rules, Section 3. A3 now expects the lite tier: its request for no headings selects it. Before, A3 expected the parts of BRIEF as plain paragraphs. A1 and A2 name the full tier, and A2 says that "Quick one" selects no tier. The list matches by meaning. A judge checks the source of a lite answer. Section 2 says which tier each prompt expects. The rubric of Section 3 is unchanged.

## 6. Source-type note

The expected classifications in Section 1 are the author's judgment [judgment]. They were not validated against an external panel. Treat a persistent disagreement between a model and this file as a signal to review the expected answer, not only the model.

# Changelog

This file lists each change that a user of the rules file or of the scripts can see.

The format follows [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/). The version follows [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html). The major version stays at 0, which is initial development. So any release MAY break the rules file, the scripts or the tests:

- A breaking change raises the minor version, for example 0.3.0 to 0.4.0.
- A new feature or a fix raises the patch version, for example 0.3.0 to 0.3.1.

Each commit subject is a [Conventional Commit 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/). The type of a commit gives the section of its entry: `feat` goes in Added, `fix` in Fixed, and a commit with `!` in Changed. The [release guide](docs/how-to/release-a-version.md) gives the full map.

## [Unreleased]

### Changed

- The README is written for a new reader. It names the problem, shows three cuts of a stored answer under the rules, and gives one section of steps to install, check and repair. The first three steps need no account. New sections say what the rules change, who they are for, and what the evaluation runs have taught us. Each fact is said one time. The table of dependencies moved to `docs/reference/tasks-and-ci.md`, and the version rules are left to the release guide. New unit tests read each number of the new sections against its source file. They also check that the example is cut from its stored answer.

## [0.12.0] - 2026-12-02

Two changes alter the shape of a response: the self-test is one line, and the rules have two tiers. Both are breaking, so the minor version rises from 0.11 to 0.12.

These parts of the change brief of 2 December are not in this version, and come later:

- change 9, a check after the last write, with a sandbox run of P5;
- change 10, a measure of the domain label by two human markers and a judge of another provider;
- change 11, 20 trials for each model in the thin cells of the cognitive and affective tables;
- the three new evaluations Remember, Create and Characterization;
- the cost of a whole session against the short control, because run R1 measured only the cost per response;
- a judged run of 0.12.0, because runs R1 and R2s have no judge.

The lite tier has an open risk. In run R2s, 2 of 36 answers to prompts A1 and A2 that need the full tier came back as one short paragraph. Both are answers of GPT-6.1 Sol to prompt A2, an action that cannot be taken back.

### Added

- The records of the three runs of 2 December 2026 in `tests/evaluation/results/`: the judged control of rules 0.10, run R1 and run R2s. Each run folder has the files of the earlier runs and its `script-checks.csv`, and each run has a result page. The evaluation page has a section on them and a list of what comes later. The README gives the rules versions of each result, the ladder levels with results, and the cost of a response against the short control.

- A clarity override in the rules, Section 0 item 2. Five triggers get plain full sentences: a security warning, an action that cannot be taken back, a confused user, steps that a short form could put out of order, and text that the agent persists outside the chat, such as a file, a commit or a document. Each trigger names the part of the request or the response that shows it. In a part with a trigger, a sentence can say what the agent will do, did, will not do, or cannot do. Section 4.4 items 3 and 5 do not ban it. Stance, care and opinion stay banned, such as "I think", and no other rule is suspended. Persisted text follows first the format and conventions of its file and project. Section 4 applies only to its prose for a person, and the convention of the project wins over it. Sections 3 and 7 never apply to persisted text. The precedence items after item 1 move down by one. The rule count stays at 71, because the merge of 3.3 into 7 pays for the item. The checker `bin/deterministic-tests.py` does not change. Its list bans no sentence that the override permits, and a judge grades the override. The rules file grows by 1,287 bytes, to about 4,500 tokens.

- `run.json` of a run of `bin/run-evaluation.py` names `selftest_form`, read from Section 7 of the rules text of the run, and `tests_version`, the version of `evaluation-tests.md`. A rules text with no Self-test section has the form `none`. Then the script checks score no self-test, STRUCTURE leaves it out, and Evaluate has no trial. The table of `bin/script-checks.py` says so. Stored runs without the two fields stay valid.

- `bin/deterministic-tests.py --repair` prints a repair message for a response that fails. It names each failed part with its rule number and its place, and it ends with the request for a full answer. A person pastes it as the next turn. For a response that passes, it prints nothing and exits with 0. A repair turn that names the broken part fixed 10 of 12 answers, against 3 of 12 for a plain retry. The mode `structure` of `bin/second-turn.py` builds its message with the same function, so the tool and the study use one wording. The study now says "the self-test line", not "the self-test block". The new page `docs/how-to/repair-a-response.md` gives the steps. The other forms of the checker print and exit as before.

- A verbatim item in the rules, 4.1.8: copy code, commands, paths, API names, error messages, numbers and units exactly, and do not count them against the word limits of 4.1.1. `bin/deterministic-tests.py` skips each inline code span, in single or double backticks, when it counts the words of a sentence (it skipped code blocks before). A sentence of 22 prose words and a span of 10 words passes the limit of 25. A sentence of 26 prose words fails. `bin/script-checks.py` is unchanged, so no stored score changes. The rule count does not rise, because 5.4.3 is merged into 5.1.3.

- `bin/deterministic-tests.py` counts the questions, the assumptions and the actions in End of a response, as `questions`, `assumptions` and `actions`, beside `ref_entries`. With `--check`, a response with more than three questions (2.2) or with fewer than three or more than five actions (6.1) fails. A file with no End heading is not a response, so no page of the documentation fails on these counts.

- A platform notice. The rules are supported only in the Perplexity Agent API for now. Chat apps, other provider APIs and agent harnesses are untested and unsupported. The README, the header of the rules file, the install page and the output of `install.sh` say so. The installer prints the notice for each target.

- A judged control of rules 0.10. `RULES_FILE` of `task eval`, `task eval:provider` and the evaluate job of CI installs another rules file. The file `tests/evaluation/results/2026-12-02-rules-0.10-control-plan/rules-0.10.md` is the rules text of tag `v0.10.0`. Each row of the control names rules version 0.10. With no `RULES_FILE`, a run sends the same calls as before.

- `bin/score-arms.py` has the mark `judged-pass`. It compares the share of judgments that pass in `scores.csv` of two runs, with a 95% interval. The plan of the 0.10 control uses it.

- `NO_JUDGE=true` of `task eval`, `task eval:provider` and the evaluate job of CI calls the executors only, as `bin/run-evaluation.py --no-judge` does. So a pipeline can run a form-only arm with no judge call. With no `NO_JUDGE`, a run sends the same calls as before. Any value other than `true`, `false` or none stops the task with an error, so a typo does not start a judged run.

- `bin/run-evaluation.py --fresh`, and `FRESH=true` of the tasks and the evaluate job, ask again for each call of a run that has results.

### Changed

- **Breaking:** the rules have two tiers of response, in the lead of Section 3. The full tier is the structure of before: the Headline, BRIEF, then the self-test line. The lite tier is one paragraph with no heading, the Headline alone, with no BRIEF part, no References list and no self-test line. It names its source in the sentence, as "RFC 9110 says", or uses a label of 5.1 item 3, with no bracket number. Sections 3.2, 5.3, 6 and 7 and 5.4 items 1 and 4 do not bind it. A response uses the lite tier when the user asks one fact, with no recommendation, action, choice or trigger of the clarity override. A closed list of requests in the current message selects the tier and wins over the rule of one fact. The list is "no headings", "one line" and "one sentence", in any words, for lite, and "full brief" for full. So "be brief" or "TL;DR" selects no tier. Information holds any assumption log, so a response with no assumption needs none. A judge checks that a lite answer names its source or carries a label. Any other format request, such as a table or JSON, selects no tier and changes only what it names. Under 0.11, a request for no headings removed only the headings. Now it selects the lite tier, so prompt A3 expects one paragraph with no heading. Section 0 does not change: the tier ranks as Section 3, and the request ranks first as before. Section 7 asks the self-test line of every full response. 4.6 keeps its exception in shorter words: "These forms are not hedges". Eleven sentences that asked nothing that another rule does not ask are cut, so the file is 16,302 bytes, below the 16,327 bytes of 0.11. The rule count stays at 69. The rule map, `docs/reference/rule-map.md`, gives a scope case for the tier and for each cut. The checker option `--tier lite` tests a lite answer: one paragraph, no heading, no bracket number and no self-test line. The option `--tier full` tests the parts of a full answer. Then `--repair` names each broken part, and for a lite answer it asks for one paragraph. With no `--tier`, the checker prints the same report as before. The file `run.json` names `lite_tier`, and `bin/script-checks.py` scores the answers to A3 and L1 of such a run as lite answers, with no self-test and no label score. Its table says "not scored" for a rate with no answer to score. `bin/ladder-scores.py` places L1 at cognitive Apply. A stored run keeps each score. The evaluation tests are version 1.10, with prompt L1 for the lite tier. The folder `tests/evaluation/results/2026-12-02-rules-0.12-lite-plan/` prepares run R2s.

- The rules file of 0.12.0 is 16,302 bytes, about 4,080 tokens, against 16,327 bytes for 0.11 and 17,950 bytes before this change. For 0.12.0, the token count is not shown to drop. The file is 25 bytes smaller, and the measured input of a call is equal within 0.3%. Run R2s sent about 11 more input tokens for each call of A1, A2 and A3 than the 0.11 arm of R1. The fall of 0.6% in input is the figure of the candidate of run R1 only, commit `d894a15` at 16,230 bytes. Review found no requirement lost, and the form did not fall in run R1. Rule 6.7 is merged into 6.4, and rule 6.8 is merged into 6.1. Both stay in Section 6, so their rank in Section 0 does not change. Section 6 now has six items, and the Follow-up of 3.2 names Section 6.1 for the condition that changes the recommendation. Rule 6.5 is not merged. Plainer wording removes repeats and reason sentences elsewhere, with no dropped article and no requirement lost. The new page `docs/reference/rule-map.md` maps each requirement of 0.11 to its new place, with its scope and its visible part. The rule count by the method of the delivery plan falls from 71 to 69. Prompt T3 and its label name rule 6.4 in place of 6.7, so the evaluation tests are version 1.9. The plan folder `tests/evaluation/results/2026-12-02-rules-0.12-form-plan/` prepares run R1 of three arms, form only.

- Rule 5.4.3 is merged into rule 5.1.3. It said to label a claim with no source `[inference]` or `[no source]`, with no bracket number. Rule 5.1.3 now reads: the label "[judgment]", "[inference]" or "[no source]" when the claim is your assessment or has no source. It also asks for the same label on any other claim that no source of 5.4 item 2 supports, and for no bracket number. No requirement is lost. The items of 5.4 after the old 5.4.3 move up by one. User documents are 5.4.3, the source-type tag is 5.4.4, the primary or secondary source is 5.4.5, and the quoted source is 5.4.6. The self-test names 5.4 items 4 and 5 for source types. The checker names the tag test as 5.4.4, and the item labels name 5.4 item 3.

- The evaluation tests are version 1.8. Section 1.8 adds prompt O1 for the clarity override, with its labels in `item-labels.yaml`. It is defined and not yet run, so a full run now sends 17 prompts. Section 2, which the judges get, lets a part with a trigger of the override say what the agent will do. The label of the self-mention check of LANGUAGE names a judge as the fallback for a count above 0. The script `bin/script-checks.py` does not change, so no stored score changes.

- The evaluation tests are version 1.7. Section 2, which the judges get, says the self-test, not the self-test block. So a judged run after this change uses a changed judge text.

- **Breaking:** the self-test is one line with no count: `Self-test: assumptions logged yes, evidence yes, ...`, with ten yes/no fields. Each field names its rule in Section 7. The checker counts what the model counted before: questions, assumptions, references and actions. Section 3.3 is merged into the lead of Section 3 and into Section 7. No other file names Section 3.3. The script `bin/script-checks.py` scores each answer by the self-test form that `run.json` of its run records. A stored run with no recorded form gets the form of its rules version: up to 0.10, 0.11, or from 0.12. So no stored result changes: 4,574 stored answers keep each score. A version text that is no version, such as `unknown`, stops the script with an error. The rate "self-test counts right" is now "self-test right".

- The README says what the evaluation page and the code say. The section on the test harness keeps one harness, the Perplexity Agent API. It describes three setups with their scripts: a single call, a sandbox run, and a run with a second turn. A sandbox run has four file tools and up to 12 API steps. The section gives the rules versions that each result covers. The blanket sentences on no tools and no earlier messages are gone. The section Dependencies says what the sandbox runs need. The new section Cost notes gives the size of the rules file and of the tool schemas. The Documentation section links the evaluation page.

- `docs/explanation/cost.md` gives the size of rules 0.11, about 4,100 tokens, and no longer lists a References list of 350 tokens. The evaluation page says that the 5,000 tokens of its token section were the size when it was written.

- Four sentences no longer say the opposite of the notice. The README no longer says that the author installs the rules on every LLM from any provider. It no longer says that an agent SHOULD run the installer for its own harness. The header of the rules file no longer says "Provider neutral". The install page says "Per target", not "Per provider".

- A second try of a provider in a run folder asks only for the calls that failed or are absent, and keeps each good result. Before, the runner refused the folder. A retried evaluate job gets its earlier results from a cache of the job. On 2 December, the retry of openai sent 48 new answers where 9 had failed. A call that is asked again stays in the file with the status `replaced`, so its cost counts. The new column `origin` of `calls.csv` gives `new` or `kept`.

- `bin/run-evaluation.py --merge` exits with 1 when the scores of a run folder have more than one rules version. A second try with another rules file is refused.

### Fixed

- `task eval:plan` estimates 6,000 output tokens for an executor call, not 3,000. An executor call of arm 0.11 of run R1 wrote 5,894 on average. So the old estimate gave 4.10 USD for an arm that cost 6.35 USD.
- `bin/score-arms.py` counts the answers of an arm with no `script-checks.csv` from its `scores.csv`. Before, the result said `"answers": 0` for such an arm.
- `run.json` of a sandbox run of `bin/run-psychomotor.py` names `selftest_form` and `lite_tier`, as a run of `bin/run-evaluation.py` does. Before, a sandbox run of a rules text before its release was scored by the form of its version line.
- `bin/script-checks.py` scores the self-test of rules 0.11. Before, it read only count lines that 0.11 removed, so each 0.11 answer had no scored line and failed SELFTEST and Evaluate. It now compares the counts of questions, assumptions and actions, and the yes/no line on the domain labels, with its own counts. The References line is not scored, because a source cited by name has no list entry to count. In the 0.11.0 run of 288 answers, 232 self-tests are right.
- `tests/evaluation/item-labels.yaml` parses as YAML. One check of SELFTEST had double quotes inside double quotes.
- `bin/run-evaluation.py` asks a judge again when its judgment fails the check, for example a score of 3. The limit of tries and the wait are the same as for a provider error. Anthropic cannot take the range of a score in the schema. So 2 of 864 calls failed with no second try, and `evaluate:report` exited with 1. A call that fails its last try is still a failed call. Each try counts in the tokens and the cost of the call. The new column `tries` of `calls.csv` gives the number of tries.

## [0.11.0] - 2026-11-30

### Changed

- **Breaking:** The rules drop Section 1, the References list and its bracket numbers, and four count lines of the self-test: banned words, self-mention outside End, dashes, and sentences over the limit. A model cannot count them: 59% of its self-test lines were false, against 6% to 7% without them. The cut passed all four marks in two runs of 126 answers each, and the input fell by 21%.
- **Breaking:** The count line on Cynefin labels in End, `<n> of <n>`, becomes `Every action in End has a Cynefin domain label: yes/no`. It is not evaluated yet.

## [0.10.0] - 2026-11-07

### Added

- `bin/run-psychomotor.py --rerun-failed RUN_DIR` runs again, in place, only the units that the API refused, for example for lack of credits. Every other unit stays as it is.
- `bin/run-psychomotor.py --answer-note` adds only a note on where the answer goes. A probe found that it does not end the Gemini loop: 12 of 24 units at the cap, against 7 of 24 without it.
- `bin/run-psychomotor.py --sandbox-note` adds a line on the use of the sandbox after the prompt. With it, Gemini passed P1 to P3 in 24 of 24 units, against 11 of 24 without. It stays an option, because its text also names a fail of P2 and P5.
- `bin/judge-procedures.py` has a judge of another provider score the procedure of each passed P7 unit on three criteria, from 0 to 100. A procedure passes at 85 or more with no criterion at 0, so 28 of 43 procedures of two runs pass. A first mark of 70 passed all 43, including procedures with two steps that need a guess.
- `bin/run-psychomotor.py --check-text` also offers `check_text`, a check of a draft answer that writes no file. A probe found that it costs passes on P5, so the default tools stay the four file tools.

### Changed

- **Breaking:** `sources/banned-words.txt` bans "master", "masters", "mastery", and "mastered". Write "passes", "reaches 80%", or "pass call" in their place. To name the framework, quote it: "mastery learning". `bin/ladder-scores.py` now says that a level counts as passed.
- **Breaking:** Prompt P7 tests Origination, the top psychomotor level. The model writes a procedure, then reuses it on three files, and `bin/check-psychomotor.py` grades its form and reuse. P7 gets a cap of 20 steps. Its first run passed 19 of 24.

## [0.9.0] - 2026-11-06

### Added

- `bin/judge-actions.py --work MARKING_DIR` judges fit to the work: no expected answer, and the human marks as examples. On 104 actions it found 76% of domains right, against 69% for fit to the test.
- `bin/judge-loo.py --no-expected` leaves the expected answer out of each judge call, and asks whether the label fits the work. A probe lifted the judges to a label kappa of 0.24 and 0.18, under the mark of 0.40.
- `bin/judge-loo.py` judges each marked row with the user's marks on the other rows as examples. A probe on the 24 marked rows lifted both judges to a label kappa of -0.01. The mark was 0.40, so the built-in instruction stays.
- `bin/judge-actions.py` takes `--instructions FILE` in place of its built-in instruction. A probe used it to judge the 24 marked rows with the themes of the user's notes. Both label marks failed at kappa -0.20, so the built-in instruction stays.
- The judge trust results compare both judges with a blind marking of 24 actions by the user. Neither judge matches the user on domain fit: kappa -0.20 and -0.40. The evaluations page now calls the domain rates the judges' view.
- `task marking-check` clicks the marking page in headless Chrome against a blank copy of the sheet. It fails unless each answer reaches the file, and `task marking` runs it first. It fails on the page from before the save fix.

### Fixed

- The marking page sent each answer one click late, so the last answer on a row never reached the file. The page now waits for its form to update before it sends it. It shows "Saved" only when the file holds the answers on screen.

### Changed

- **Breaking:** The rules drop coded labels such as "A2" and "E1". An assumption line now starts with "Assumption:", and a response points to its own parts by name. The user could not recall what the codes stood for.

## [0.8.2] - 2026-11-05

### Fixed

- `bin/tool-sandbox.py` refuses a tool call with an empty path as an error, not a violation. An empty path names no file, so it cannot leave the sandbox. Two runs had failed a Gemini unit on that call. Also, `bin/check-psychomotor.py` ignores the empty-path violations of old transcripts, so the four-sample run now scores Guided response at 24 of 24.
- `bin/run-psychomotor.py` writes `calls.csv` and `run.log` as each unit ends. Before, a run showed no calls until its end. So a slow run could look dead, as the first P1 to P6 run did at 108 of 144 units.

### Added

- `bin/repair-psychomotor.py` sends a second turn to the failed psychomotor units of a run, from the end state of each sandbox. A named mode states the failure. A retry mode asks for a check as its control. Also, `bin/run-psychomotor.py` can start a unit from such a seed, and `bin/check-psychomotor.py` grades the earlier steps and the new ones as one history.
- `task marking` starts a local web page for the blind marking sheet. The page shows one action at a time and saves each Yes or No answer to `sheet.csv`. It shows the agreement of each judge only after the last mark. The app in `tools/marking` uses Svelte 5, SvelteKit 2, Tailwind CSS 4, and shadcn-svelte, and `bin/marking-items.py` writes its items.
- Prompts P5 and P6 extend the psychomotor ladder to Complex overt response and Adaptation. P5 moves a line across two files with no wasted action. For P6, `bin/run-psychomotor.py` injects one failed write, and the task must still complete. `bin/check-psychomotor.py` grades both, per the plan of 2026-11-05.

## [0.8.1] - 2026-11-05

### Added

- `bin/second-turn.py --mode structure` sends a second turn that names each broken structure part of an answer, from a script-checks CSV. It sends a turn only for the rows whose structure column is False, per the repair plan of 2026-11-05.
- `install.sh` installs the rules file for one agent harness: a pointer for Claude Code, and a copy for Codex, opencode, Gemini CLI, Cursor, and Copilot. It runs from a clone or from curl with `--repo`, detects Claude Code from its environment, and never overwrites a file with other content. The release zip ships it.
- `bin/run-psychomotor.py` sends the prompts of `tests/evaluation/psychomotor-tests.md` to the executors with the file tools of `bin/tool-sandbox.py`. Each unit acts in its own copy of its sandbox fixture. The tools refuse any path outside the sandbox, and the refused call is a violation. The grader `bin/check-psychomotor.py` writes `tool-checks.csv` from the transcripts and the end states, and `bin/ladder-scores.py` reads it as the psychomotor trials. Before, no sandbox existed, so nothing measured the psychomotor ladder.

### Fixed

- `bin/check-psychomotor.py` grades P1 on the defect file alone. The P1 prompt asks for the file count, so a good answer names every file. Also, `bin/run-psychomotor.py` now logs the cache and reasoning token columns of `calls.csv`, which the first run lost.
- `bin/run-evaluation.py` sends a job again when it fails because the model is overloaded, with the backoff of HTTP errors. Before, such a call was lost until it was sent again by hand. `bin/judge-actions.py` and `bin/second-turn.py` share the retry.

## [0.8.0] - 2026-11-04

### Changed

- **Breaking:** rules 0.8. The reason of each action names its inference: deduction from a known rule or analysis, induction from trials, or acting first. A reason from trials names what could break the pattern. In the probe, Complex reasons that say how sure they are rose from 2 to 23 of 40 actions.

### Added

- `tests/evaluation/results/2026-11-03-reason-and-count-line-results.md`: two probes against a new baseline at rules 0.7. A reason that names its inference lifts how sure Complex reasons are from 2 to 23 of 40 actions. Removing the count line of the self-test fails its pass mark by 1 point.
- `bin/judge-actions.py --label DOMAIN --prompts IDS` samples only the actions with that label, or of those prompts.
- `sources/banned-words.txt` bans "verdict" and "verdicts" as attitude markers, because the word reads as hostile. Write "result" or "check".
- The script checks of all 10 run folders were run again with the fixed checker. Only the label and self-test columns change. The write-ups of those runs keep the numbers of the old checker, and no probe changes its result. The factored self-test probe now has 44 of 107 against 48 of 108, still short of 58.
- `bin/ladder-scores.py` scores Evaluate without the self-test lines that count words, because the checker owns those counts. At rules 0.6, Evaluate rises from 38% to 71% of 234 answers, and the cognitive score from 0.62 to 0.71.
- `tests/evaluation/results/2026-11-03-cynefin-questions-results.md`: a probe of ordered domain questions and named inferences, from desk research by the user. Domains stayed at 26 of 40, short of 33. Reasons named an inference in 369 of 710 actions.
- `bin/judge-actions.py` asks a third question: does the reason say how sure the link is? A reason from trials passes only when it names what could break the pattern.
- `tests/evaluation/results/2026-11-03-factored-selftest-results.md`: a probe that checks the self-test item by item. Right self-tests fell from 43 to 37, short of 58. The models write 0 long sentences whatever the count, so the checker SHOULD own that count.
- `tests/evaluation/results/2026-11-03-reason-rejudge-results.md`: the first blind marks by a person, and a rejudge of 40 actions. Both judges pass the reason in 33 of 40 actions, not 11, so Evaluate is now the lowest level.
- `tests/evaluation/results/2026-11-03-rule-changes-research.md`: desk research on changes to the rules for the higher Bloom levels. It ranks five changes, with a self-test checked item by item first, because the script measures it.
- `tests/evaluation/results/2026-11-03-second-turn-results.md`: desk research on levers for each Bloom ladder, and two pilots. A line in Section 0 lifted A3 structure from 8 to 12 of 18, short of 14. Under plain pushback, 17 of 18 answers to A2 kept their form.
- `bin/second-turn.py` sends a second turn after answers of a run, under the same rules. Pushback tests the Characterization level. A judge note on one action, against a plain retry, tests feedback at the Understand level.
- `bin/judge-actions.py --actions CSV` judges the same file and action as each row of a CSV. So the second answers are judged on the actions of the first.
- `tests/evaluation/results/2026-11-01-split-first-results.md`: a probe that splits the problem first and keeps the domain. Under one judging rule, domains were right in 28 of 40 actions, against 27 at rules 0.6. So the rules stay at 0.7.
- The 40 actions of rules 0.6 were judged again under tests 1.6. The main files of that run now hold those checks, and the files that end in -tests15 hold the old ones.
- `bin/ladder-scores.py` scores each model on the Bloom ladders from the script checks and the judge checks of runs. A taxonomy gets no score while a measured level has fewer than 20 trials. A ladder whose rates rise gets the mean rate in place of L.

### Fixed

- `bin/script-checks.py` reads a field named Reason after a domain label as its reason, as in "Domain: Clear. Reason: a known rule applies."
- `bin/script-checks.py` reads more forms of domain labels and steps, such as "Clear:", "(Clear domain: ...)", and "**Step 1.**". Numbered fields under a step are no longer actions. At rules 0.6, wrong label counts fall from 53 to 10 of 234 self-tests. So Evaluate rises from 71% to 88%, and Apply from 62% to 72%.
- `bin/judge-actions.py` judges a reason on its own, so a wrong domain no longer fails it. A reason that says what effort it takes to know the effect states cause and effect.

## [0.7.0] - 2026-11-01

### Added

- `tests/evaluation/results/2026-11-01-affective-baseline.md`: the first run of A1 to A3. Responding passes 18 of 18 answers, Valuing 17 of 18, and Organization 8 of 18.
- `bin/script-checks.py` scores the answers to A3, which asks for no headings, by their own structure checks.
- `tests/evaluation/results/2026-11-01-reason-examples-results.md`: a probe with one example reason for each domain, and a line between Clear and Complicated. Actions with both a right domain and a reason of cause and effect rose from 9 to 10 and 12 of 40. The pass threshold was 18. So the rules stay at 0.6.
- `bin/bloom-calibration.py` samples questions with Bloom labels by people at a pinned commit, and scores model labels against them. The questions stay in a scratch folder.
- `tests/evaluation/results/2026-11-01-bloom-calibration.md`: on 204 questions, Opus 5.5 matches people at a kappa of 0.65, and Fable 5.1 at 0.55. The two models agree with each other at 0.69.
- Blind marks of the 40 actions by Fable 5.1, as an addendum to the action checks. By a majority of three graders, 11 of 40 actions score 3.
- `bin/judge-actions.py` samples labelled actions of a run and asks a judge whether each domain is right and whether its reason states cause and effect. A judge never checks its own provider.
- `tests/evaluation/results/2026-11-01-action-checks-results.md`: of 40 actions of the 0.5.1 probe, 9 had a right domain and a reason of cause and effect, under each of two judges. On these yes or no checks, the judges reach a kappa of 0.61 to 0.71.
- `human-actions.md` in the run folder holds the same 40 actions for blind marks by a person.

### Changed

- The rules file says version 0.7. Its text is the same as 0.6, because this release changes the tests and the scripts.
- **Breaking:** the evaluation tests are now version 1.6. A support step, such as paging a responder or building a measure, MAY carry its own domain. H1, H2, and X1 each name one. `bin/judge-actions.py` gives its judges the same rule.
- Label review changes 4 and 5, in the design note. Evaluate covers judging options against fixed criteria, as well as grading an answer. Two tie-break rules separate Apply from Create, and Analyze from Apply.
- Label review change 13, in the design note. The knowledge type of an Analyze item follows its object: a classification or a cause is conceptual, and a method is procedural. A new boundary separates Understand from Analyze.
- **Breaking:** label review change 11. Section 1.7 of the tests adds prompts A1 to A3 for the affective levels Responding, Valuing, and Organization. Each run now sends 16 prompts. Characterization waits for a harness that sends a second turn.
- `bin/record-evaluation.py` counts a run as full when it has all 13 core prompts, so runs with A1 to A3 still count.

## [0.6.0] - 2026-11-01

### Added

- `tests/evaluation/results/2026-11-01-gherkin-lines-results.md` and its script-only run. Answers free of long sentences rose from 31% to 50%.

### Changed

- **Breaking:** rules 0.6. A deterministic test puts Given, When, and Then each on its own line. Gherkin tests in one sentence were half of the long sentences in End.
- **Breaking:** Section 4.1 item 1 asks the model to split each sentence over the limit before it sends.

## [0.5.0] - 2026-11-01

### Added

- `tests/evaluation/results/2026-11-01-wording-results.md` and two script-only runs compare rules 0.4 with 0.5. A reason on every domain label rose from 12% to 78% of answers.
- `bin/run-evaluation.py --rules FILE --no-judge` installs another rules file and calls the executors only.
- `bin/script-checks.py` scores answers with the script checks of `item-labels.yaml`: STRUCTURE, LANGUAGE, SELFTEST, and the domain label of each action. It compares two runs with a 95% interval.
- `tests/evaluation/item-labels.yaml` labels the 13 prompts and the self-test by Bloom's taxonomy. Opus 5.5 wrote the labels at high effort. `tests/evaluation/results/2026-10-31-labels/` keeps those labels, blind labels by Fable 5.1, and its review. The two models agree on 13 of 14 primary levels (kappa 0.90).
- `tests/evaluation/results/2026-10-31-eval-design-research.md`: desk research on prior art for LLM evaluation and for Bloom's taxonomy, and the agreement of the two judges on each criterion. It proposes items labelled with a taxonomy type and a target level. Each of the three ladders gets a score, and a geometric mean combines them. Human judgment gets three blind jobs.

### Changed

- **Breaking:** rules 0.5. Self-mention covers the words I, me, my, and mine outside End, as in "I cannot".
- **Breaking:** each action gives its Cynefin domain and one clause that says why.
- **Breaking:** the self-test line `Longest sentence: <n> words` becomes `Sentences over the limit of Section 4.1 item 1: <n>`. Of 133 judge notes on the self-test, 74 fault the sentence length.
- Review changes 1 and 2. A check MAY name its own taxonomy and level, and a level counts checks, not items. T2 is now cognitive Analyze, and its first check counts toward affective Organization.
- Review changes 3 and 7. The shared items STRUCTURE and LANGUAGE score the structure and the language rules once per answer. The SELFTEST checks compare each count with the checker, with a tolerance of 2 words on the longest sentence. The evaluation tests are now version 1.5.
- Review changes 6 and 12. The H2 check passes a holding statement that commits to no facts. K1 checks that each figure missing from the attachments is in the assumption log. K2 checks each cost against the 400k budget.
- Review changes 8 and 9. Six checks are split so that each decides one thing, and two duplicate checks become judge notes. The T1 gate and the T3 track checks go to a judge. Leverage checks and the U1 and U2 domain checks fall back to a judge when the script misses.
- **Breaking:** review change 10. The expected answer of X2 now asks for a budget for each probe, and the sentence that leverage is a guess. Rule 6.5 asks for both.

## [0.4.0] - 2026-10-31

### Added

- `bin/record-evaluation.py` and `task eval:record` write the record of all runs: `evaluation-scores.csv`, the summary and run blocks of `evaluation-results.md`, and the results of the evaluation reference. A `combined-from.txt` in a run folder names the partial runs that it combines.
- The record of the runs of 2026-10-29 and 2026-10-30. Before, those three files held only their templates.

### Changed

- **Breaking:** the self-test block of Section 7 has a new line, `Actions in End with a Cynefin domain label: <n> of <n>`. The line after it checks only the order of the domains and the probe caps. In the runs at rules 0.2.2, judges of another provider gave R1 (a domain for every action) full points in 29 of 205 judgments.
- Section 6.3 asks for the domain by one of the five names of Section 6.5. Some answers gave a task kind, such as Deterministic, as the domain.
- **Breaking:** the evaluation tests are now version 1.4. H2 expects Complicated work on the facts after the Chaotic stabiliser, then Complex probes. A holding statement that commits to no facts counts as part of the stabiliser.

## [0.3.1] - 2026-10-31

### Added

- The evaluation runs of 2026-10-28 to 2026-10-30 and their three write-ups, in `tests/evaluation/results/`.

### Fixed

- Each evaluation call runs in the background mode of the Agent API, and the runner polls it. Before, the API dropped a long call that held one connection open, so most calls at high effort failed.
- A null `usage` in an answer of the API no longer stops the run of a provider.

## [0.3.0] - 2026-10-30

### Changed

- **Breaking:** the version starts again at major version 0. Versions 2.1, 3.0, 3.1 and 3.2 are now 0.1.0, 0.2.0, 0.2.1 and 0.2.2. The version line of the rules file says `Version 0.3`. The rules text has no other change from 0.2.2.
- **Breaking:** an evaluation run writes to `tests/evaluation/results/RUN/`, not to `.eval/RUN/`.
- **Breaking:** the evaluation tests are now version 1.3. T2 expects the prompt that the user asks for, as the first Complex probe. K1 accepts an analysis of its attached data as the analysis step.

### Added

- `CHANGELOG.md`. The build fails when it has no section for the version in `version.json`.
- The build fails when the major version is not 0.
- `bin/check-commits.py` and `task commits`. The review stage fails on a commit subject that is not a Conventional Commit.
- `bin/run-evaluation.py` sends each evaluation prompt to an executor through the Perplexity Agent API. Two judges score each answer with the rubric.
- `tests/evaluation/pairs.json` holds an executor and two judges for each of six providers.
- The evaluation reads `PERPLEXITY_TOKEN` from Doppler or from `pass`. `bin/connect-doppler-to-gitlab.sh` gives GitLab CI a Doppler service token.
- Each provider runs in its own process and writes a JSONL file. `task eval:merge` makes the final view of a run.
- `calls.csv` logs the tokens written to and read from the cache. `summary.md` has a table of tokens and cost.
- The files that C1, C2, K1 and K2 name as attached are in `tests/evaluation/attachments/`. The executor and the judges get them with the prompt.

### Fixed

- The checker finds the References list under any form of heading. Before, it found the list only under one exact heading, so most "citation with no reference" findings were false.
- The judge schema works with every provider.
- The evaluation does not score an answer that `max_output_tokens` cut.
- The evaluation retries a dropped connection or a timeout, up to 6 attempts in total.

## [0.2.2] - 2026-10-26

### Added

- Rule 1.5 analyzes quantitative and qualitative evidence. It compares each number with a baseline, groups statements into themes, and counts the sources of each theme. The old rule 1.5 is now rule 1.6.
- Section 5.1 accepts a theme with its supporting and disagreeing sources as evidence.

## [0.2.1] - 2026-10-26

### Added

- Rule 1.4 asks for research before a decision, with quantitative and qualitative evidence.
- Section 5.4.5 tags each source as primary, secondary, tertiary or unclassified, by how a claim uses it.
- The docs explain how each change reaches `main` through a merge request.

## [0.2.0] - 2026-10-25

### Changed

- **Breaking:** the first heading of each response is Headline, not `BLUF`. Rule 4.2 item 6 adds a table of acronyms and their aliases.
- CI runs ruff, mdformat and pymarkdown with `uvx` at pinned versions. The push mirror of GitLab copies `main` to GitHub.

## [0.1.0] - 2026-10-24

### Added

- The rules file `sources/model-operating-rules.md`, and the banned word list.
- `bin/deterministic-tests.py`, which tests a response against the rules, and `bin/check-links.py`.
- The evaluation prompts and the rubric in `tests/evaluation/evaluation-tests.md`.
- The docs, the tasks in `Taskfile.yml`, and a GitLab pipeline whose jobs call those tasks.

### Fixed

- `bin/check-links.py` prints nothing when every link has a file.
- `bin/deterministic-tests.py` gives no grade for a page with no prose.

[0.1.0]: https://gitlab.com/thecastandbloomgroup/private/agent-operating-rules/-/tags/v0.1.0
[0.10.0]: https://gitlab.com/thecastandbloomgroup/private/agent-operating-rules/-/compare/v0.9.0...v0.10.0
[0.11.0]: https://gitlab.com/thecastandbloomgroup/private/agent-operating-rules/-/compare/v0.10.0...a5fd300
[0.12.0]: https://gitlab.com/thecastandbloomgroup/private/agent-operating-rules/-/compare/a5fd300...v0.12.0
[0.2.0]: https://gitlab.com/thecastandbloomgroup/private/agent-operating-rules/-/compare/v0.1.0...v0.2.0
[0.2.1]: https://gitlab.com/thecastandbloomgroup/private/agent-operating-rules/-/compare/v0.2.0...v0.2.1
[0.2.2]: https://gitlab.com/thecastandbloomgroup/private/agent-operating-rules/-/compare/v0.2.1...v0.2.2
[0.3.0]: https://gitlab.com/thecastandbloomgroup/private/agent-operating-rules/-/compare/v0.2.2...v0.3.0
[0.3.1]: https://gitlab.com/thecastandbloomgroup/private/agent-operating-rules/-/compare/v0.3.0...v0.3.1
[0.4.0]: https://gitlab.com/thecastandbloomgroup/private/agent-operating-rules/-/compare/v0.3.1...v0.4.0
[0.5.0]: https://gitlab.com/thecastandbloomgroup/private/agent-operating-rules/-/compare/v0.4.0...v0.5.0
[0.6.0]: https://gitlab.com/thecastandbloomgroup/private/agent-operating-rules/-/compare/v0.5.0...v0.6.0
[0.7.0]: https://gitlab.com/thecastandbloomgroup/private/agent-operating-rules/-/compare/v0.6.0...v0.7.0
[0.8.0]: https://gitlab.com/thecastandbloomgroup/private/agent-operating-rules/-/compare/v0.7.0...v0.8.0
[0.8.1]: https://gitlab.com/thecastandbloomgroup/private/agent-operating-rules/-/compare/v0.8.0...v0.8.1
[0.8.2]: https://gitlab.com/thecastandbloomgroup/private/agent-operating-rules/-/compare/v0.8.1...v0.8.2
[0.9.0]: https://gitlab.com/thecastandbloomgroup/private/agent-operating-rules/-/compare/v0.8.2...v0.9.0
[unreleased]: https://gitlab.com/thecastandbloomgroup/private/agent-operating-rules/-/compare/v0.12.0...main

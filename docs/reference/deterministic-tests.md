# Deterministic tests

`bin/deterministic-tests.py` tests one Markdown file against the rules that have a fixed expected result. It reads the banned words from `sources/banned-words.txt`, or from the list that `--banned` names.

```sh
python3 bin/deterministic-tests.py FILE [--instructions] [--check | --repair] [--tier TIER] [--banned LIST]
```

| Option           | Effect                                                                                                                                    |
| ---------------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| `--instructions` | Use the limit of 20 words for each sentence. Without it, the limit is 25 words.                                                           |
| `--check`        | Add the list `failures` to the report. Exit with 1 when the list has an entry.                                                            |
| `--repair`       | Print a repair message that names each failed part, with no report. Exit with 1 for a failure. For a pass, print nothing and exit with 0. |
| `--tier lite`    | Also test the parts of the lite tier of Section 3: one paragraph, no heading, no bracket citation, and no self-test line.                 |
| `--tier full`    | Also test the parts of the full tier: Headline, Background, Relevance, Information and End in order, and the self-test line last.         |
| `--banned LIST`  | Read the banned words from LIST. A category starts at `## Name` or `[Name]`.                                                              |

`bin/script-checks.py` takes the same `--banned LIST` option before its run folders. So a candidate's own list is the one scored.

Without `--check`, the script prints the report and exits with 0.

## Report fields

| Field                             | Content                                                                                               | A failure with `--check` when |
| --------------------------------- | ----------------------------------------------------------------------------------------------------- | ----------------------------- |
| `long_sentences`                  | Line, word count and start of each sentence over the limit (4.1.1)                                    | the list has an entry         |
| `dashes`                          | Each line with an em dash or an en dash (4.3.1)                                                       | the list has an entry         |
| `banned`, `banned_total`          | The hits of each category of `banned-words.txt` (4.2.3, 4.2.6, 4.4)                                   | the total is more than 0      |
| `nominalizations`                 | Each noun phrase that has a verb form (4.2.4)                                                         | the list has an entry         |
| `gerund_nouns`                    | Each gerund used as a noun (4.1.6)                                                                    | the list has an entry         |
| `passive_count`, `passive_sample` | The count of passive forms, and up to 8 of them (4.1.2)                                               | never                         |
| `fk_grade`, `flesch_ease`         | The Flesch-Kincaid grade and reading ease (4.1.7). Both are `null` for a page with no prose sentence. | the grade is more than 10     |
| `citation_order_ok`               | The citations are numbered in order of first use (5.4.1)                                              | false                         |
| `multi_citation_lines`            | Each line with more than one citation (5.4.1)                                                         | the list has an entry         |
| `refs_blank_line_separated`       | A blank line separates the reference entries (5.4.1)                                                  | false                         |
| `refs_untagged`                   | Each reference with no P, S, T or U tag (5.4.4)                                                       | the list has an entry         |
| `refs_uncited`                    | Each reference that the text does not cite                                                            | the list has an entry         |
| `cites_unlisted`                  | Each citation with no reference entry                                                                 | the list has an entry         |
| `ref_entries`                     | The count of entries of the References list (5.4.1). No rule limits it                                | never                         |
| `questions`                       | The count of sentences that end with a question mark (2.2)                                            | more than 3 in a response     |
| `assumptions`                     | The count of lines that start with `Assumption:` or `Assumption 2:` (5.2). No rule limits it          | never                         |
| `actions`                         | The count of actions in End (6.1), or `null` with no End heading                                      | not 3 to 5 in a response      |
| `tier`, `parts_broken`            | With `--tier` only: the tier, and each part that it lacks or forbids (3)                              | the list has an entry         |
| `paragraphs`                      | With `--tier lite` only: the count of paragraphs, not headings or a self-test line (3)                | not 1                         |

The script cannot see the request, so it cannot tell the tier. The person who checks names it with `--tier`, from the request. A question of one fact selects the lite tier (Section 3). So does a request of the closed list, "no headings", "one line" or "one sentence", in any words. "Be brief" or "TL;DR" selects no tier. Without `--tier`, the report and the exit code are as before, and no part is tested. With `--tier lite`, the tests of 5.4 items 1 and 4 do not apply: the References list and bracket citations. The part `citation` names a bracket number instead. The repair message of a lite answer asks for one paragraph, not a full answer. `bin/script-checks.py` scores a lite answer with the same parts.

The passive voice is a count and never a failure, because rule 4.1.2 allows it when the agent is unknown or irrelevant.

The self-test of Section 7 holds no count. So the script makes the four counts that the self-test of rules 0.11 asked the model to make: questions, assumptions, references and actions. A response is a file with an End heading. Only a response fails on the count of questions or actions. So a page of the documentation can ask more than three questions. `bin/script-checks.py` reads the same counts and the same action parser.

The grade reads only the prose sentences that the sentence test reads. So a table row does not count as one long sentence.

## Exemptions

The script skips headings, code blocks, table rows, and lines that start with `[` or `<`. The script also skips each inline code span when it counts the words of a sentence against the limit of 4.1.1. A span has single or double backticks. Rule 4.1.8 asks for this. So a sentence of 22 prose words and a span of 10 words passes the limit of 25. A sentence of 26 prose words fails. Only the length test skips spans: the other tests read them as before. The study script `bin/script-checks.py` still counts the words of inline code spans, so it and the checker differ on a sentence with a span. A banned word in quotes is not a hit, so a page can name a banned word as an example. The script reads `very likely` and `very unlikely` as IPCC terms, not as boosters.

## Clarity override

Section 0 item 2 of the rules, the clarity override, names five triggers. In a part with a trigger, a sentence can say what the agent will do, did, will not do, or cannot do. An example is "I will delete the branch". The categories Self-mention and Attitude of `banned-words.txt` list only forms of stance, care and opinion, such as "i think" and "i am committed to". So the script reports no hit for such a sentence, with or without a trigger, and it does not change for the override. A judge grades the override: whether a trigger is present in the request or the response, and whether the part uses plain full sentences. No script can tell a plain full sentence from a short form. `bin/script-checks.py` counts each "I" outside End. So the self-mention check of the item LANGUAGE in `item-labels.yaml` names a judge as the fallback for a count above 0. The script itself still counts such a sentence outside End as a fault.

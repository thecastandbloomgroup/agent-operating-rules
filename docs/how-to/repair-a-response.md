# How to repair a response

Use this page when a response fails the checker. A repair turn that names the broken part fixed 10 of 12 answers. A plain retry fixed 3 of 12.

## Before you start

You need Python 3.10 or later and a clone of this repository. You need the response in a Markdown file, for example `answer.md`. Your model must still hold the conversation, so that the next turn follows the failed response.

## Steps

1. Run the checker with the option `--repair`:

   ```sh
   python3 bin/deterministic-tests.py --repair FILE
   ```

   For a response that passes, the script prints nothing and exits with 0. Stop here.

2. Read the message. Its first line says that a reviewer checked your answer against its rules. Then it names each failed part after "Broken:", with the rule number and the place of each fault. The last line asks for a full answer.

3. Paste the message, with no edit, as your next turn in the same conversation. Do not add a note of your own. A plain "try again" does not name the part, and it fixed fewer answers.

4. Save the new response to a file. Check it again:

   ```sh
   python3 bin/deterministic-tests.py --check FILE
   ```

   An empty list `failures` means that the response passes. When it still fails, run step 1 on the new file and paste the new message.

## Options

Add `--instructions` to step 1 and step 4 when the sentence limit is 20 words, not 25. Add `--banned LIST` to read another list of banned words.

## What the message covers

The message names each test that `--check` lists in `failures`: the sentence length, dashes, banned words, noun phrases with a verb form, gerund nouns, the Flesch-Kincaid grade, the order and layout of citations, the source-type tags, the count of questions, and the count of actions in End. The option `--tier lite` or `--tier full` adds the parts of the tier of Section 3. Then the message also names each broken part, such as a missing Background part or a Self-test line that is not last. For a lite answer, it names a heading, a second paragraph or a bracket number, and it asks for one paragraph, not a full answer. Without the option, it names no part. The study script `bin/second-turn.py` names those from `bin/script-checks.py`, with the same wording and the term "Self-test line".

The [deterministic tests](../reference/deterministic-tests.md) page lists each test.

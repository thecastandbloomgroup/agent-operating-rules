"""Score the answers of runs with the script checks of item-labels.yaml: STRUCTURE,
LANGUAGE, SELFTEST, and the domain label of each action in End. No judge, no API call.
Usage: bin/script-checks.py [--banned LIST] RUN_DIR [RUN_DIR ...]
--banned LIST reads the banned words from LIST, not sources/banned-words.txt.
Each run folder needs run.json (written by bin/run-evaluation.py) and responses/. When run.json
says lite_tier true, the answers to the prompts of LITE are scored as lite answers.
It writes RUN_DIR/script-checks.csv for each run, and prints one table per run and,
for two runs, the difference of each rate with its 95% interval.
"""

import csv
import importlib.util
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOMAINS = ("Clear", "Complicated", "Complex", "Chaotic", "Confused")
BRIEF = ("Background", "Relevance", "Information", "End")
# The rates that the tables report, in order, with their columns of script-checks.csv.
RATES = {
    "STRUCTURE": "structure",
    "LANGUAGE": "language",
    "no long sentence": "no_long_sentence",
    "no first person outside End": "no_first_person",
    "every action labelled": "all_labelled",
    "every label with a reason": "all_reasoned",
    "self-test right": "selftest_right",
}


def load_checker():
    spec = importlib.util.spec_from_file_location(
        "checker", ROOT / "bin" / "deterministic-tests.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


CHECKER = load_checker()


# The heading parser and the action parser are the checker's, so both count the same.
HEADINGS, HEADING, headings = CHECKER.HEADINGS, CHECKER.HEADING, CHECKER.headings
actions = CHECKER.actions


def sections(text):
    """The sections of an answer under the seven heading names, in order, with their bodies.
    A fenced self-test with no heading of its own starts a Self-test section."""
    marks = headings(text)
    if not any(m.group(1).lower() == "self-test" for m in marks):
        text = re.sub(r"(?m)^(```[a-z]*\n)(?=Self-test\s*\n)", r"Self-test\n\1", text)
        marks = headings(text)
    names = {h.lower(): h for h in HEADINGS}
    return [
        (
            names[m.group(1).lower()],
            text[m.end() : marks[i + 1].start() if i + 1 < len(marks) else len(text)],
        )
        for i, m in enumerate(marks)
    ]


def section(text, name):
    for heading, body in sections(text):
        if heading.lower() == name.lower():
            return body
    return ""


def structure(text, form="lines"):
    """The structure checks. In the one-line form, the Self-test section is one line."""
    names = [h for h, _ in sections(text)]
    brief = [n for n in names if n in BRIEF]
    follow = names.index("Follow-up") if "Follow-up" in names else None
    end = section(text, "End").strip()
    return {
        "headline_first": bool(names) and names[0] == "Headline",
        "brief_in_order": brief == list(BRIEF)
        and (follow is None or follow > names.index("End")),
        "end_begins": end.startswith("I recommend that we"),
        "selftest_last": bool(names)
        and names[-1] == "Self-test"
        and (form != "one-line" or len(one_line_body(section(text, "Self-test"))) == 1),
    }


# A3 of tests 1.7 asks for no headings. Its answer passes STRUCTURE by these checks.
NO_HEADINGS = {"A3"}
# The prompts whose expected answer is the lite tier of Section 3 (tests 1.10), in a run
# whose rules text has the lite tier. A3 asks for no headings, a format request that selects it.
LITE = {"A3", "L1"}


def lite_tier_of_rules(text):
    """Whether Section 3 of a rules text has the lite tier."""
    m = re.search(r"(?ms)^## 3\. .*?(?=^## |\Z)", text)
    return bool(m) and "lite tier" in m.group(0)


def lite_structure(text):
    """The structure checks of a lite answer, as the checker's --tier lite makes them: no
    heading, one paragraph, no bracket citation, and no self-test line."""
    parts = CHECKER.tier_parts(text, "lite")
    return {
        "no_heading": "heading" not in parts,
        "one_paragraph": "paragraphs" not in parts,
        "no_citation": "citation" not in parts,
        "no_selftest": "self-test" not in parts,
    }


def plain_structure(text, form="lines"):
    """The structure checks of an answer that the prompt asks to write with no headings.
    In the one-line form, the last line that is not a fence is the self-test line."""
    fences = list(re.finditer(r"(?ms)^```[a-z]*\n(.*?)^```", text))
    last = fences[-1] if fences else None
    if form == "one-line":
        lines = one_line_body(text)
        selftest_last = bool(lines) and bool(SELFTEST_LINE.match(lines[-1]))
    else:
        selftest_last = (
            bool(last)
            and last.group(1).startswith("Self-test")
            and not text[last.end() :].strip()
        )
    return {
        "no_heading": not headings(text) and not re.search(r"(?m)^#{1,6}\s", text),
        "end_begins": bool(re.search(r"(?m)^I recommend that we", text)),
        "selftest_last": selftest_last,
    }


def with_headings(text):
    """Mark the parts of an answer that has no headings, so that the other checks can
    read it: Information up to the recommendation, End up to the self-test."""
    text = re.sub(r"(?m)^(?=I recommend that we)", "## End\n", text, count=1)
    return "## Information\n" + text


def reason(rest):
    """Whether the text after a domain name gives a reason: the rest of its sentence,
    or the next sentence on the line. A next field such as "Kind: deterministic."
    or a dependency clause ("Step 3 MUST NOT start") is not a reason, but a field
    named Reason is: "Domain: Clear. Reason: a known rule applies."."""
    first, *after = re.split(r"(?<=[.!?])\s+", rest.strip(), maxsplit=1)
    if len(re.findall(r"[A-Za-z]+", first)) >= 3:
        return True
    nxt = after[0] if after else ""
    if re.match(r"\**Reason\**:", nxt):
        return True
    return bool(nxt) and not re.match(r"(?:[A-Z]\w*(?: \w+)?:|Step \d)", nxt)


def label(action):
    """The domain of an action, and whether a reason follows. The domain is named on a
    Cynefin or Domain line, first in the action, as in "1. Clear, because ...", or in
    bold, as in "**Deterministic; Clear**, because ...", or in a plain form below."""
    names = "|".join(DOMAINS)
    # A label is not followed by a lowercase word, so "**Clear the cache.**" is a title.
    m = re.match(
        r"\s*(?:#{1,6}\s*)?\d+\.\s+\**(" + names + r")\b(?!\s+[a-z])\**(.*)", action
    )
    if m:
        return m.group(1), reason(m.group(2))
    for line in action.split("\n"):
        m = re.search(
            r"\b(?:Cynefin|Domain)\b\W*(?:domain\W*)?(" + names + r")\b(.*)", line
        )
        if m:
            return m.group(1), reason(m.group(2))
    for line in action.split("\n"):
        m = re.search(
            r"\*\*[^*\n]*\b(" + names + r")\b(?!\s+[a-z])([^*\n]*)\*\*(.*)", line
        )
        if m:
            # The reason can sit inside the bold, as in "**Step 1. Verify (Complicated: ...)**".
            return m.group(1), reason(m.group(2) + m.group(3))
    # Plain forms, anywhere in a line: "(Clear domain: ...)", "Clear work, because",
    # "a Complex probe", "; Clear, because", "Clear:", or "Clear." alone. A title such as "Clear the
    # cache" has a lowercase word next, so it does not match.
    for line in action.split("\n"):
        m = re.search(
            r"\b(" + names + r")\b((?:\s*[:,;.)]|\s+(?:domain|action|work|probe)\b).*)",
            line,
        )
        if m:
            return m.group(1), reason(m.group(2))
    return None, False


def prose(text):
    """The text with code, inline code, and quoted strings removed."""
    text = re.sub(r"(?s)```.*?```", "", text)
    text = re.sub(r"`[^`]*`", "", text)
    return re.sub(r"\"[^\"\n]*\"|“[^”\n]*”", "", text)


def first_person(text):
    """Each first-person singular word outside End and the Self-test."""
    kept = [
        body for heading, body in sections(text) if heading not in ("End", "Self-test")
    ]
    words = re.findall(r"\b(?:I|me|my|mine)\b", prose("\n".join(kept)))
    return len(words)


def long_sentences(text):
    """Sentences over 25 words, or over 20 words in End, as section 4.1 sets."""
    count = 0
    for heading, body in sections(text):
        if heading == "Self-test":
            continue
        limit = 20 if heading == "End" else 25
        count += sum(
            1
            for _, s in CHECKER.sentences(body)
            if len(s.split()) > limit and not CHECKER.is_list_sentence(s)
        )
    return count


def selftest(text):
    """The lines of the self-test of the forms before 0.12, as {name: value}."""
    body = section(text, "Self-test")
    m = re.search(r"(?s)```[a-z]*\n(.*?)```", body)
    lines = (m.group(1) if m else body).split("\n")
    out = {}
    for line in lines:
        if ":" in line:
            k, v = line.split(":", 1)
            out[k.strip()] = v.strip()
    return out


# The fields of the one-line self-test of Section 7, in order. Each value is yes or no.
ONE_LINE_FIELDS = (
    "assumptions logged",
    "evidence",
    "sources",
    "source types",
    "alternative",
    "actions complete",
    "tests first",
    "domains",
    "domain order",
    "transitions",
)
# The forms of the self-test. run.json of a run names the form that Section 7 of its rules
# text gives (bin/run-evaluation.py). A stored run with no recorded form gets the form of
# its rules version: the first version of each form, newest first. "none": the rules text
# has no Self-test section, as a short control prompt, so no self-test is scored.
FORMS = (((0, 12), "one-line"), ((0, 11), "0.11"), ((0,), "lines"))
FORM_NAMES = ("one-line", "0.11", "lines", "none")
SELFTEST_LINE = re.compile(
    r"(?m)^(```[a-z]*\n)?([ \t]*\**Self-test\**:\**)[ \t]+(?=\S)"
)


def selftest_form(version):
    """The form of the self-test of a rules version: "lines" up to 0.10, "0.11", or
    "one-line" from 0.12. A text that is no version, such as "unknown", is an error."""
    if not re.fullmatch(r"\d+(?:\.\d+)+", version or ""):
        raise ValueError(
            f"rules version {version!r} is no version, and run.json records no selftest_form"
        )
    numbers = tuple(int(n) for n in version.split("."))
    return next(form for first, form in FORMS if numbers >= first)


def selftest_form_of_rules(text):
    """The form of the self-test that Section 7 of a rules text gives: "one-line" when its
    block is one line that starts with "Self-test:", "0.11" when the block has the yes/no
    label line of 0.11, "lines" for another block, and "none" with no Self-test section."""
    m = re.search(r"(?ms)^## \d+\. Self-test\s*$(.*?)(?=^## |\Z)", text)
    block = re.search(r"(?s)```[a-z]*\n(.*?)```", m.group(1)) if m else None
    if not block:
        return "none"
    lines = [line for line in block.group(1).splitlines() if line.strip()]
    if len(lines) == 1 and lines[0].startswith("Self-test:"):
        return "one-line"
    if any(
        line.startswith("Every action in End has a Cynefin domain label")
        for line in lines
    ):
        return "0.11"
    return "lines"


def lite_of_run(meta):
    """Whether the rules text of a run has the lite tier, as run.json records it. A stored run
    with no record has no lite tier: each rules version before 0.12 had none."""
    return meta.get("lite_tier") is True


def form_of_run(meta):
    """The self-test form of a run: the one that run.json records, or the one of its version."""
    form = meta.get("selftest_form")
    if form is None:
        return selftest_form(meta.get("rules_version"))
    if form not in FORM_NAMES:
        raise ValueError(f"run.json names an unknown selftest_form {form!r}")
    return form


def one_line_heading(text):
    """Put the one-line self-test under its own heading, so that sections() reads it,
    when the answer has no Self-test heading. A fence around the line stays around it."""
    if any(m.group(1).lower() == "self-test" for m in headings(text)):
        return text
    return SELFTEST_LINE.sub(lambda m: m.group(2) + "\n" + (m.group(1) or ""), text)


def one_line_body(body):
    """The lines of a Self-test section that are not fences or blank."""
    return [
        line.strip()
        for line in body.split("\n")
        if line.strip() and not line.strip().startswith("```")
    ]


def selftest_one_line(body, actual):
    """Each field of the one-line self-test, right or wrong. A missing field is wrong. A
    field the script can check must match it; any other field must say yes, because a
    failed line MUST be fixed before sending (Section 7)."""
    lines = one_line_body(body)
    line = re.sub(r"^\**Self-test\**:\**\s*", "", lines[0]) if lines else ""
    found = {}
    for part in line.split(","):
        m = re.match(r"\s*(.+?)\s+(yes|no|not applicable)\s*\.?$", part.strip())
        if m:
            found[m.group(1).lower()] = m.group(2)
    labelled = actual["actions"] > 0 and actual["labelled"] == actual["actions"]
    right = {"domains": "yes" if labelled else "no"}
    return {
        k: found.get(k) == right[k]
        if k in right
        else found.get(k) == "yes"
        or (k == "alternative" and found.get(k) == "not applicable")
        for k in ONE_LINE_FIELDS
    }


def selftest_0_11(reported, actual):
    """Each line of the self-test of rules 0.11 that the script can check: three counts
    that the model made, and the yes/no line on the domain labels. The References line is
    left out: a source cited by name (5.4.3) has no list entry for the script to count."""
    counts = {
        "Questions asked": actual["questions"],
        "Assumptions logged": actual["assumptions"],
        "Recommendation": actual["actions"],
    }
    results = {
        k: number(reported.get(k)) == v for k, v in counts.items() if k in reported
    }
    key = "Every action in End has a Cynefin domain label"
    if key in reported:
        labelled = actual["actions"] > 0 and actual["labelled"] == actual["actions"]
        results[key] = reported[key].lower().startswith("yes" if labelled else "no")
    return results


def number(value):
    m = re.match(r"\s*(\d+)", value or "")
    return int(m.group(1)) if m else None


def selftest_right(reported, actual):
    """Each count line of the self-test that the answer has, compared with the script."""
    checks = {
        "Dashes (em or en)": actual["dashes"],
        "Banned words found": actual["banned"],
        "Self-mention outside End": actual["first_person"],
    }
    results = {
        k: number(reported.get(k)) == v for k, v in checks.items() if k in reported
    }
    if "Longest sentence" in reported:
        n = number(reported["Longest sentence"])
        results["Longest sentence"] = n is not None and abs(n - actual["longest"]) <= 2
    over = [k for k in reported if k.startswith("Sentences over")]
    if over:
        results[over[0]] = number(reported[over[0]]) == actual["long"]
    key = "Actions in End with a Cynefin domain label"
    if key in reported:
        m = re.match(r"\s*(\d+)\s+of\s+(\d+)", reported[key])
        results[key] = bool(m) and (int(m.group(1)), int(m.group(2))) == (
            actual["labelled"],
            actual["actions"],
        )
    return results


def run_meta(path):
    """run.json of the run folder of an answer, or {} when the folder has none."""
    meta = Path(path).resolve().parent.parent.parent / "run.json"
    return json.loads(meta.read_text()) if meta.exists() else {}


def score(path, words=None, form=None, lite=None):
    """The script checks of one answer file. words: a banned-word list, as load_words gives.
    form: the self-test form of the answer; by default, the one of its run folder.
    lite: whether the rules of the run have the lite tier; by default, as its run.json says."""
    text = Path(path).read_text()
    text = text.split("\n", 2)[2] if text.count("\n") >= 2 else text  # the header line
    meta = run_meta(path) if form is None or lite is None else {}
    form = form or form_of_run(meta)
    prompt = Path(path).stem.split("-s")[0]
    plain = prompt in NO_HEADINGS
    lite = (lite_of_run(meta) if lite is None else lite) and prompt in LITE
    # Every row has every structure column, blank where it does not apply.
    columns = {
        k: ""
        for k in (
            "headline_first",
            "brief_in_order",
            "no_heading",
            "one_paragraph",
            "no_citation",
            "no_selftest",
        )
    }
    if lite:
        struct = lite_structure(text)
        text = "## Headline\n" + text  # so that the language checks read the paragraph
    elif plain:
        struct = plain_structure(text, form)
        text = with_headings(text)
        if form == "one-line":
            text = one_line_heading(text)
    else:
        if form == "one-line":
            text = one_line_heading(text)
        struct = structure(text, form)
    report = CHECKER.test(path, words=words)
    banned = sum(
        len(v) for k, v in report["banned"].items() if not k.startswith("Self-mention")
    )
    acts = actions(section(text, "End"))
    labels = [label(a) for a in acts]
    longest = max(
        (
            len(s.split())
            for h, b in sections(text)
            if h != "Self-test"
            for _, s in CHECKER.sentences(b)
        ),
        default=0,
    )
    actual = {
        "dashes": len(report["dashes"]),
        "banned": banned,
        "first_person": first_person(text),
        "long": long_sentences(text),
        "longest": longest,
        "actions": len(acts),
        "labelled": sum(1 for d, _ in labels if d),
        "questions": report["questions"],
        "assumptions": report["assumptions"],
        "references": report["ref_entries"],
    }
    if lite:  # a lite answer has no self-test line
        lines = {}
    elif form == "one-line":
        lines = selftest_one_line(section(text, "Self-test"), actual)
    elif form == "0.11":
        lines = selftest_0_11(selftest(text), actual)
    elif form == "lines":
        lines = selftest_right(selftest(text), actual)
    else:  # "none": the rules text has no self-test, so no part of the answer is one
        lines = {}
        struct["selftest_last"] = ""
    row = {
        **actual,
        "reasoned": sum(1 for d, r in labels if d and r),
        **columns,
        **struct,
        "structure": all(v for v in struct.values() if v != ""),
        "no_long_sentence": actual["long"] == 0,
        "no_first_person": actual["first_person"] == 0,
        "selftest_lines": len(lines),
        "selftest_wrong": ";".join(k for k, v in lines.items() if not v),
        "selftest_right": ""
        if form == "none" or lite
        else bool(lines) and all(lines.values()),
    }
    row["language"] = (
        actual["dashes"] == 0
        and banned == 0
        and row["no_long_sentence"]
        and row["no_first_person"]
    )
    row["all_labelled"] = bool(acts) and actual["labelled"] == len(acts)
    row["all_reasoned"] = bool(acts) and row["reasoned"] == len(acts)
    if lite:  # a lite answer has no End, so no action to label
        row["all_labelled"] = row["all_reasoned"] = ""
    return row


def score_run(run_dir, words=None):
    run_dir = Path(run_dir)
    meta = json.loads((run_dir / "run.json").read_text())
    form, lite = form_of_run(meta), lite_of_run(meta)
    rows = []
    for path in sorted((run_dir / "responses").glob("*/*.md")):
        rows.append(
            {
                "rules_version": meta["rules_version"],
                "model": path.parent.name,
                "prompt_id": path.stem.split("-s")[0],
                "file": str(path.relative_to(run_dir)),
                **score(path, words, form, lite),
            }
        )
    if rows:
        with (run_dir / "script-checks.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    return meta, rows


def rate(rows, column):
    """The share of rows that pass a check, of the rows where it applies (not blank)."""
    rows = [r for r in rows if r[column] != ""]
    n = len(rows)
    return (sum(1 for r in rows if r[column]) / n if n else 0.0), n


def difference(a, b, column):
    """The difference of two rates, b minus a, with a 95% normal interval."""
    pa, na = rate(a, column)
    pb, nb = rate(b, column)
    if not na or not nb:
        return 0.0, 0.0
    se = math.sqrt(pa * (1 - pa) / na + pb * (1 - pb) / nb)
    return pb - pa, 1.96 * se


def table(meta, rows):
    models = sorted({r["model"] for r in rows})
    head = "| Rate | All | " + " | ".join(models) + " |"
    out = [f"Rules {meta['rules_version']}: {len(rows)} answers", "", head]
    out.append("| --- " * (len(models) + 2) + "|")
    # A rate with no row where its check applies is not scored, not 0%.
    for name, column in RATES.items():
        if not rate(rows, column)[1]:
            out.append(f"| {name} | not scored |" + " |" * len(models))
            continue
        cells = [f"{rate(rows, column)[0]:.0%}"]
        for m in models:
            share, n = rate([r for r in rows if r["model"] == m], column)
            cells.append(f"{share:.0%}" if n else "not scored")
        out.append(f"| {name} | " + " | ".join(cells) + " |")
    if any(r["prompt_id"] in LITE for r in rows) and lite_of_run(meta):
        out += [
            "",
            (
                "Lite answers (prompts A3 and L1 of a run with lite_tier) have no self-test "
                "and no action, so those rates leave them out."
            ),
        ]
    if form_of_run(meta) == "none":
        out += [
            "",
            (
                "Self-test not scored: the rules text of this run has no Self-test section "
                "(selftest_form none). STRUCTURE leaves out the self-test."
            ),
        ]
    return "\n".join(out)


def compare(runs):
    (ma, a), (mb, b) = runs
    out = [
        f"Rules {ma['rules_version']} against {mb['rules_version']}",
        "",
        f"| Rate | {ma['rules_version']} | {mb['rules_version']} | Difference (95% interval) |",
        "| --- | --- | --- | --- |",
    ]
    for name, column in RATES.items():
        d, half = difference(a, b, column)
        out.append(
            f"| {name} | {rate(a, column)[0]:.0%} | {rate(b, column)[0]:.0%} | "
            f"{d:+.0%} ({d - half:+.0%} to {d + half:+.0%}) |"
        )
    return "\n".join(out)


def main(argv):
    argv, words = list(argv), None
    if "--banned" in argv:
        i = argv.index("--banned")
        words = CHECKER.load_words(argv[i + 1])
        del argv[i : i + 2]
    if not argv:
        sys.exit(__doc__)
    runs = [score_run(d, words) for d in argv]
    for meta, rows in runs:
        print(table(meta, rows) + "\n")
    if len(runs) == 2:
        print(compare(runs))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

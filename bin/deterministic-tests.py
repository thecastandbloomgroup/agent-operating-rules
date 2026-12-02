"""First-party conformity assessment: test a Markdown file against model-operating-rules.md.
Usage: bin/deterministic-tests.py FILE [--instructions] [--check | --repair] [--tier TIER] [--banned LIST]
  --instructions  treat all sentences as instructions: 20-word limit
  --tier TIER     also test the parts of the tier of Section 3: lite (one paragraph with no
                  heading, no bracket citation and no self-test line) or full (Headline, Background, Relevance, Information, End,
                  and the self-test line last). Without it, no part is tested
  --check         add the failed tests to the report, and exit 1 when one fails
  --repair        print a repair message that names each failed part, and exit 1; print nothing and exit 0 for a pass
  --banned LIST   read the banned words from LIST, not sources/banned-words.txt
"""

import json
import re
import sys
from pathlib import Path


def load_words(path=None):
    """Read a banned-word list into {category: [entries]}.
    A category starts at a line "## Name" or "[Name]"; lines that start with # are notes."""
    path = (
        path or Path(__file__).resolve().parent.parent / "sources" / "banned-words.txt"
    )
    cats, cur = {}, None
    for line in Path(path).read_text().splitlines():
        line = line.strip()
        if line.startswith("## "):
            cur = line[3:]
            cats[cur] = []
        elif line.startswith("[") and line.endswith("]"):
            cur = line[1:-1]
            cats[cur] = []
        elif not line or line.startswith("#"):
            continue
        elif cur:
            cats[cur].append(line.lower())
    return cats


WORDS = load_words()
NOMINAL = [
    r"\bmake a decision\b",
    r"\bperform an analysis\b",
    r"\bconduct a review\b",
    r"\bprovide a recommendation\b",
    r"\bgive consideration\b",
    r"\btake into consideration\b",
    r"\bmake an assumption\b",
    r"\bcarry out an assessment\b",
]
GERUND_NOUN = r"\b(testing|building|measuring|planning|writing|checking|running)\s+of\b"
PASSIVE = r"\b(is|are|was|were|be|been|being)\s+(\w+ed|\w+en|known|done|given|made|shown|written|read|sent|set|put|told|found|built|held|kept|left|lost|met|paid|said|seen|taken|thought)\b"
# An inline code span: its words are verbatim text, so Section 4.1 item 8 leaves them out of the count.
CODE_SPAN = re.compile(r"(`+)(?:(?!\1).)+?\1")
EXEMPT_PREFIX = ("```", "[", "|", "<", "Assumption: <")


def syllables(word):
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 0
    if len(w) <= 3:
        return 1
    w = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", w)
    w = re.sub(r"^y", "", w)
    groups = re.findall(r"[aeiouy]+", w)
    return max(1, len(groups))


def readability(sents):
    """Grade the prose sentences only, so that table rows and code do not count as one long sentence.
    A page with no prose sentence has no grade."""
    if not sents:
        return None, None
    words = [w for s in sents for w in re.findall(r"[A-Za-z]+", s)]
    sents = len(sents)
    nw = max(1, len(words))
    syl = sum(syllables(w) for w in words)
    fk = 0.39 * nw / sents + 11.8 * syl / nw - 15.59
    ease = 206.835 - 1.015 * nw / sents - 84.6 * syl / nw
    return round(fk, 1), round(ease, 1)


def sentences(text):
    out = []
    in_code = False
    for ln, line in enumerate(text.split("\n"), 1):
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code or not line.strip() or line.lstrip().startswith(EXEMPT_PREFIX):
            continue
        if line.startswith("#"):
            continue
        body = re.sub(r"^\s*(?:[-*]|\d+\.)\s+", "", line)
        body = re.sub(r"\*\*(.+?)\*\*", r"\1", body)
        for s in re.split(r"(?<=[.!?])\s+(?=[A-Z\"(])", body):
            s = s.strip()
            if s:
                out.append((ln, s))
    return out


def prose_words(s):
    """The words of a sentence that the length limit counts: all but the words of inline code spans (4.1.8)."""
    return sum(1 for w in CODE_SPAN.sub(" ", s).split() if re.search(r"\w", w))


def is_list_sentence(s):
    return s.startswith("Examples:") or s.count(",") >= 5 or s.count("(") >= 3


# The seven heading names of Section 3. A heading is a line that is only one of them:
# with or without Markdown hashes, bold, or a colon. The rules fix the names, not the syntax.
HEADINGS = (
    "Headline",
    "Background",
    "Relevance",
    "Information",
    "End",
    "Follow-up",
    "Self-test",
)
HEADING = re.compile(
    r"(?im)^[ \t]*#{0,6}[ \t]*\**[ \t]*("
    + "|".join(HEADINGS)
    + r")[ \t]*\**:?\**[ \t]*$"
)
# A line of the assumption log (5.2): "Assumption: ..." or "Assumption 2: ...", in a list or bold.
ASSUMPTION = re.compile(
    r"(?m)^[ \t]*(?:[-*]|\d+\.)?[ \t]*[*_`]*Assumption(?: \d+)?[*_`]*:"
)


def headings(text):
    """The heading lines of an answer that are not inside a code block."""
    fences = [m.start() for m in re.finditer(r"(?m)^[ \t]*```", text)]
    return [
        m
        for m in HEADING.finditer(text)
        if sum(1 for f in fences if f < m.start()) % 2 == 0
    ]


def end_section(text):
    """The text under the End heading up to the next heading, or None with no End heading."""
    marks = headings(text)
    for i, m in enumerate(marks):
        if m.group(1).lower() == "end":
            return text[
                m.end() : marks[i + 1].start() if i + 1 < len(marks) else len(text)
            ]
    return None


def actions(end):
    """The top-level actions of End, each with its text up to the next one. An action
    starts as a heading ("### 1. Keep summaries as drafts"), as a step at the start of
    a line ("**Step 1.**", "Step 1:", or "Step 1 (now)"), or as a numbered line. The first form found wins,
    so the numbered fields of a heading or a step are not actions. Prose with no list
    can name its steps inline, as in "Step 1: paste the lines"."""
    forms = (
        r"(?m)^#{1,6}[ \t]*\d+\.\s",
        r"(?m)^[ \t]*(?:#{1,6}[ \t]*)?\**Step (\d+)(?:[.:,)*]| \()",
        r"(?m)^\d+\.\s",
        r"\bStep (\d+):",
    )
    starts = []
    for form in forms:
        starts, seen = [], set()
        for m in re.finditer(form, end):
            # A step named again, as in "Step 2: check them after Step 1:", is not new.
            n = m.group(1) if m.groups() else m.start()
            if n not in seen:
                seen.add(n)
                starts.append(m)
        if starts:
            break
    return [
        end[m.start() : starts[i + 1].start() if i + 1 < len(starts) else len(end)]
        for i, m in enumerate(starts)
    ]


def is_question(sentence):
    """A sentence that ends with a question mark. A quoted question, as in 'He asked "Why?"', is not one."""
    return sentence.rstrip("*_ ").endswith("?")


# The tiers of Section 3, and the parts that the full tier needs, in order.
TIERS = ("lite", "full")
FULL_PARTS = ("Headline", "Background", "Relevance", "Information", "End")
SELFTEST_LINE = re.compile(r"^[ \t]*\**Self-test\**:")


def paragraphs(text):
    """The count of blocks of a text that are not a heading or a self-test line. A block
    is a run of lines with no blank line. A blank line inside a code block does not end it."""
    count, in_block, in_code = 0, False, False
    for line in text.split("\n"):
        fence = line.strip().startswith("```")
        if not in_code and (
            HEADING.fullmatch(line) or SELFTEST_LINE.match(line) or not line.strip()
        ):
            in_block = False
            continue
        if not in_block:
            count += 1
            in_block = True
        if fence:
            in_code = not in_code
    return count


def has_selftest(text):
    """Whether a text has a Self-test heading, or a self-test line, in a code block or not."""
    if any(m.group(1).lower() == "self-test" for m in headings(text)):
        return True
    return any(SELFTEST_LINE.match(line) for line in text.split("\n"))


def tier_parts(text, tier):
    """The name of each part that the tier of Section 3 lacks or forbids in a response."""
    names = [m.group(1).lower() for m in headings(text)]
    broken = []
    if tier == "lite":
        # One paragraph with no heading. It names its source, so it has no bracket number.
        if names or re.search(r"(?m)^#{1,6}\s", prose_lines(text)):
            broken.append("heading")
        if paragraphs(text) != 1:
            broken.append("paragraphs")
        if re.search(r"\[\d+\]", prose_lines(text)):
            broken.append("citation")
        if has_selftest(text):
            broken.append("self-test")
        return broken
    wanted = [p.lower() for p in FULL_PARTS]
    broken = [p for p in wanted if p not in names]
    found = [n for n in names if n in wanted]
    if not broken and (found != wanted or names[0] != "headline"):
        broken.append("order")
    lines = [
        line.strip()
        for line in text.split("\n")
        if line.strip() and not line.strip().startswith("```")
    ]
    last = bool(lines) and bool(SELFTEST_LINE.match(lines[-1]))
    if not last and not (names and names[-1] == "self-test"):
        broken.append("self-test")
    return broken


def split_references(text):
    """The body and the References list. The rules name no form for the heading,
    so take the last line that is only the word, as a heading, bold, or with a colon."""
    heads = list(re.finditer(r"(?im)^[#\s]*\**References:?\**:?\s*$", text))
    if not heads:
        return text, ""
    return text[: heads[-1].start()], text[heads[-1].end() :]


def test(path, instructions=False, words=None, tier=None):
    text = Path(path).read_text()
    body, refs = split_references(text)
    R = {}
    sents = sentences(body)
    limit = 20 if instructions else 25

    R["sentences"] = len(sents)
    R["words"] = len(body.split())

    long = [
        (ln, prose_words(s), s[:60])
        for ln, s in sents
        if prose_words(s) > limit and not is_list_sentence(s)
    ]
    R["long_sentences"] = long

    dashes = [
        (i, line[:60])
        for i, line in enumerate(text.split("\n"), 1)
        if "—" in line or "–" in line
    ]
    R["dashes"] = dashes

    low = body.lower()

    def hits(words):
        found = []
        for w in words:
            for m in re.finditer(r"\b" + re.escape(w) + r"\b", low):
                after = low[m.end() : m.end() + 10]
                before = low[max(0, m.start() - 2) : m.start()]
                if w == "very" and after.startswith((" likely", " unlikely")):
                    continue  # IPCC scale terms
                if (
                    '"' in before
                    or "`" in before
                    or "examples:" in low[max(0, m.start() - 250) : m.start()]
                ):
                    continue  # quoted counter-example
                if "(" in before:
                    continue
                ctx = body[max(0, m.start() - 40) : m.end() + 40].replace("\n", " ")
                found.append((w, ctx))
        return found

    R["banned"] = {cat: hits(words) for cat, words in (words or WORDS).items()}
    R["banned_total"] = sum(len(v) for v in R["banned"].values())

    def unquoted(pattern):
        return [
            m.group(0)
            for m in re.finditer(pattern, low)
            if '"' not in low[max(0, m.start() - 2) : m.start()]
        ]

    R["nominalizations"] = [x for p in NOMINAL for x in unquoted(p)]
    R["gerund_nouns"] = unquoted(GERUND_NOUN)
    pas = []
    for ln, s in sents:
        for m in re.finditer(PASSIVE, s):
            pas.append((ln, m.group(0), s[:60]))
    R["passive_count"] = len(pas)
    R["passive_sample"] = pas[:8]

    R["fk_grade"], R["flesch_ease"] = readability([s for _, s in sents])

    # citations
    cites = [int(x) for x in re.findall(r"\[(\d+)\]", body)]
    order = list(dict.fromkeys(cites))
    R["citation_order_ok"] = order == list(range(1, len(order) + 1))
    R["citations_first_appearance"] = order
    multi = [
        (i, line[:60])
        for i, line in enumerate(body.split("\n"), 1)
        if len(re.findall(r"\[\d+\]", line)) > 1
    ]
    R["multi_citation_lines"] = multi
    entries = re.findall(r"(?m)^\[(\d+)\] (.+)$", refs)
    R["ref_entries"] = len(entries)
    R["refs_untagged"] = [
        n for n, e in entries if not re.search(r"\[(P|S|T|U)\]\s*$", e)
    ]
    R["refs_uncited"] = [int(n) for n, _ in entries if int(n) not in order]
    R["cites_unlisted"] = [n for n in order if str(n) not in dict(entries)]
    blank_sep = all(b.strip() == "" for b in re.findall(r"\]\s*\n(.*)\n\[\d+\]", refs))
    R["refs_blank_line_separated"] = blank_sep if entries else None

    # The counts that the self-test no longer asks the model to make (Section 7).
    # Only a response has an End heading, so actions is None on any other page.
    R["questions"] = sum(1 for _, s in sents if is_question(s))
    R["assumptions"] = len(ASSUMPTION.findall(prose_lines(body)))
    end = end_section(body)
    R["actions"] = None if end is None else len(actions(end))
    # The parts of the tier, only when the tier is named, so the report of each other form is as before.
    if tier:
        R["tier"] = tier
        R["parts_broken"] = tier_parts(text, tier)
        if tier == "lite":
            R["paragraphs"] = paragraphs(text)
    return R


def prose_lines(text):
    """The text with its code blocks removed."""
    return re.sub(r"(?ms)^[ \t]*```.*?^[ \t]*```", "", text)


def failures(R):
    """Name each test of the report that fails. The passive voice is a count, not a failure (4.1.2)."""
    passes = {
        "long sentences (4.1.1)": not R["long_sentences"],
        "dashes (4.3.1)": not R["dashes"],
        "banned words (4.2.3, 4.2.6, 4.4)": R["banned_total"] == 0,
        "nominalizations (4.2.4)": not R["nominalizations"],
        "gerund nouns (4.1.6)": not R["gerund_nouns"],
        "Flesch-Kincaid grade over 10 (4.1.7)": R["fk_grade"] is None
        or R["fk_grade"] <= 10,
        "citations out of order (5.4.1)": R["citation_order_ok"],
        "more than one citation on a line (5.4.1)": not R["multi_citation_lines"],
        "no blank line between references (5.4.1)": R["refs_blank_line_separated"]
        is not False,
        "reference with no source-type tag (5.4.4)": not R["refs_untagged"],
        "reference never cited": not R["refs_uncited"],
        "citation with no reference": not R["cites_unlisted"],
        # A page with no End heading is not a response, so Sections 2 and 6 do not limit it.
        "more than three questions (2.2)": R["actions"] is None or R["questions"] <= 3,
        "not three to five actions in End (6.1)": R["actions"] is None
        or 3 <= R["actions"] <= 5,
        "parts of the tier (3)": not R.get("parts_broken"),
    }
    if R.get("tier") == "lite":
        # Section 5.4 items 1 and 4 do not bind a lite answer: the part "citation" names a number.
        for name in [n for n in passes if "reference" in n or "citation" in n]:
            del passes[name]
    return [name for name, ok in passes.items() if not ok]


# The wording of a repair turn, for this script and for second-turn.py. A repair turn that
# names the broken part fixed 10 of 12 answers, against 3 of 12 for a plain retry.
REPAIR_FRAME = """A reviewer checked {what} against its rules.
Broken: {parts}.
Answer the prompt again {form}."""


def repair_message(parts, what="your answer", form="in full"):
    """The repair message for the broken parts, each a short phrase. form: "in full", or
    "in one paragraph" for a lite answer, which has no other part."""
    return REPAIR_FRAME.format(what=what, parts="; ".join(parts), form=form)


def _quote(text):
    """Page text for a quoted place: one line, with no double quote that could close the quote."""
    return " ".join(str(text).replace('"', "'").split())


def _lines(items):
    """ "line 3" or "lines 3, 7" for the line numbers of the entries, without a repeat."""
    numbers = list(dict.fromkeys(str(i[0]) for i in items))
    return ("lines " if len(numbers) > 1 else "line ") + ", ".join(numbers)


def _listed(items, quote=True):
    """The entries as a list for a sentence, up to five, then the count of the rest."""
    items = list(dict.fromkeys(items))
    shown = [f'"{_quote(i)}"' if quote else _quote(i) for i in items[:5]]
    if len(items) > 5:
        shown.append(f"{len(items) - 5} more")
    return ", ".join(shown)


def _long(R, limit):
    shown = "; ".join(
        f'line {ln} has {n} words and starts "{_quote(start)}"'
        for ln, n, start in R["long_sentences"][:5]
    )
    more = len(R["long_sentences"]) - 5
    rest = f"; {more} more" if more > 0 else ""
    return f"sentences have more than {limit} words (4.1.1): {shown}{rest}"


# One phrase for each test of failures(), by the name that failures() gives it.
REPAIR_PARTS = {
    "long sentences (4.1.1)": _long,
    "dashes (4.3.1)": lambda R, limit: (
        f"an em dash or an en dash appears on {_lines(R['dashes'])} (4.3.1)"
    ),
    "banned words (4.2.3, 4.2.6, 4.4)": lambda R, limit: (
        "banned words appear (4.4): "
        + _listed([w for hits in R["banned"].values() for w, _ in hits])
    ),
    "nominalizations (4.2.4)": lambda R, limit: (
        "a noun phrase has a verb form (4.2.4): " + _listed(R["nominalizations"])
    ),
    "gerund nouns (4.1.6)": lambda R, limit: (
        "a gerund is a noun (4.1.6): " + _listed(R["gerund_nouns"])
    ),
    "Flesch-Kincaid grade over 10 (4.1.7)": lambda R, limit: (
        f"the Flesch-Kincaid grade is {R['fk_grade']}, over the limit of 10 (4.1.7)"
    ),
    "citations out of order (5.4.1)": lambda R, limit: (
        "the citations are not numbered in order of first appearance (5.4.1)"
    ),
    "more than one citation on a line (5.4.1)": lambda R, limit: (
        f"more than one citation is on {_lines(R['multi_citation_lines'])} (5.4.1)"
    ),
    "no blank line between references (5.4.1)": lambda R, limit: (
        "a blank line does not separate the entries of the References list (5.4.1)"
    ),
    "reference with no source-type tag (5.4.4)": lambda R, limit: (
        f"reference {_listed(R['refs_untagged'], False)} has no source-type tag "
        "P, S, T or U at its end (5.4.4)"
    ),
    "reference never cited": lambda R, limit: (
        f"reference {_listed(R['refs_uncited'], False)} is never cited in the text"
    ),
    "citation with no reference": lambda R, limit: (
        f"citation {_listed(R['cites_unlisted'], False)} has no entry in the References list"
    ),
    "more than three questions (2.2)": lambda R, limit: (
        f"the response asks {R['questions']} questions, and 3 is the most (2.2)"
    ),
    "not three to five actions in End (6.1)": lambda R, limit: (
        f"End has {R['actions']} actions, and it needs three to five (6.1)"
    ),
}


# One phrase for each part that tier_parts() names.
TIER_PHRASES = {
    "heading": "the lite answer has a heading, and it needs none (3)",
    "citation": (
        "the lite answer cites a source by number; name the source in the sentence, "
        "or use a label of Section 5.1 item 3 (3)"
    ),
    "paragraphs": "the lite answer has {paragraphs} paragraphs, and it needs one (3)",
    "self-test": "a lite answer has no self-test line (3)",
    "order": "the parts are not Headline, Background, Relevance, Information, End, in order (3)",
}


def _tier(R, limit):
    phrases = []
    for part in R["parts_broken"]:
        if R["tier"] == "full" and part == "self-test":
            phrases.append("the self-test line is not the last line (7)")
        elif R["tier"] == "full" and part != "order":
            phrases.append(f"the {part.capitalize()} part is missing (3)")
        else:
            phrases.append(TIER_PHRASES[part].format(paragraphs=R.get("paragraphs")))
    return "; ".join(phrases)


REPAIR_PARTS["parts of the tier (3)"] = _tier


def repair(R, limit):
    """The repair message for a report that fails, or "" for a pass."""
    parts = [REPAIR_PARTS[name](R, limit) for name in failures(R)]
    form = "in one paragraph" if R.get("tier") == "lite" else "in full"
    return repair_message(parts, form=form) if parts else ""


if __name__ == "__main__":
    args = sys.argv[1:]
    banned = None
    if "--banned" in args:
        i = args.index("--banned")
        banned = load_words(args[i + 1])
        del args[i : i + 2]
    tier = None
    if "--tier" in args:
        i = args.index("--tier")
        tier = args[i + 1] if i + 1 < len(args) else None
        if tier not in TIERS:
            print("--tier needs lite or full", file=sys.stderr)
            sys.exit(2)
        del args[i : i + 2]
    path = next(a for a in args if not a.startswith("--"))
    report = test(path, "--instructions" in args, banned, tier)
    if "--repair" in args:
        message = repair(report, 20 if "--instructions" in args else 25)
        if message:
            print(message)
        sys.exit(1 if message else 0)
    if "--check" in args:
        report["failures"] = failures(report)
    print(json.dumps(report, indent=1, ensure_ascii=False))
    sys.exit(1 if report.get("failures") else 0)

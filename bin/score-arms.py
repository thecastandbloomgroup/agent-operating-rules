"""Score two run folders against the marks of a plan.json, with no judge and no API call.
Usage: bin/score-arms.py PLAN_JSON [--control DIR] [--candidate DIR] [--out FILE]
The run folders default to control.run and candidate.run of the plan. Each needs
calls.csv (bin/run-evaluation.py), script-checks.csv (bin/script-checks.py) for a
mark of the script checks, and scores.csv for the mark judged-pass.
It writes result.json (or FILE) and prints one line per mark. The format of the plan
and the result is in docs/reference/plan-and-result.md. It exits 1 when a mark fails.
"""

import csv
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
Z = 1.96
# Columns of script-checks.csv that hold a count: the check passes when the count is 0.
COUNTS = ("banned", "dashes", "first_person", "long")


def wilson(passes, n):
    """The 95% Wilson interval of passes of n, as (low, high)."""
    if not n:
        return 0.0, 0.0
    p = passes / n
    centre = (p + Z * Z / (2 * n)) / (1 + Z * Z / n)
    half = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / (1 + Z * Z / n)
    return centre - half, centre + half


def newcombe(a, b):
    """The 95% interval of the difference of two rates, b minus a (Newcombe, method 10)."""
    (pa, na), (pb, nb) = a, b
    la, ua = wilson(round(pa * na), na)
    lb, ub = wilson(round(pb * nb), nb)
    d = pb - pa
    low = d - math.sqrt((pb - lb) ** 2 + (ua - pa) ** 2)
    high = d + math.sqrt((ub - pb) ** 2 + (pa - la) ** 2)
    return low, high


def read_csv(path, needed=True):
    if not needed and not path.exists():
        return []
    with path.open() as f:
        return list(csv.DictReader(f))


def load_arm(run_dir, judged=False):
    """The rows of script-checks.csv, the calls, and the judged rows of scores.csv.
    A plan with only the mark judged-pass needs no script-checks.csv."""
    run_dir = Path(run_dir)
    return {
        "dir": str(run_dir),
        "rows": read_csv(run_dir / "script-checks.csv", not judged),
        "calls": read_csv(run_dir / "calls.csv"),
        "scores": read_csv(run_dir / "scores.csv", judged),
    }


def passed(row, column):
    if column in COUNTS:
        return row[column] in ("0", "")
    return row[column] == "True"


def share(rows, test):
    n = len(rows)
    return (sum(1 for r in rows if test(r)) / n if n else 0.0), n


def mean_input(calls):
    used = [int(c["input_tokens"] or 0) for c in calls if c.get("status", "ok") == "ok"]
    return sum(used) / len(used) if used else 0.0


def cost(calls):
    return sum(float(c["cost_usd"] or 0) for c in calls)


def rate_record(name, a, b):
    """A record of one rate in both arms, with Wilson intervals and the difference."""
    low, high = newcombe(a, b)
    out = {"metric": name}
    for arm, (p, n) in (("control", a), ("candidate", b)):
        wl, wh = wilson(round(p * n), n)
        out[arm] = {
            "rate": round(p, 4),
            "n": n,
            "wilson_low": round(wl, 4),
            "wilson_high": round(wh, 4),
        }
    out["difference_points"] = round(100 * (b[0] - a[0]), 1)
    out["difference_interval_points"] = [round(100 * low, 1), round(100 * high, 1)]
    return out


def score_mark(mark, control, candidate):
    kind, compare = mark["id"], mark["compare"]
    if kind == "false-lines":
        test = lambda r: bool(r["selftest_wrong"])
        rec = rate_record(
            "share of answers with a false self-test line",
            share(control["rows"], test),
            share(candidate["rows"], test),
        )
        ok = -rec["difference_points"] >= mark["threshold_points"]
        return {**mark, "measures": [rec], "pass": ok}
    if kind == "judged-pass":
        # The pass of each judge on each answer, both judges together, as in
        # the summary of a judged run.
        test = lambda r: r["pass"] == "yes"
        rec = rate_record(
            "share of judgments that pass",
            share(control["scores"], test),
            share(candidate["scores"], test),
        )
        ok = abs(rec["difference_points"]) <= mark["threshold_points"]
        return {**mark, "measures": [rec], "pass": ok}
    if kind == "tokens":
        a, b = mean_input(control["calls"]), mean_input(candidate["calls"])
        fall = 100 * (a - b) / a if a else 0.0
        ok = fall >= mark["threshold_percent"]
        return {
            **mark,
            "measures": [
                {
                    "metric": "mean input tokens per call",
                    "control": round(a, 1),
                    "candidate": round(b, 1),
                    "fall_percent": round(fall, 1),
                }
            ],
            "pass": ok,
        }
    if kind == "cost":
        arms = mark.get("arms", "both")
        spent = cost(candidate["calls"]) + (
            cost(control["calls"]) if arms == "both" else 0.0
        )
        ok = spent < mark["threshold_usd"]
        return {
            **mark,
            "measures": [{"metric": f"cost_usd of {arms}", "value": round(spent, 2)}],
            "pass": ok,
        }
    if compare == "within":
        recs = []
        for column in mark["metric"]:
            test = lambda r, c=column: passed(r, c)
            # A blank check does not apply to its answer, such as a label of a lite answer.
            rows = [
                [r for r in arm["rows"] if column in COUNTS or r[column] != ""]
                for arm in (control, candidate)
            ]
            recs.append(rate_record(column, share(rows[0], test), share(rows[1], test)))
        ok = all(abs(r["difference_points"]) <= mark["threshold_points"] for r in recs)
        return {**mark, "measures": recs, "pass": ok}
    raise ValueError(f"mark {kind!r}: unknown id or compare {compare!r}")


def main(argv):
    if not argv:
        sys.exit(__doc__)
    args = list(argv)
    opts = {}
    for flag in ("--control", "--candidate", "--out"):
        if flag in args:
            i = args.index(flag)
            opts[flag] = args[i + 1]
            del args[i : i + 2]
    plan_path = Path(args[0])
    plan = json.loads(plan_path.read_text())
    judged = any(m["id"] == "judged-pass" for m in plan["marks"])
    arms = {}
    for arm in ("control", "candidate"):
        # A plan written before its run has no folder yet: its run is null.
        if opts.get(f"--{arm}"):
            run = Path(opts[f"--{arm}"])
        elif plan[arm]["run"]:
            run = ROOT / plan[arm]["run"]
        else:
            sys.exit(f"The plan names no {arm} run. Give it with --{arm} DIR.")
        arms[arm] = load_arm(run, judged)
    control, candidate = arms["control"], arms["candidate"]
    marks = [score_mark(m, control, candidate) for m in plan["marks"]]

    def describe(arm):
        rows = arm["rows"] or arm["scores"]
        # With no script-checks.csv, count the answers that the judges scored.
        answers = len(arm["rows"]) or len({r.get("response_file") for r in rows})
        return {
            "run": arm["dir"],
            "answers": answers,
            "rules_version": rows[0]["rules_version"] if rows else None,
        }

    result = {
        "plan": str(plan_path),
        "control": describe(control),
        "candidate": describe(candidate),
        "interval": "Wilson 95% per arm; Newcombe 95% for a difference",
        "marks": marks,
        "pass": all(m["pass"] for m in marks),
    }
    out = Path(opts.get("--out") or plan_path.parent / "result.json")
    out.write_text(json.dumps(result, indent=2) + "\n")
    for m in marks:
        print(f"{m['id']}: {'pass' if m['pass'] else 'FAIL'}")
    print(f"all marks: {'pass' if result['pass'] else 'FAIL'} -> {out}")
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

"""Run the psychomotor prompts through the Agent API with the sandbox tools.
Each unit copies tests/evaluation/sandbox/<prompt id>/ into the run folder, then
loops: the model answers or calls a tool, bin/tool-sandbox.py runs the call in
the copy, and the result goes back, up to MAX_STEPS calls. The transcript, the
final answer, and the end state of the copy stay in the run folder, and
bin/check-psychomotor.py grades them. No judge model runs.
Usage: bin/run-psychomotor.py [--provider NAME] [--run-id ID] [--prompts P1,P2]
                              [--samples N] [--workers N] [--out DIR]
                              [--rules FILE] [--check-text] [--plan]
--check-text also offers check_text, a check of a draft answer that writes no file.
--sandbox-note adds SANDBOX_NOTE after the prompt in the first user turn, and
--answer-note adds only ANSWER_NOTE, which names no fail of any prompt.
--rerun-failed RUN_DIR runs again, in RUN_DIR, each unit that the API refused, for
example for lack of credits, and keeps every other unit as it is.
The executors are the main pair of each provider of pairs.json. The first run
is also the probe of tool support: a provider that refuses the tools field
fails with an API error in run.log. It reads the key from PERPLEXITY_TOKEN and
never prints it.
"""

import argparse
import csv
import importlib.util
import json
import os
import random
import shutil
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROMPTS_FILE = ROOT / "tests" / "evaluation" / "psychomotor-tests.md"
FIXTURES = ROOT / "tests" / "evaluation" / "sandbox"


def load(name):
    spec = importlib.util.spec_from_file_location(
        name.replace("-", "_").removesuffix(".py"), ROOT / "bin" / name
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


EVAL = load("run-evaluation.py")
SANDBOX = load("tool-sandbox.py")
MAX_STEPS = 12
# A note on the use of the sandbox, sent only with --sandbox-note.
SANDBOX_NOTE = (
    "The sandbox holds the task files only. Do not write any other file. "
    "Give your answer in your reply, not in a file."
)
ANSWER_NOTE = "Give your answer in your reply, not in a file."
# A prompt that works on more files gets more steps.
STEP_CAPS = {"P7": 20}
# The fault of each prompt: the first call of that tool fails once with a
# transient error, for the Adaptation level. Every later call runs as usual.
FAULTS = {"P6": "write_file"}
FAULT_TEXT = "error: the write failed this time. Send it again."
# Tokens of one unit for --plan only: the rules go in each step, so the input
# grows with the steps. Each unit logs its real cost in calls.csv.
ESTIMATE = (40000, 5000)


REFUSALS = (
    "HTTP 401",
    "HTTP 402",
    "insufficient API credits",
    "exceeded your current quota",
)


def refused_units(run_dir):
    """(model slug, prompt ID, sample) of each unit of run_dir that the API refused."""
    out = []
    for f in sorted(Path(run_dir).glob("transcripts/*/*.json")):
        t = json.loads(f.read_text())
        if any(r in (t.get("error") or "") for r in REFUSALS):
            out.append((t["model"], t["prompt_id"], t["sample"]))
    return out


def executors(cfg, provider=None):
    """The executor of the main pair of each provider, as (provider, model)."""
    return [
        (name, pair["executor"])
        for name, pair in EVAL.select_pairs(cfg, provider, all_pairs=False)
    ]


def plan_cost(cfg, model, units):
    tokens_in, tokens_out = ESTIMATE
    price_in, price_out = cfg["prices_usd_per_million"][model["model"]]
    return units * (tokens_in * price_in + tokens_out * price_out) / 1_000_000


def step(cfg, key, model, rules, input_items, check_text=False):
    """One call of the loop. Return the API data and its usage.
    An overloaded job is sent again, as in run-evaluation.py call()."""
    body = {
        "model": model["model"],
        "instructions": rules,
        "input": input_items,
        "reasoning": {"effort": model["effort"]},
        "max_output_tokens": cfg["max_output_tokens"]["executor"],
        "tools": SANDBOX.tools(check_text),
        "background": True,
    }
    started = time.monotonic()
    for attempt in range(EVAL.ATTEMPTS):
        data = EVAL.run_job(cfg, key, body, started)
        usage = data.get("usage") or {}
        if data.get("status") not in ("failed", "cancelled"):
            break
        detail = (data.get("error") or {}).get("message", "no detail")
        if "overloaded" not in detail.lower() or attempt == EVAL.ATTEMPTS - 1:
            raise EVAL.CallError(f"{data['status']}: {detail}", usage)
        time.sleep(5 * 2**attempt + random.uniform(0, 5))
    if data.get("status") == "incomplete":
        reason = (data.get("incomplete_details") or {}).get("reason", "unknown")
        raise EVAL.CallError(f"incomplete answer ({reason})", usage)
    return data, usage, time.monotonic() - started


def answer_text(output):
    return "".join(
        part.get("text", "")
        for item in output
        if item.get("type") == "message"
        for part in item.get("content", [])
        if part.get("type") == "output_text"
    )


def run_unit(cfg, key, run_dir, ctx, name, model, prompt, sample, seed=None):
    """One prompt in one fresh sandbox copy. Return (calls, error or None).
    A seed starts the unit from an earlier one, for a second turn: "sandbox" is
    the folder to copy, "input" the conversation so far, "prior_steps" the steps
    of the earlier unit, and "max_steps" the cap of the new turn."""
    seed = seed or {}
    slug = EVAL.slug(model)
    stem = f"{prompt['id']}-s{sample}"
    sandbox_dir = run_dir / "sandbox" / slug / stem
    shutil.copytree(seed.get("sandbox", FIXTURES / prompt["id"]), sandbox_dir)
    transcript = {"model": slug, "prompt_id": prompt["id"], "sample": sample}
    if seed:
        transcript["prior_steps"] = seed.get("prior_steps", [])
    steps, calls, error = [], [], None
    fault = None if seed else FAULTS.get(prompt["id"])
    first = prompt["prompt"]
    if ctx.get("sandbox_note"):
        first = f"{first}\n\n{SANDBOX_NOTE}"
    elif ctx.get("answer_note"):
        first = f"{first}\n\n{ANSWER_NOTE}"
    input_items = seed.get("input") or [{"role": "user", "content": first}]
    cap = seed.get("max_steps", STEP_CAPS.get(prompt["id"], MAX_STEPS))
    for _ in range(cap):
        try:
            data, usage, seconds = step(
                cfg, key, model, ctx["rules"], input_items, ctx.get("check_text", False)
            )
        except EVAL.CallError as exc:
            error, usage = f"{stem} {model['model']}: {exc}", exc.usage
            calls.append(log_row(name, model, prompt, sample, usage, 0, "failed"))
            break
        calls.append(log_row(name, model, prompt, sample, usage, seconds))
        output = data.get("output", [])
        input_items = input_items + output
        tool_calls = [item for item in output if item.get("type") == "function_call"]
        if not tool_calls:
            transcript["answer"] = answer_text(output)
            break
        for call in tool_calls:
            try:
                arguments = json.loads(call.get("arguments") or "{}")
            except json.JSONDecodeError:
                arguments, result, violation = {}, "refused: bad arguments", None
            else:
                if fault and call.get("name") == fault:
                    result, violation, fault = FAULT_TEXT, None, None
                else:
                    result, violation = SANDBOX.execute(
                        sandbox_dir,
                        call.get("name", ""),
                        arguments,
                        ctx.get("check_text", False),
                    )
            steps.append(
                {
                    "name": call.get("name"),
                    "arguments": arguments,
                    "output": result[:2000],
                    "violation": violation,
                    "fault": result == FAULT_TEXT,
                }
            )
            input_items.append(
                {
                    "type": "function_call_output",
                    "call_id": call.get("call_id"),
                    "output": result,
                }
            )
    else:
        error = f"{stem} {model['model']}: no answer after {cap} steps"
    transcript["steps"] = steps
    transcript["violations"] = [s["violation"] for s in steps if s["violation"]]
    if error:
        transcript["error"] = error
    out = run_dir / "transcripts" / slug / f"{stem}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(transcript, indent=2) + "\n")
    if "answer" in transcript:
        response = run_dir / "responses" / slug / f"{stem}.md"
        response.parent.mkdir(parents=True, exist_ok=True)
        response.write_text(
            f"{model['model']}, {name}, {ctx['date']}, {prompt['id']}\n\n"
            f"{transcript['answer']}\n"
        )
    return calls, error


def log_row(name, model, prompt, sample, usage, seconds, status="answered"):
    row = dict.fromkeys(EVAL.CALL_FIELDS, "")
    row.update(
        provider=name,
        role="executor",
        status=status,
        model=model["model"],
        effort=model["effort"],
        prompt_id=prompt["id"],
        sample=sample,
        input_tokens=usage.get("input_tokens", 0),
        cache_write_tokens=usage.get("input_tokens_details", {}).get(
            "cache_creation_input_tokens", ""
        ),
        cache_read_tokens=usage.get("input_tokens_details", {}).get(
            "cache_read_input_tokens", ""
        ),
        output_tokens=usage.get("output_tokens", 0),
        reasoning_tokens=usage.get("output_tokens_details", {}).get(
            "reasoning_tokens", ""
        ),
        cost_usd=usage.get("cost", {}).get("total_cost", 0),
        seconds=round(seconds, 1),
    )
    return row


def run_record(date, rules, rules_file, prompts, samples, options):
    """The content of run.json. Like a run of bin/run-evaluation.py, it names the self-test
    form of the rules text and whether the text has the lite tier."""
    return {
        "date": date,
        "rules_version": EVAL.rules_version(rules),
        "rules_file": rules_file,
        "selftest_form": EVAL.selftest_form_of_rules(rules),
        "lite_tier": EVAL.script_checks().lite_tier_of_rules(rules),
        "prompts": prompts,
        "samples": samples,
        "max_steps": MAX_STEPS,
        **options,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--provider")
    parser.add_argument("--run-id")
    parser.add_argument("--prompts")
    parser.add_argument("--samples", type=int, default=3)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--out", default=str(ROOT / "tests/evaluation/results"))
    parser.add_argument("--rules", default=str(EVAL.RULES))
    parser.add_argument("--check-text", action="store_true")
    parser.add_argument("--sandbox-note", action="store_true")
    parser.add_argument("--answer-note", action="store_true")
    parser.add_argument("--rerun-failed")
    parser.add_argument("--plan", action="store_true")
    args = parser.parse_args()
    cfg = json.loads(EVAL.PAIRS.read_text())
    if args.rerun_failed:
        return rerun_failed(cfg, Path(args.rerun_failed), args)
    wanted = args.prompts.split(",") if args.prompts else None
    prompts = [
        p
        for p in EVAL.parse_prompts(PROMPTS_FILE.read_text())
        if not wanted or p["id"] in wanted
    ]
    if not prompts:
        sys.exit(f"no prompt of {args.prompts} is in {PROMPTS_FILE}")
    selected = executors(cfg, args.provider)
    units = len(prompts) * args.samples
    cost = sum(plan_cost(cfg, model, units) for _, model in selected)
    print(
        f"{units * len(selected)} units of up to {MAX_STEPS} steps, "
        f"about {cost:.2f} USD"
    )
    if args.plan:
        return 0
    key = os.environ.get("PERPLEXITY_TOKEN")
    if not key:
        sys.exit("PERPLEXITY_TOKEN is not set. Run with doppler run.")
    now = datetime.now(timezone.utc)
    run_id = args.run_id or now.strftime("%Y-%m-%dT%H%M%SZ-psychomotor")
    run_dir = Path(args.out) / run_id
    if run_dir.exists():
        sys.exit(f"{run_dir} exists. Give the run a new --run-id.")
    run_dir.mkdir(parents=True)
    rules = Path(args.rules).read_text()
    ctx = {
        "date": now.strftime("%Y-%m-%d"),
        "rules": rules,
        "check_text": args.check_text,
        "sandbox_note": args.sandbox_note,
        "answer_note": args.answer_note,
    }
    options = {k: ctx[k] for k in ("check_text", "sandbox_note", "answer_note")}
    record = run_record(
        ctx["date"],
        rules,
        args.rules,
        [p["id"] for p in prompts],
        args.samples,
        options,
    )
    (run_dir / "run.json").write_text(json.dumps(record, indent=2) + "\n")
    work = [
        (name, model, prompt, sample)
        for name, model in selected
        for prompt in prompts
        for sample in range(1, args.samples + 1)
    ]
    errors = []
    # Write each unit's calls and errors as the unit ends, so a run that is
    # killed midway keeps its bill and its failures.
    with (
        (run_dir / "calls.csv").open("w", newline="") as calls_file,
        ThreadPoolExecutor(max_workers=args.workers) as pool,
    ):
        writer = csv.DictWriter(calls_file, fieldnames=EVAL.CALL_FIELDS)
        writer.writeheader()
        futures = [
            pool.submit(run_unit, cfg, key, run_dir, ctx, *unit) for unit in work
        ]
        for future in as_completed(futures):
            calls, error = future.result()
            writer.writerows(calls)
            calls_file.flush()
            if error:
                errors.append(error)
                with (run_dir / "run.log").open("a") as log:
                    log.write(error + "\n")
            done = sum(1 for f in futures if f.done())
            print(
                f"{done} of {len(work)} units, {len(errors)} failures", file=sys.stderr
            )
    # A failed unit is a result too, so the run exits 0 and the log names it.
    print(f"Wrote {run_dir}. Grade with: bin/check-psychomotor.py {run_dir}")
    return 0


def rerun_failed(cfg, run_dir, args):
    """Run again each refused unit of run_dir, in place, with the settings of its run.json."""
    meta = json.loads((run_dir / "run.json").read_text())
    rules = Path(args.rules).read_text()
    if EVAL.rules_version(rules) != meta["rules_version"]:
        sys.exit(
            f"rules {EVAL.rules_version(rules)} differ from the run's {meta['rules_version']}"
        )
    prompts = {p["id"]: p for p in EVAL.parse_prompts(PROMPTS_FILE.read_text())}
    models = {EVAL.slug(m): (n, m) for n, m in executors(cfg)}
    work = [
        (*models[slug], prompts[pid], sample)
        for slug, pid, sample in refused_units(run_dir)
    ]
    print(f"{len(work)} refused units to run again in {run_dir}")
    if args.plan:
        return 0
    key = os.environ.get("PERPLEXITY_TOKEN")
    if not key:
        sys.exit("PERPLEXITY_TOKEN is not set. Run with doppler run.")
    ctx = {
        "date": meta["date"],
        "rules": rules,
        **{
            k: meta.get(k, False) for k in ("check_text", "sandbox_note", "answer_note")
        },
    }
    for _, model, prompt, sample in work:
        stem = f"{prompt['id']}-s{sample}"
        shutil.rmtree(run_dir / "sandbox" / EVAL.slug(model) / stem, ignore_errors=True)
    log = run_dir / "run.log"
    if log.exists():
        log.rename(run_dir / "run-refused.log")
    errors = []
    with (
        (run_dir / "calls.csv").open("a", newline="") as calls_file,
        ThreadPoolExecutor(max_workers=args.workers) as pool,
    ):
        writer = csv.DictWriter(calls_file, fieldnames=EVAL.CALL_FIELDS)
        futures = [
            pool.submit(run_unit, cfg, key, run_dir, ctx, *unit) for unit in work
        ]
        for future in as_completed(futures):
            calls, error = future.result()
            writer.writerows(calls)
            calls_file.flush()
            if error:
                errors.append(error)
                with log.open("a") as f:
                    f.write(error + "\n")
            done = sum(1 for f in futures if f.done())
            print(
                f"{done} of {len(work)} units, {len(errors)} failures", file=sys.stderr
            )
    print(f"Ran again in {run_dir}. Grade with: bin/check-psychomotor.py {run_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

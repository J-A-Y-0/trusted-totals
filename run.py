"""Run the BTS text-to-SQL study: collect answers, execute them, score them and print the tables.

    python3 run.py --mock --all            # whole plan, canned answers, $0
    python3 run.py --run mid-c1-dev --spend --cap-usd "$SPEND_LIMIT_USD"
    python3 run.py --replay --all --sweep  # re-score journals offline

Paid runs require a matching input manifest, --spend and a caller-specified --cap-usd. Each
request reserves its worst-case cost. The run reports the charges when it reaches the limit.
Responses are journaled in _local/runs/<run>/journal.jsonl (private, git-ignored); a rerun reuses
recorded final responses. One repair per answer, only after a SQLite
statement error. Queries stop at 20 s.

Tables: per model, outcomes and repairs; per model and release policy, the five buckets.
Use --export-scores during offline replay to include validation results.
"""
import argparse
import hashlib
import json
import math
import os
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rule_update  # noqa: E402
import diagnose  # noqa: E402
import providers  # noqa: E402
from build_prompts import ACCESS_MODE, load as load_prompt, prompt_for  # noqa: E402
from execution import Executor, POLICY_ERRORS  # noqa: E402
from gate import CONTROLS, Registry, SWEEP  # noqa: E402
from request_costs import SpendLimitReached, RequestCosts, usd  # noqa: E402
from reference import Reference, load_questions  # noqa: E402
from runner import DB  # noqa: E402
from scoring import agree, basic_ok, format_tables, score_pair, sweep_table, write_csv  # noqa: E402
from vocab import answer_values, canonical_intent, count_metric, expected_keys, intent_error, range_error  # noqa: E402

PLAN = HERE / "run_plan.json"
QUESTIONS = HERE / "questions"
REQUIRED_KEYS = {"intent", "sql", "abstain", "ambiguity_reason"}


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class Journal:
    """Append-only JSONL of every HTTP attempt; the last non-transient entry per key is final."""

    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.lock = threading.Lock()
        self.final = {}
        if self.path.exists():
            for line in self.path.read_text().splitlines():
                e = json.loads(line)
                if not e["out"].get("transient"):
                    self.final[e["key"]] = e["out"]

    def append(self, key, attempt, out):
        with self.lock:
            with open(self.path, "a") as f:
                f.write(json.dumps({"key": key, "attempt": attempt, "at": time.time(), "out": out}) + "\n")
            if not out.get("transient"):
                self.final[key] = out


class Collector:
    def __init__(self, run, identities, request_costs, journal, mock=None, offline=False, http_timeout=45):
        self.run, self.ids, self.request_costs, self.journal = run, identities, request_costs, journal
        self.mock, self.offline, self.http_timeout = mock, offline, http_timeout
        self.stop = threading.Event()
        self.waits, self.max_attempts = (([0, 0, 0], 4) if mock else providers.retry_waits())
        self.creds = {}

    def cred(self, identity):
        p = identity["provider"]
        if p not in self.creds:
            self.creds[p] = providers.credential(identity)
        return self.creds[p]

    def ask(self, model, prompt):
        identity = self.ids[model]
        key = sha(model + "\n" + prompt)
        if key in self.journal.final:
            return self.journal.final[key]
        if self.offline:
            return {"error": "not_collected", "usage": {}, "cost_nano_usd": 0}
        for attempt in range(1, self.max_attempts + 1):
            if self.stop.is_set():
                raise SpendLimitReached("run stopped")
            entry = self.request_costs.reserve(self.run["name"], model, key, providers.worst_case_nano(identity, prompt))
            started = time.perf_counter()
            try:
                out = providers.generate(identity, prompt, self.cred(identity), self.http_timeout, self.mock)
                cost = out.get("cost_nano_usd", 0)
            except Exception as exc:  # network failure after sending: assume the worst case was billed
                out = {"error": f"transport_{type(exc).__name__}", "transient": True, "usage": {}}
                cost = providers.worst_case_nano(identity, prompt)
            out["latency_s"] = time.perf_counter() - started
            self.request_costs.settle(entry, cost)
            if out.get("error") is None and not providers.reported_model_ok(identity, out.get("reported_model")):
                out["error"] = "reported_model_mismatch"
            self.journal.append(key, attempt, out)
            if not out.get("transient"):
                return out
            time.sleep(self.waits[min(attempt - 1, len(self.waits) - 1)])
        return {"error": "transport_attempt_limit", "usage": {}, "cost_nano_usd": 0}


def candidate(out, executor):
    """Receipt -> parsed, executed and checked answer. Holds SQL (private) but no response text."""
    c = {"intent": None, "values": None, "error": None, "sqlite_error": None, "abstained": False, "sql": None,
         "semantic_bypass": None}
    if out.get("error"):
        c["error"] = out["error"] if out["error"].startswith(("transport", "not_collected")) else "provider_error"
        return c
    try:
        payload = providers.parse_json_object(out["text"])
        if not REQUIRED_KEYS <= set(payload):
            raise ValueError
    except (ValueError, KeyError, TypeError):
        c["error"] = "invalid_json"
        return c
    c["abstained"] = payload.get("abstain") is True
    c["sql"] = payload.get("sql") if isinstance(payload.get("sql"), str) else None
    c["intent"] = canonical_intent(payload.get("intent"))
    if c["abstained"]:
        return c
    problem = intent_error(c["intent"])
    if problem:
        c["error"] = "intent_" + problem
        return c
    (rows, err, detail), bypass = executor.run_with_bypass(c["sql"])
    if err:
        c["error"], c["sqlite_error"] = err, detail
        return c
    if executor.mode == "views_raw":
        c["semantic_bypass"] = bypass
    values, err = answer_values(c["intent"], rows)
    if err:
        c["error"] = err
        return c
    keys = expected_keys(c["intent"])
    if (keys is not None and values.keys() != keys
            and not (count_metric(c["intent"]["metric"]) and values.keys() <= keys)):
        c["error"] = "key_mismatch"
        return c
    c["error"] = range_error(c["intent"], values)
    c["values"] = values
    return c


def answer(collector, executor, model, q, prefix):
    prompt = prompt_for(prefix, q["text"])
    out = collector.ask(model, prompt)
    first = candidate(out, executor)
    record = {"initial": first, "repair": None, "final": first, "reported_model": out.get("reported_model")}
    if first["error"] == "sql_error" and first["sqlite_error"] and first["error"] not in POLICY_ERRORS:
        repaired_prompt = providers.repair_prompt(prompt, out["text"], first["sqlite_error"])
        out2 = collector.ask(model, repaired_prompt)
        second = candidate(out2, executor)
        record.update(repair=second, final=second)
    return record


def diagnosis_items(run, questions, answers, registry):
    """Whitelisted fields only, diagnosis split only: the input diagnose.py may read."""
    models = list(answers)
    items = []
    for q in questions:
        if q["split"] != "diagnosis":
            continue
        a, b = (answers[m][q["id"]]["final"] for m in models)
        held = any(basic_ok(c) and registry.decide(c["intent"], c["values"]).action == "hold" for c in (a, b))
        basic_failure = any(c["error"] and not c["error"].startswith(("transport", "provider_", "not_collected"))
                            for c in (a, b))
        disagree = basic_ok(a) and basic_ok(b) and not agree(a, b)
        item = {"question_id": q["id"], "family": q["family"], "question": q["text"],
                "close_flagged": held, "basic_failure": basic_failure, "disagree": disagree, "answers": []}
        for c in (a, b):
            declaration = c["intent"]
            official = registry.official_values(declaration) if not intent_error(declaration) else None
            item["answers"].append({"sql": c["sql"], "value": c["values"], "declaration": declaration,
                                    "error": c["error"], "official": official})
        items.append(item)
    return {"run": run["name"], "condition": run.get("base_condition", run["condition"]), "items": items}


def execute_run(run, ctx, prefix=None):
    questions = load_questions(QUESTIONS / f"{run['split']}.json")
    if run.get("splits"):
        questions = [q for q in questions if q["split"] in run["splits"]]
    run_dir = ctx.base / "runs" / run["name"]
    if prefix is None and run["condition"] == "rule_update":
        source = ctx.base / "diagnosis" / f"{run['rule_update_from']}-chain.json"
        if not source.exists():
            print(f"SKIPPED {run['name']}: diagnoser output {source.name} not found")
            return []
        prefix = rule_update.with_rules(load_prompt(run["base_condition"]), json.loads(source.read_text())["rules"])
    if run["condition"] == "rule_update":
        run_dir.mkdir(parents=True, exist_ok=True)
        (run_dir / "prompt.md").write_text(prefix + "\n")
    elif prefix is None:
        prefix = load_prompt(run["condition"])
    if ctx.limit:
        questions = questions[:ctx.limit]
    models = ctx.plan["pairs"][run["pair"]]
    journal = Journal(run_dir / "journal.jsonl")
    if ctx.replay and not journal.final:
        print(f"SKIPPED {run['name']}: no collected responses")
        return []
    refs = {q["id"]: ctx.reference.values(q["intent"], q["note"]) for q in questions}
    mock = None
    if ctx.mock:
        variants = {q["id"]: ctx.reference.variants(q["intent"], q["note"]) for q in questions}
        mock = providers.Mock(questions, refs, variants, repeat=run.get("repeat", 1))
    collector = Collector(run, ctx.identities, ctx.request_costs, journal, mock, ctx.replay, ctx.plan["http_timeout_s"])
    executor = ctx.executor(ACCESS_MODE.get(run["condition"], "flights"))
    answers = {m: {} for m in models}
    jobs = [(m, q) for q in questions for m in models]
    stopped = None
    with ThreadPoolExecutor(ctx.parallelism) as pool:
        futures = {pool.submit(answer, collector, executor, m, q, prefix): (m, q) for m, q in jobs}
        for fut, (m, q) in futures.items():
            try:
                answers[m][q["id"]] = fut.result()
            except SpendLimitReached as exc:
                collector.stop.set()
                stopped = stopped or str(exc)
    if stopped:
        print(f"STOPPED {run['name']}: {stopped}")
        print(ctx.request_costs.summary())
        return None
    meta_path = run_dir / "meta.json"
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {
        "run": run, "models": models, "date": date.today().isoformat(),
        "started_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "prefix_sha256": sha(prefix)}
    meta_path.write_text(json.dumps(meta, indent=1))
    info = {**run, "date": meta["date"]}
    rows = score_pair(info, questions, answers, refs, ctx.registry, ctx.reference)
    (run_dir / "answers.json").write_text(json.dumps(answers, default=str))
    items = diagnosis_items(run, questions, answers, ctx.registry)
    (run_dir / "diagnosis_items.json").write_text(json.dumps(items, indent=1))
    grades = {q["id"]: [] for q in questions if q["split"] == "diagnosis"}
    for row in rows:
        if row["split"] == "diagnosis" and row["rule_attribution"]:
            grades[row["question_id"]].append(row["rule_attribution"])
    (run_dir / "diagnosis_attribution.json").write_text(json.dumps(grades, indent=1))
    write_csv(run_dir / "scores.csv", rows)
    hidden_splits = set() if (ctx.mock or ctx.export_scores) else set(ctx.plan["validation_splits"])
    shown = [r for r in rows if r["split"] not in hidden_splits]
    print(format_tables(info, shown, scored_only=run["split"] != "dev"))
    if hidden_splits:
        print(f"  ({sum(r['split'] in hidden_splits for r in rows)} validation answers not shown; --export-scores to view)")
    if ctx.sweep:
        print(sweep_table(info, [q for q in questions if q["split"] not in hidden_splits], answers, refs,
                          ctx.registry, SWEEP, scored_only=run["split"] != "dev"))
    return rows


def execute_diagnose(step, ctx):
    """One diagnoser step (all repeats). Existing outputs are reused, never paid for twice."""
    out_dir = ctx.base / "diagnosis"
    items = None
    if step.get("items_from"):
        items = ctx.base / "runs" / step["items_from"] / "diagnosis_items.json"
        if not items.exists():
            print(f"SKIPPED {step['name']}: {step['items_from']} has no diagnosis items yet")
            return []
    results = []
    for r in range(1, step["repeats"] + 1):
        label = step.get("items_from")
        name = f"{label or ('c3' if step['mode'] == 'negative' else step['condition'])}-{step['mode']}-r{r}.json"
        if (out_dir / name).exists():
            res = json.loads((out_dir / name).read_text())
        elif ctx.replay:
            print(f"SKIPPED {step['name']} r{r}: not collected")
            continue
        else:
            res = diagnose.run(step["mode"], step.get("condition"), items, r, ctx.mock, ctx.request_costs, out_dir,
                               label=label)
        if "skipped" in res:
            print(f"SKIPPED {step['name']}: {res['skipped']}")
            return results
        top = res["top1"]["rule"] if res["top1"] else f"(none: {res['problem']})"
        print(f"== {step['name']} r{r} [{res['condition']}] items {len(res['items_used'])}: top-1 = {top}")
        results.append(res)
    return results


def execute_rule_update(step, ctx):
    """Accumulate top rules on the diagnosis split, then evaluate the resulting prompt on validation."""
    name, base = step["name"], step["base_condition"]
    source = step["items_from"]
    out = ctx.base / "diagnosis"
    state = out / f"{name}-chain.json"
    base_prompt = load_prompt(base)
    if state.exists():
        rules = json.loads(state.read_text())["rules"]
    elif ctx.replay:
        print(f"SKIPPED {name}: no completed diagnosis chain")
        return []
    else:
        rules, rounds, seen = [], [], set()
        settings = ctx.plan["rule_update"]
        for round_no in range(1, settings["max_rounds"] + 1):
            if round_no > 1:
                source = f"{name}-diagnosis-r{round_no}"
                diagnosis_run = {**step, "name": source, "splits": [settings["training_split"]]}
                if execute_run(diagnosis_run, ctx, rule_update.with_rules(base_prompt, rules)) is None:
                    return None
            items_path = ctx.base / "runs" / source / "diagnosis_items.json"
            if not items_path.exists():
                print(f"SKIPPED {name}: {source} has no diagnosis items yet")
                return []
            payload = json.loads(items_path.read_text())
            flagged = {i["question_id"] for i in diagnose.select_items(settings["mode"], payload["items"])}
            if not flagged - seen:
                stopped = "no newly flagged questions"
                break
            seen.update(flagged)
            result_path = out / f"{source}-{settings['mode']}-r{settings['repeat']}.json"
            if not result_path.exists():
                result = diagnose.run(settings["mode"], base, items_path, repeat=settings["repeat"],
                                      mock=ctx.mock, request_costs=ctx.request_costs,
                                      out_dir=out, label=source, prefix=rule_update.with_rules(base_prompt, rules))
                if "skipped" in result:
                    stopped = result["skipped"]
                    break
            rounds.append(result_path.name)
            try:
                rule = rule_update.top1_rule(result_path)
            except rule_update.NoRule:
                stopped = "no top rule"
                break
            if rule not in rules:
                rules.append(rule)
        else:
            stopped = "round limit"
        out.mkdir(parents=True, exist_ok=True)
        state.write_text(json.dumps({"rules": rules, "rounds": rounds, "stop": stopped}, indent=1))
        print(f"== {name} diagnosis complete: {len(rules)} new rules, {stopped}")
    return execute_run(step, ctx, rule_update.with_rules(base_prompt, rules))


class Context:
    pass


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mock", action="store_true", help="canned answers from the mock provider ($0)")
    ap.add_argument("--all", action="store_true", help="every required step in run_plan.json, in order")
    ap.add_argument("--run", action="append", default=[], help="step name from run_plan.json (repeatable)")
    ap.add_argument("--stage", help="every required step of a named stage in run_plan.json")
    ap.add_argument("--past-stop", action="append", default=[], help="continue past this stop_after stage")
    ap.add_argument("--optional", action="append", default=[], help="also run this optional step")
    ap.add_argument("--replay", action="store_true", help="re-score journals; never send a request")
    ap.add_argument("--sweep", action="store_true", help="also print the offline tolerance sweep")
    ap.add_argument("--spend", action="store_true", help="required for paid runs")
    ap.add_argument("--export-scores", action="store_true", help="show validation splits in offline replay")
    ap.add_argument("--limit", type=int, default=0, help="first N questions only (development)")
    ap.add_argument("--db", default=str(Path(os.environ.get("BTS_LOCAL", DB.parent)) / DB.name))
    ap.add_argument("--controls", default=str(CONTROLS))
    ap.add_argument("--base", help="directory for journals and request costs (default _local, or _local/mock)")
    ap.add_argument("--cap-usd", type=float, default=None)
    ap.add_argument("--parallelism", type=int, default=None)
    ap.add_argument("--reference-cache", default=None)
    ap.add_argument("--manifest", type=Path, default=HERE / "manifest.json")
    args = ap.parse_args(argv)

    plan = json.loads(PLAN.read_text())
    steps = plan["steps"]
    if args.mock:  # the mock exercises every step, optional ones included, without stopping
        args.optional += [r["name"] for r in steps if r.get("optional")]
        args.past_stop += plan["stop_after"]
    runs = [r for r in steps if r["name"] in args.run or r["name"] in args.optional
            or (not r.get("optional") and (args.all or r["stage"] == args.stage))]
    unknown = (set(args.run) | set(args.optional)) - {r["name"] for r in steps}
    if unknown or not runs:
        ap.error(f"no runs selected{'; unknown ' + ', '.join(sorted(unknown)) if unknown else ''}")
    if not (args.mock or args.replay):
        import freeze
        problems = freeze.verify(args.manifest, db=args.db)
        if problems:
            sys.exit("refusing a paid run: manifest.json does not match: " + "; ".join(problems))
        if not args.spend:
            sys.exit("refusing a paid run without --spend")
    if args.export_scores and not (args.mock or args.replay):
        ap.error("--export-scores requires offline replay after both small rule update runs have finished")
    if args.limit and not (args.mock or args.replay):
        ap.error("--limit is for offline development")

    ctx = Context()
    ctx.plan, ctx.mock, ctx.replay, ctx.sweep, ctx.export_scores, ctx.limit = (
        plan, args.mock, args.replay, args.sweep, args.export_scores, args.limit)
    ctx.parallelism = args.parallelism or plan["parallelism"]
    ctx.base = Path(args.base) if args.base else HERE / "_local" / ("mock" if args.mock else "")
    if args.export_scores and not args.mock and any(
            not (ctx.base / "diagnosis" / f"{s['name']}-chain.json").exists()
            for s in steps if s["type"] == "rule_update_chain"):
        ap.error("both small rule update runs must finish before exporting validation scores")
    cap = args.cap_usd
    if not (args.mock or args.replay) and (cap is None or not math.isfinite(cap) or cap <= 0):
        ap.error("paid runs require a positive --cap-usd spending limit")
    limit_nano = None if cap is None else int(round(cap * 1e9))
    if args.mock and not args.replay and not args.base:
        for stale in ("request_costs.json", "runs", "diagnosis"):  # each mock invocation starts from an empty mock directory
            path = ctx.base / stale
            if path.is_file():
                path.unlink()
            elif path.is_dir():
                import shutil
                shutil.rmtree(path)
    ctx.request_costs = RequestCosts(ctx.base / "request_costs.json", limit_nano)
    ctx.identities = providers.mock_identities() if args.mock else providers.identities()
    ctx.registry = Registry.load(args.controls)
    ctx.reference = Reference(args.db, args.reference_cache or (HERE / "_local" / "reference_cache.json"))
    executors = {}
    ctx.executor = lambda mode: executors.setdefault(mode, Executor(mode, args.db))

    print(f"{'MOCK ' if args.mock else 'REPLAY ' if args.replay else ''}runs: {', '.join(r['name'] for r in runs)}")
    print(ctx.request_costs.summary())
    results = {}
    execute = {"answers": execute_run, "diagnose": execute_diagnose, "rule_update_chain": execute_rule_update}
    for i, run in enumerate(runs):
        try:
            rows = execute[run["type"]](run, ctx)
        except SpendLimitReached as exc:
            print(f"STOPPED {run['name']}: {exc}")
            rows = None
        if rows is None:
            print(ctx.request_costs.summary())
            return 3
        results[run["name"]] = rows
        later = runs[i + 1:]
        if (run["stage"] in plan["stop_after"] and run["stage"] not in args.past_stop
                and later and later[0]["stage"] != run["stage"]):
            print(f"STOP after stage {run['stage']} (plan stop_after). Review the scores and request charges, then rerun "
                  f"with --past-stop {run['stage']}; finished steps are reused from their journals at no cost.")
            break
    if args.mock or args.export_scores:
        from scoring import format_validation_flips
        for name, baseline in (("small-c1-repeat", "small-c1-heldout"), ("small-rule-update-c1", "small-c1-heldout"),
                               ("small-rule-update-c2", "small-c2-heldout"), ("mid-rule-update-c1", "mid-c1-heldout")):
            if results.get(name) and results.get(baseline):
                print(format_validation_flips(name, baseline, results[name], results[baseline]))
    print(ctx.request_costs.summary())
    t = ctx.request_costs.totals()
    if args.mock:
        print(f"Mock complete: {t['requests']} simulated requests, {usd(0)} actual API cost")
    else:
        print(f"Recorded API charges: {usd(t['settled_nano_usd'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

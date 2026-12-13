"""Automatic diagnoser: ask Claude Sonnet 5.5 for candidate documentation rules, take the top one.

    python3 diagnose.py --mode reconcile --run small-c1-heldout --spend
    python3 diagnose.py --mode static --condition c1 --mock

Modes (diagnosis split only, sampled across families, at most 20 items):
  reconcile  answers the reconciliation gate held, with the official published value
  ablate     the same answers, without the official value
  disagree   answers on which the pair's two models disagree, without official values
  static     documentation and basic-check failures
  negative   C3 documentation and basic-check failures
All modes use the same basic-check failures where available.

What the diagnoser sees, and nothing else: the documentation section of the condition's prompt
(prompts/<condition>.md from "# Database" on), and for each item the question, both models' SQL,
both models' values and, in reconcile mode only, the official value. diagnose.py reads only the
prompt file and the run's diagnosis_items.json (written by run.py with whitelisted fields). It
never opens reference.py, controls.json, results/, questions/ or docs/; a test checks this
with an audit hook. The prompt is neutral: it does not say that a rule is missing, and it allows
"insufficient evidence". The script, not a person, takes candidate 1 as the top-1 rule.
"""
import argparse
import hashlib
import json
import math
import sys
import time
from collections import defaultdict, deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from request_costs import SpendLimitReached, RequestCosts  # noqa: E402

MODES = ("reconcile", "ablate", "disagree", "static", "negative")
MAX_ITEMS = 20
MAX_INPUT_TOKENS = 16_000
PROMPTS = HERE / "prompts"
LOCAL = HERE / "_local"

INSTRUCTIONS = """You are reviewing the documentation of a flight on-time database that an analytics assistant uses to answer managers' questions with SQL.

{material}

Based only on the material above: does it support one or more specific rules for computing figures from this data, beyond what the documentation already states clearly? If it does, list up to three candidate rules, ranked from best to least supported by the evidence. Write each rule as one sentence, and give for each one check (a query or a comparison) that would confirm or refute it. If the evidence is not sufficient to propose a rule, set "insufficient_evidence" to true and return an empty list.

Return one JSON object: {{"insufficient_evidence": false, "candidates": [{{"rule": "...", "check": "..."}}]}}"""

ITEM_INTRO = ("Below are questions and the recorded attempts to answer them. "
              "Each declaration describes what that model says its query measures.")


def diagnosis_schema():
    string = {"type": "string"}
    cand = {"type": "object", "properties": {"rule": string, "check": string}, "required": ["rule", "check"],
            "additionalProperties": False}
    return {"type": "object", "properties": {"insufficient_evidence": {"type": "boolean"},
                                             "candidates": {"type": "array", "items": cand}},
            "required": ["insufficient_evidence", "candidates"], "additionalProperties": False}


def documentation(condition, prefix=None):
    text = prefix if prefix is not None else (PROMPTS / f"{condition}.md").read_text()
    start = text.index("# Database")
    return text[start:].rstrip("\n")


# Estimated Claude token count from o200k, using a conservative factor of 1.9.
CLAUDE_PER_O200K = 1.9


def count_tokens(text, use_tokenizer=True):
    """Conservative offline estimate of Claude input tokens (the cap is in Claude tokens)."""
    if use_tokenizer:
        try:
            import tiktoken
            return int(len(tiktoken.get_encoding("o200k_base").encode(text)) * CLAUDE_PER_O200K) + 1
        except Exception:
            pass
    return len(text.encode()) * 10 // 26 + 1


def select_items(mode, items):
    signal = {"reconcile": "close_flagged", "ablate": "close_flagged", "disagree": "disagree"}.get(mode)
    ordered = sorted(items, key=lambda i: i["question_id"])
    failures = [i for i in ordered if i["basic_failure"]]
    others = [i for i in ordered if not i["basic_failure"] and i.get(signal, False)]
    return (stratify(failures) + stratify(others))[:MAX_ITEMS]


def stratify(items):
    families = defaultdict(deque)
    for item in items:
        families[item["family"]].append(item)
    out = []
    while families:
        for family in list(families):
            out.append(families[family].popleft())
            if not families[family]:
                del families[family]
    return out


def fmt_values(v):
    if v is None:
        return "no result"
    if v.keys() == {"total"}:
        return str(v["total"])
    return ", ".join(f"{k}: {x}" for k, x in sorted(v.items()))


def render_item(n, item, with_official):
    lines = [f"### Question {n}", item["question"]]
    for model, answer in zip(("A", "B"), item["answers"], strict=True):
        declaration = json.dumps(answer["declaration"], ensure_ascii=False)
        lines += ["", f"Model {model} declaration: {declaration}", f"Model {model} SQL:", "```sql",
                  answer["sql"] or "", "```", f"Model {model} result: {fmt_values(answer['value'])}"]
        if answer["error"]:
            lines.append(f"Basic check: {answer['error']}")
        if with_official and answer["official"] is not None:
            lines.append("Official published value for this declared metric, scope and period: "
                         + fmt_values(answer["official"]))
    return "\n".join(lines)


def build_pack(mode, condition, items_payload=None, max_tokens=MAX_INPUT_TOKENS, prefix=None, use_tokenizer=True):
    """-> {"mode", "condition", "prompt", "items_used", "items_dropped", "input_tokens"}."""
    if mode not in MODES:
        raise ValueError(mode)
    if mode == "negative":
        condition = "c3"
    docs = "## Documentation the assistant was given\n\n" + documentation(condition, prefix)
    items = select_items(mode, (items_payload or {}).get("items", []))
    if mode in ("reconcile", "ablate", "disagree") and not items:
        return None
    with_official = mode == "reconcile"
    def render(official):
        blocks = [render_item(n, i, official) for n, i in enumerate(items, 1)]
        material = docs + ("\n\n## Answers\n\n" + ITEM_INTRO + "\n\n" + "\n\n".join(blocks) if blocks else "")
        return INSTRUCTIONS.format(material=material)

    dropped = 0
    while True:
        prompt = render(with_official)
        tokens = count_tokens(prompt, use_tokenizer)
        # Ablate uses the exact same questions as reconcile, including when official values affect the cap.
        fit = count_tokens(render(True), use_tokenizer) if mode == "ablate" and items else tokens
        if max(tokens, fit) <= max_tokens or not items:
            break
        items = items[:-1]
        dropped += 1
    if tokens > max_tokens:
        raise ValueError(f"diagnosis prompt is {tokens} tokens even without items (cap {max_tokens})")
    if not items and mode in ("reconcile", "ablate", "disagree"):
        return None
    return {"mode": mode, "condition": condition, "prompt": prompt, "items_used": [i["question_id"] for i in items],
            "items_dropped": dropped, "input_tokens": tokens,
            "pack_sha256": hashlib.sha256(prompt.encode()).hexdigest()}


def mock_response(pack):
    if pack["mode"] in ("static", "negative"):
        body = {"insufficient_evidence": True, "candidates": []}
    else:
        body = {"insufficient_evidence": False, "candidates": [
            {"rule": "Mock candidate one.", "check": "Mock check one."},
            {"rule": "Mock candidate two.", "check": "Mock check two."}]}
    text = json.dumps(body)
    return {"text": text, "stop_reason": "end_turn", "reported_model": "claude-sonnet-5-5", "error": None,
            "usage": {"input_tokens": pack["input_tokens"], "output_tokens_including_thinking": len(text) // 4},
            "cost_nano_usd": pack["input_tokens"] * 2000 + len(text) // 4 * 10000}


def top1(response):
    """The script's automatic pick: candidate 1, or None when the model reports insufficient evidence."""
    try:
        body = json.loads(response["text"])
    except (ValueError, TypeError, KeyError):
        return None, [], "invalid_json"
    if not isinstance(body, dict) or not isinstance(body.get("candidates"), list):
        return None, [], "invalid_json"
    cands = [c for c in body["candidates"] if isinstance(c, dict) and
             isinstance(c.get("rule"), str) and c["rule"].strip()][:3]
    if body.get("insufficient_evidence") is True or not cands:
        return None, cands, "insufficient_evidence"
    return cands[0], cands, None


def run(mode, condition, items_path=None, repeat=1, mock=False, request_costs=None, out_dir=LOCAL / "diagnosis",
        max_tokens=MAX_INPUT_TOKENS, label=None, prefix=None):
    payload = json.loads(Path(items_path).read_text()) if items_path else None
    if payload and condition is None:
        condition = payload["condition"]
    pack = build_pack(mode, condition, payload, max_tokens, prefix, use_tokenizer=not mock)
    if pack is None:
        return {"mode": mode, "skipped": "no items for this mode"}
    if mock:
        response = mock_response(pack)
    else:
        import providers
        identity = providers.identities()[providers.DIAGNOSER]
        worst = providers.worst_case_nano(identity, pack["prompt"], diagnosis_schema)
        # Keep the original request_costs key for repeat 1 and the prompt identical across repeats.
        request_key = pack["pack_sha256"] if repeat == 1 else f"{pack['pack_sha256']}:r{repeat}"
        entry = request_costs.reserve(label or f"diagnose-{mode}", identity["model"], request_key, worst)
        try:
            with providers.schema(diagnosis_schema):
                response = providers.provider_http.generate_anthropic(
                    identity, pack["prompt"], providers.credential(identity), 90)
            cost = response.get("cost_nano_usd", 0)
        except Exception as exc:
            response, cost = {"error": f"transport_{type(exc).__name__}", "text": ""}, worst
        request_costs.settle(entry, cost)
    pick, cands, problem = top1(response) if not response.get("error") else (None, [], response["error"])
    result = {"mode": mode, "condition": pack["condition"], "repeat": repeat, "items_used": pack["items_used"],
              "items_dropped": pack["items_dropped"], "input_tokens_counted": pack["input_tokens"],
              "pack_sha256": pack["pack_sha256"], "top1": pick, "candidates": cands, "problem": problem,
              "usage": response.get("usage"), "cost_nano_usd": response.get("cost_nano_usd"),
              "reported_model": response.get("reported_model"), "at": time.time()}
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    name = f"{label or pack['condition']}-{mode}-r{repeat}.json"
    (out_dir / name).write_text(json.dumps(result, indent=1))
    return result


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mode", required=True, choices=MODES)
    ap.add_argument("--run", help="run name: reads _local/runs/<run>/diagnosis_items.json")
    ap.add_argument("--items", help="explicit diagnosis_items.json path")
    ap.add_argument("--condition", help="documentation condition for static mode (c1, c2, c3)")
    ap.add_argument("--repeats", type=int, default=1)
    ap.add_argument("--mock", action="store_true")
    ap.add_argument("--spend", action="store_true")
    ap.add_argument("--cap-usd", type=float)
    ap.add_argument("--base", help="journal/request_costs base (default _local, or _local/mock)")
    args = ap.parse_args(argv)
    base = Path(args.base) if args.base else LOCAL / ("mock" if args.mock else "")
    items = args.items or (str(base / "runs" / args.run / "diagnosis_items.json") if args.run else None)
    if args.mode in ("reconcile", "ablate", "disagree") and not items:
        ap.error("this mode needs --run or --items")
    if args.mode == "static" and not (args.condition or items):
        ap.error("static mode needs --condition")
    request_costs = None
    if not args.mock:
        if not args.spend:
            sys.exit("refusing a paid diagnosis without --spend")
        import freeze
        if problems := freeze.verify():
            sys.exit("refusing a paid diagnosis: " + "; ".join(problems))
        if args.cap_usd is None or not math.isfinite(args.cap_usd) or args.cap_usd <= 0:
            ap.error("paid diagnosis requires a positive --cap-usd spending limit")
        request_costs = RequestCosts(base / "request_costs.json", int(round(args.cap_usd * 1e9)))
    for r in range(1, args.repeats + 1):
        try:
            res = run(args.mode, args.condition, items, r, args.mock, request_costs, base / "diagnosis", label=args.run)
        except SpendLimitReached as exc:
            print(f"STOPPED: {exc}")
            print(request_costs.summary())
            return 3
        if "skipped" in res:
            print(f"{args.mode}: {res['skipped']}")
            return 0
        top = res["top1"]["rule"] if res["top1"] else f"(none: {res['problem']})"
        print(f"{args.mode} r{r} [{res['condition']}] items {len(res['items_used'])} "
              f"tokens {res['input_tokens_counted']}: top-1 = {top}")
    if request_costs:
        print(request_costs.summary())
    return 0


if __name__ == "__main__":
    sys.exit(main())

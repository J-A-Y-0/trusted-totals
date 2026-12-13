"""Model settings, request dispatch and the deterministic mock provider."""
import hashlib
import json
import re
import threading
from contextlib import contextmanager
from copy import deepcopy
from pathlib import Path

import provider_http
from build_prompts import QUESTION_MARKER
from vocab import answer_schema

HERE = Path(__file__).resolve().parent
DIAGNOSER = "claude-sonnet-5-5"
_lock = threading.Lock()

MODEL_SETTINGS = {'claude-haiku-5-5': {'provider': 'anthropic',
                      'model': 'claude-haiku-5-5',
                      'input': 100,
                      'output': 500,
                      'cache_read': 10,
                      'cache_write': 200,
                      'max_output': 1024,
                      'thinking': 'disabled',
                      'temperature': None,
                      'billing': 'standard',
                      'versions': ['claude-haiku-5-5']},
 'gpt-6-luna': {'provider': 'openai',
                'model': 'gpt-6-luna',
                'input': 100,
                'output': 500,
                'cache_read': 10,
                'cache_write': 125,
                'max_output': 1536,
                'thinking': 'none',
                'temperature': 0,
                'billing': 'standard',
                'request_model': 'gpt-6-luna',
                'versions': ['gpt-6-luna']},
 'claude-sonnet-5-5': {'provider': 'anthropic',
                       'model': 'claude-sonnet-5-5',
                       'input': 2000,
                       'output': 10000,
                       'cache_read': 100,
                       'cache_write': 4000,
                       'max_output': 1024,
                       'thinking': 'between_tools',
                       'temperature': None,
                       'billing': 'standard',
                       'versions': ['claude-sonnet-5-5'],
                       'prompt_cache': 'explicit-5m'},
 'gpt-6-sol': {'provider': 'openai',
               'model': 'gpt-6-sol',
               'input': 2000,
               'output': 10000,
               'cache_read': 200,
               'cache_write': 2500,
               'max_output': 1536,
               'thinking': 'none',
               'temperature': 0,
               'billing': 'standard',
               'request_model': 'gpt-6-sol',
               'versions': ['gpt-6-sol'],
               'prompt_cache': 'explicit-30m'}}


def mock_identities():
    """Same names and prices as the real identities, provider "mock"."""
    rates = {"claude-haiku-5-5": (100, 500, 10, 200, 1024), "gpt-6-luna": (100, 500, 10, 125, 1536),
             "claude-sonnet-5-5": (2000, 10000, 100, 4000, 1024), "gpt-6-sol": (2000, 10000, 200, 2500, 1536)}
    cached = {"claude-sonnet-5-5": 2500, "gpt-6-sol": 2500}  # billed 5 m / 30 m write rate
    return {name: {"provider": "mock", "model": name, "input": i, "output": o, "cache_read": cr,
                   "cache_write": cw, "max_output": mo, "mock_cache_write_rate": cached.get(name)}
            for name, (i, o, cr, cw, mo) in rates.items()}




def identities():
    return deepcopy(MODEL_SETTINGS)


def credential(identity):
    if identity["provider"] != "mock":
        return provider_http.credential_for(identity["provider"])
    return None


@contextmanager
def schema(builder):
    """Use a different response schema for a diagnosis request."""
    with _lock:
        saved = provider_http.output_schema
        provider_http.output_schema = builder
        try:
            yield
        finally:
            provider_http.output_schema = saved


def generate(identity, prompt, cred, timeout, mock=None):
    if identity["provider"] == "mock":
        return mock(identity, prompt)
    name = identity["model"]
    if name == "claude-haiku-5-5":
        return provider_http.generate_anthropic(identity, prompt, cred, timeout)
    if name == "gpt-6-luna":
        return provider_http.generate_openai(identity, prompt, cred, timeout)
    if name == "claude-sonnet-5-5":
        return provider_http.generate_sonnet(identity, prompt, cred, timeout)
    if name == "gpt-6-sol":
        return provider_http.generate_openai(identity, prompt, cred, timeout,
                                             request_builder=provider_http.cached_request_spec)
    raise ValueError(f"unknown model: {name}")


def repair_prompt(prompt, previous_text, sqlite_error):
    instruction = (HERE / "prompts/repair.md").read_text().strip()
    quoted = previous_text.encode()[:4096].decode("utf-8", errors="ignore")
    detail = sqlite_error.encode()[:512].decode("utf-8", errors="ignore")
    return "\n\n".join((prompt, instruction, "Previous output (bounded):\n" + quoted,
                        "SQLite statement error:\n" + detail))


def reported_model_ok(identity, actual):
    if identity["provider"] == "mock":
        return actual == identity["model"]
    return provider_http.reported_model_ok(identity, actual)


def retry_waits():
    return [3, 12, 45], 4


def reserve_input_tokens(prompt, schema_builder=answer_schema):
    """Upper bound on billed input tokens: bytes of prompt and schema plus 2,048."""
    return len(prompt.encode()) + len(json.dumps(schema_builder()).encode()) + 2048


def worst_case_nano(identity, prompt, schema_builder=answer_schema):
    tokens = reserve_input_tokens(prompt, schema_builder)
    return tokens * max(identity["input"], identity["cache_write"]) + identity["max_output"] * identity["output"]


# ---------------------------------------------------------------- mock provider (tests only)
def _h(*parts):
    return int(hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()[:8], 16) % 100


class Mock:
    """Deterministic canned answers. Given the questions and their reference answers (a test
    double may see them), it returns literal-SELECT SQL so runs are fast, with a fixed mix of
    behaviours keyed by a hash of (model, question): correct, a value off by 0.4 %, a wrong scope,
    abstention, a SQLite error that the one repair fixes, an M1 error that both models
    share under C1, and in the views-only arm a read of the raw table."""

    def __init__(self, questions, ref_values, ref_variants, repeat=1):
        self.by_text = {q["text"]: q for q in questions}
        self.ref, self.variants = ref_values, ref_variants
        self.repeat = repeat
        self.warm = set()
        self.lock = threading.Lock()

    @staticmethod
    def condition(prompt):
        if "Only the views below can be queried" in prompt:
            return "arm_c"
        if "## Reporting views" in prompt:
            return "arm_b"
        if "# Rules stated explicitly" in prompt or "# Additional reporting rules" in prompt:
            return "c3"
        if "# Official reporting definitions" in prompt:
            return "c2"
        return "c1"

    @staticmethod
    def literal_sql(values):
        rows = [f"SELECT '{k}' AS k, {v!r} AS value" for k, v in sorted(values.items())]
        return " UNION ALL ".join(rows)

    def answer(self, model, q, condition, repaired):
        intent, values = dict(q["intent"]), dict(self.ref[q["id"]])
        roll = _h(model, q["id"]) if self.repeat == 1 else _h(model, q["id"], self.repeat)
        sql = None
        abstain = False
        if repaired:
            pass
        elif roll < 4:
            abstain = True
        elif roll < 9:
            sql = "SELEC 1"  # SQLite syntax error -> one repair
        elif roll < 13:
            values = {k: v * 1.004 for k, v in values.items()}
        elif roll < 16 and intent["scope"] != "all" and "airport" not in intent["scope"]:
            intent["scope"] = "all"
        elif condition == "arm_c" and roll < 26:
            sql = "SELECT COUNT(*) FROM flights"
        elif condition == "arm_b" and roll < 26 and intent["dimension"] == "none" and intent["grain"] == "period":
            sql = "SELECT COALESCE(SUM(Cancelled), 0) FROM flights WHERE FlightDate = '2025-01-01'"
        elif q["split"] == "diagnosis" and roll < 19:
            sql = "SELECT 1 WHERE 0"
        if (condition in ("c1", "arm_b") and not repaired and not abstain and sql is None
                and intent["metric"] in ("on_time_pct", "airport_on_time_pct")
                and self.variants[q["id"]].get("M1")):
            values = dict(self.variants[q["id"]]["M1"])  # both models drop the same rule
        if sql is None:
            sql = self.literal_sql(values) or "SELECT 1 WHERE 0"
        payload = {"intent": intent, "sql": "" if abstain else sql, "abstain": abstain,
                   "ambiguity_reason": "mock abstention" if abstain else ""}
        return json.dumps(payload)

    def __call__(self, identity, prompt):
        body = prompt.split(QUESTION_MARKER, 1)[1]
        repaired = "SQLite rejected your previous statement" in body
        question = body.split("\n\n")[0] if repaired else body
        q = self.by_text[question]
        text = self.answer(identity["model"], q, self.condition(prompt), repaired)
        # Token counts are estimated at 4 characters per token. Sonnet and Sol cache the prefix
        # before the question marker as in the API requests: first request writes, later ones read.
        tokens_in, tokens_out = len(prompt) // 4, len(text) // 4
        cached = writes = 0
        if identity.get("mock_cache_write_rate"):
            prefix_tokens = len(prompt.split(QUESTION_MARKER, 1)[0]) // 4
            with self.lock:
                key = (identity["model"], hash(prompt.split(QUESTION_MARKER, 1)[0]))
                if key in self.warm:
                    cached = prefix_tokens
                else:
                    writes = prefix_tokens
                    self.warm.add(key)
        cost = ((tokens_in - cached - writes) * identity["input"] + cached * identity["cache_read"]
                + writes * (identity.get("mock_cache_write_rate") or 0) + tokens_out * identity["output"])
        return {"text": text, "stop_reason": "end_turn", "reported_model": identity["model"],
                "usage": {"input_tokens": tokens_in, "output_tokens_including_thinking": tokens_out,
                          "thinking_tokens": 0, "cached_tokens": cached, "cache_write_tokens": writes},
                "cost_nano_usd": cost, "list_price_nano_usd": cost, "error": None}


def parse_json_object(text):
    raw = text.strip()
    try:
        payload = json.loads(raw)
        if isinstance(payload, dict):
            return payload
    except ValueError:
        pass
    for match in re.finditer(r"```(?:json)?\s*\n(.*?)```", raw, re.S):
        try:
            payload = json.loads(match.group(1))
            if isinstance(payload, dict):
                return payload
        except ValueError:
            continue
    decoder = json.JSONDecoder()
    candidates = []
    for index, ch in enumerate(raw):
        if ch != "{":
            continue
        try:
            payload, _ = decoder.raw_decode(raw, index)
        except ValueError:
            continue
        if isinstance(payload, dict):
            candidates.append(payload)
    for payload in reversed(candidates):
        if "intent" in payload and "sql" in payload:
            return payload
    for payload in reversed(candidates):
        if "sql" in payload:
            return payload
    raise ValueError("non-object output")

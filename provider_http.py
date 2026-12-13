"""HTTP payloads and usage accounting for the model APIs."""
import json
import os
import re
import ssl
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, HTTPSHandler, Request, build_opener

from build_prompts import QUESTION_MARKER
from vocab import answer_schema

output_schema = answer_schema
CACHE_WRITE_RATE = 2500
SONNET = "claude-sonnet-5-5"
SOL = "gpt-6-sol"
URLS = {
    "anthropic": "https://api.anthropic.com/v1/messages",
    "openai": "https://api.openai.com/v1/responses",
}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def credential_for(provider):
    variable = {"anthropic": "ANTHROPIC_API_KEY", "openai": "OPENAI_API_KEY"}[provider]
    credential = os.environ.get(variable)
    if not credential:
        raise ValueError(f"set {variable} in the environment")
    return credential


def request_spec(identity, prompt, credential):
    provider, model = identity["provider"], identity["model"]
    model = identity.get("request_model", model)
    schema = output_schema()
    url = URLS[provider]
    if provider == "anthropic":
        headers = {"x-api-key": credential, "anthropic-version": "2023-06-01"}
        payload = {"model": model, "max_tokens": identity["max_output"],
                   "messages": [{"role": "user", "content": prompt}],
                   "thinking": {"type": identity["thinking"]},
                   "output_config": {"format": {"type": "json_schema", "schema": schema}}}
    elif provider == "openai":
        headers = {"Authorization": f"Bearer {credential}"}
        payload = {"model": model, "input": prompt, "store": False, "service_tier": "default",
                   "max_output_tokens": identity["max_output"], "reasoning": {"effort": identity["thinking"]},
                   "temperature": identity["temperature"],
                   "text": {"format": {"type": "json_schema", "name": "sql_answer",
                                       "strict": True, "schema": schema}}}
    return url, headers, payload


def post(url, headers, payload, timeout):
    context = ssl.create_default_context()
    if not context.get_ca_certs():
        # The Mac framework Python can have an empty default store.
        ca_file = "/etc/ssl/cert.pem"
        if Path(ca_file).is_file():
            context.load_verify_locations(cafile=ca_file)
    req = Request(url, data=json.dumps(payload).encode(),
                  headers={"Content-Type": "application/json", **headers})
    with build_opener(NoRedirect(), HTTPSHandler(context=context)).open(req, timeout=timeout) as response:
        return json.load(response)

def reported_model_ok(identity, actual):
    if not isinstance(actual, str):
        return False
    if actual in identity["versions"]:
        return True
    suffix = identity.get("allowed_revision_suffix")
    return bool(suffix and re.fullmatch(re.escape(identity["model"]) + suffix, actual))

def retry_seconds(value):
    if not value:
        return 0
    try:
        return max(0, float(value))
    except ValueError:
        try:
            return max(0, (parsedate_to_datetime(value) - datetime.now(timezone.utc)).total_seconds())
        except (TypeError, ValueError, OverflowError):
            return 0

def http_error(exc):
    with exc:
        try:
            body = json.loads(exc.read(65536))
        except (ValueError, OSError):
            body = {}
    err = body.get("error", {}) if isinstance(body, dict) else {}
    err = err if isinstance(err, dict) else {}
    details = [d for d in err.get("details") or [] if isinstance(d, dict)]
    quotas = [q for d in details if d.get("@type", "").endswith(".QuotaFailure")
              for q in d.get("violations") or [] if isinstance(q, dict)]
    quota_kind = " ".join(str(q.get(k, "")) for q in quotas for k in ("quotaId", "quotaMetric", "description"))
    quota_kind = (quota_kind + " " + str(err.get("message", ""))).lower()
    daily = exc.code == 429 and any(s in quota_kind for s in ("perday", "per day", "daily", "rpd"))
    retries = [retry_seconds(exc.headers.get("Retry-After"))] if exc.headers else [0]
    retries += [retry_seconds(str(d.get("retryDelay", "")).removesuffix("s"))
                for d in details if d.get("@type", "").endswith(".RetryInfo")]
    fatal = exc.code in {400, 401, 403, 404} or err.get("code") == "insufficient_quota"
    transient = not fatal and (exc.code == 429 or 500 <= exc.code < 600)
    return {"error": "provider_daily_limit" if daily else f"provider_http_{exc.code}", "status": exc.code,
            "daily_limit": daily, "transient": transient, "fatal": fatal,
            "retry_after_s": max(retries), "usage": {}, "cost_nano_usd": 0}


def generate_anthropic(identity, prompt, credential, timeout):
    url, headers, payload = request_spec(identity, prompt, credential)
    try:
        data = post(url, headers, payload, timeout)
    except HTTPError as exc:
        return http_error(exc)
    usage = data["usage"]
    cached, write = usage.get("cache_read_input_tokens", 0), usage.get("cache_creation_input_tokens", 0)
    tokens = usage["input_tokens"] + cached + write
    out = usage["output_tokens"]
    text = "".join(block["text"] for block in data["content"] if block["type"] == "text")
    finish = data["stop_reason"]
    success = finish == "end_turn"
    model = data["model"]
    thinking = 0
    cost = ((tokens - cached - write) * identity["input"] + cached * identity["cache_read"]
            + write * identity["cache_write"] + out * identity["output"])
    return {
        "text": text, "stop_reason": finish, "reported_model": model,
        "usage": {"input_tokens": tokens, "output_tokens_including_thinking": out,
                  "thinking_tokens": thinking, "cached_tokens": cached, "cache_write_tokens": write},
        "cost_nano_usd": 0 if identity["billing"] == "free" else cost,
        "list_price_nano_usd": cost, "error": None if success else "generation_incomplete",
    }


def generate_openai(model, prompt, key, timeout, *, request_builder=request_spec):
    url, headers, payload = request_builder(model, prompt, key)
    try:
        data = post(url, headers, payload, timeout)
    except HTTPError as exc:
        return http_error(exc)
    usage = data["usage"]
    inputs = usage["input_tokens"]
    outputs = usage["output_tokens"]
    details = usage.get("input_tokens_details") or {}
    cached = details.get("cached_tokens", 0)
    writes = details.get("cache_write_tokens", 0)
    if (details.get("cache_write_tokens_details") or {}).get("ttl_12h_tokens", 0):
        raise RuntimeError(f"{model['model']} response unexpectedly reports 12-hour cache writes")
    cost = ((inputs - cached - writes) * model["input"] + cached * model["cache_read"]
            + writes * model["cache_write"] + outputs * model["output"])
    text = "".join(part["text"] for item in (data.get("output") or []) if item["type"] == "message"
                   for part in (item.get("content") or []) if part["type"] == "output_text")
    status = data["status"]
    return {
        "text": text, "stop_reason": status, "reported_model": data["model"],
        "response_created_at": data.get("created_at"),
        "usage": {"input_tokens": inputs, "output_tokens_including_thinking": outputs,
                  "thinking_tokens": (usage.get("output_tokens_details") or {}).get("reasoning_tokens", 0),
                  "cached_tokens": cached, "cache_write_tokens": writes},
        "cost_nano_usd": cost, "list_price_nano_usd": cost,
        "error": None if status == "completed" and text else "generation_incomplete",
    }


def cached_request_spec(model, prompt, key):
    url, headers, payload = request_spec(model, prompt, key)
    prefix, marker, question_and_repair = prompt.partition(QUESTION_MARKER)
    if not marker:
        raise RuntimeError("could not locate the question boundary for prompt caching")
    suffix = marker + question_and_repair
    if model["provider"] == "anthropic":
        payload["messages"][0]["content"] = [
            {"type": "text", "text": prefix, "cache_control": {"type": "ephemeral", "ttl": "5m"}},
            {"type": "text", "text": suffix},
        ]
    else:
        payload["prompt_cache_options"] = {"mode": "explicit", "ttl": "30m"}
        payload["input"] = [{"type": "message", "role": "user", "content": [
            {"type": "input_text", "text": prefix, "prompt_cache_breakpoint": {"mode": "explicit"}},
            {"type": "input_text", "text": suffix},
        ]}]
    return url, headers, payload

def generate_sonnet(model, prompt, key, timeout):
    url, headers, payload = cached_request_spec(model, prompt, key)
    try:
        data = post(url, headers, payload, timeout)
    except HTTPError as error:
        return http_error(error)
    usage = data["usage"]
    ordinary, output = usage["input_tokens"], usage["output_tokens"]
    cached, writes = usage.get("cache_read_input_tokens", 0), usage.get("cache_creation_input_tokens", 0)
    long_writes = (usage.get("cache_creation") or {}).get("ephemeral_1h_input_tokens", 0)
    cost = (ordinary * model["input"] + cached * model["cache_read"]
            + (writes - long_writes) * CACHE_WRITE_RATE + long_writes * model["cache_write"] + output * model["output"])
    thinking = sum(block["type"] == "thinking" for block in data["content"])
    text = "".join(block["text"] for block in data["content"] if block["type"] == "text")
    status = data["stop_reason"]
    return {"text": text, "stop_reason": status, "reported_model": data["model"],
            "usage": {"input_tokens": ordinary + cached + writes, "output_tokens_including_thinking": output,
                      "thinking_tokens": 0, "cached_tokens": cached, "cache_write_tokens": writes},
            "thinking_blocks": thinking, "cost_nano_usd": cost, "list_price_nano_usd": cost,
            "error": None if status == "end_turn" and text else "generation_incomplete"}

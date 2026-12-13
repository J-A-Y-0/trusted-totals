import json

import providers
from build_prompts import load, prompt_for


def test_request_payloads_use_answer_schema_and_cache_settings():
    import provider_http as http
    ids = providers.identities()
    assert set(ids) == {"claude-haiku-5-5", "gpt-6-luna", "claude-sonnet-5-5", "gpt-6-sol"}
    prompt = prompt_for(load("c1"), "How many flights did Delta report in March 2025?")
    specs = {
        "claude-haiku-5-5": http.request_spec(ids["claude-haiku-5-5"], prompt, "k"),
        "gpt-6-luna": http.request_spec(ids["gpt-6-luna"], prompt, "k"),
        "claude-sonnet-5-5": http.cached_request_spec(ids["claude-sonnet-5-5"], prompt, "k"),
        "gpt-6-sol": http.cached_request_spec(ids["gpt-6-sol"], prompt, "k"),
    }
    for name, (url, headers, payload) in specs.items():
        body = json.dumps(payload)
        assert '"dimension"' in body and "distance_band_500mi" in body and "region:East" not in body, name
        assert ("cache_control" in body or "prompt_cache" in body) == (name in ("claude-sonnet-5-5", "gpt-6-sol"))
    assert specs["gpt-6-luna"][2]["temperature"] == 0 and specs["claude-haiku-5-5"][2]["thinking"]["type"] == "disabled"


def test_worst_case_reservation_covers_cache_writes():
    ids = providers.identities()
    prompt = prompt_for(load("c3"), "q")
    s = ids["claude-sonnet-5-5"]
    assert providers.worst_case_nano(s, prompt) >= len(prompt.encode()) * s["cache_write"] + s["max_output"] * s["output"]

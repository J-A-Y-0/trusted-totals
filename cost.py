"""Step 9: prompt-size and cost estimate per 96 questions, from the repo's existing price table.

Run from the repo root:  python3 cost.py
No model or tokenizer is called. Tokens are estimated as characters / 4 (English prose and
markdown tables usually run 3.5-4.5 characters per token), shown with a +/-15% band.
Rates are read from the model settings in providers.py (nano-USD per token).
Output tokens per question come from prior measurements of the full prompt:
Haiku 10,487 / 25 = 419, Sonnet 9,084 / 24 = 379; Luna and Sol are given the larger, 419.
"""
import json
from pathlib import Path

from providers import MODEL_SETTINGS

HERE = Path(__file__).resolve().parent
QUESTIONS = 96
QUESTION_AND_INSTRUCTIONS = 400   # question text, answer schema, SQL-only instruction (estimate)
OUTPUT_PER_Q = {"haiku": 419, "luna": 419, "sonnet": 379, "sol": 419}
REPAIR = 1.10                     # 10% of questions need one repair turn (estimate)


def rates():
    names = {"haiku": "claude-haiku-5-5", "luna": "gpt-6-luna",
             "sonnet": "claude-sonnet-5-5", "sol": "gpt-6-sol"}
    return {name: {field: MODEL_SETTINGS[model][field] for field in ("input", "output", "cache_read", "cache_write")}
            for name, model in names.items()}


def tokens(path):
    return len(path.read_text()) / 4


def cost(model, r, prefix_tokens):
    """USD for QUESTIONS questions: (no cache, with prompt cache on the documentation prefix)."""
    q_in = QUESTION_AND_INSTRUCTIONS
    out = OUTPUT_PER_Q[model]
    plain = QUESTIONS * REPAIR * ((prefix_tokens + q_in) * r["input"] + out * r["output"])
    cached = (prefix_tokens * r["cache_write"]
              + (QUESTIONS * REPAIR - 1) * prefix_tokens * r["cache_read"]
              + QUESTIONS * REPAIR * (q_in * r["input"] + out * r["output"]))
    return plain / 1e9, cached / 1e9


def main():
    r = rates()
    docs = HERE / "docs"
    dict_t = tokens(docs / "field_dictionary.md")
    biz_t = tokens(docs / "official_business_text.md")
    conditions = {"C1 field dictionary": dict_t, "C2 dictionary + official business text": dict_t + biz_t}
    print("Rates (USD per million tokens, from the repo's price table):")
    for m, v in r.items():
        print(f"  {m:7} input {v['input'] / 1000:.2f}  output {v['output'] / 1000:.2f}  "
              f"cache read {v['cache_read'] / 1000:.2f}  cache write {v['cache_write'] / 1000:.2f}")
    print("\nPrompt prefix size (characters / 4, +/-15%):")
    for name, t in conditions.items():
        print(f"  {name}: ~{t:,.0f} tokens ({0.85 * t:,.0f}-{1.15 * t:,.0f})")
    print(f"\nCost per {QUESTIONS} questions, one pass, incl. 10% repair turns (no cache / with prompt cache):")
    out = {"rates_nano_usd_per_token": r, "prefix_tokens": conditions, "rows": []}
    for name, t in conditions.items():
        for pair, models in (("small", ("haiku", "luna")), ("mid", ("sonnet", "sol"))):
            per = {m: cost(m, r[m], t) for m in models}
            tot = tuple(sum(v[i] for v in per.values()) for i in (0, 1))
            hi = tuple(sum(cost(m, r[m], 1.15 * t)[i] for m in models) for i in (0, 1))
            print(f"  {name:42} {pair:5} pair: ${tot[0]:.3f} / ${tot[1]:.3f}  (prefix +15%: ${hi[0]:.3f} / ${hi[1]:.3f})  "
                  + ", ".join(f"{m} ${v[0]:.3f}" for m, v in per.items()))
            out["rows"].append({"condition": name, "pair": pair, "usd_no_cache": tot[0], "usd_cached": tot[1],
                                "usd_no_cache_prefix_plus15": hi[0], "per_model_no_cache": {m: v[0] for m, v in per.items()}})
    (HERE / "results" / "cost.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()

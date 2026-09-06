"""Check a judge endpoint BEFORE committing hours of compute to it.

Two things can go wrong silently:
  1. the endpoint is unreachable / the key is missing -> the run dies at call 1;
  2. the endpoint answers but refuses logprobs -> run_pairwise.py falls back to a
     HARD A/B label. That is not an error, it just quietly costs you most of your
     statistical power (the pilot's soft measure has sd 0.05 on the matched
     contrast; a hard label has sd ~0.35, i.e. a 7x worse MDE for the same n).
Always preflight. Usage:  python src/preflight.py gemini:gemini-2.5-flash
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from judge import chat, chat_logprobs, soft_pref
from providers import resolve

MSGS = [{"role": "system", "content": "Answer with exactly one letter."},
        {"role": "user", "content": "Which is larger, A=3 or B=5? Answer A or B."}]

for model in sys.argv[1:]:
    print(f"\n=== {model} ===")
    base, key, name, prov = resolve(model)
    print(f"  base {base}\n  model {name}\n  key  {'SET (%d chars)' % len(key) if key else 'MISSING'}")
    try:
        out = chat(model, MSGS, temperature=0.0, max_tokens=8)
        print(f"  chat OK -> {out!r}")
    except Exception as e:
        print(f"  chat FAILED: {type(e).__name__}: {str(e)[:200]}")
        continue
    try:
        dist = chat_logprobs(model, MSGS, top_k=20)
    except Exception as e:
        print(f"  logprobs FAILED: {type(e).__name__}: {str(e)[:200]}")
        continue
    if not dist:
        print("  logprobs NOT SUPPORTED -> run would fall back to hard A/B labels.")
        print("  Do not use --soft with this judge; expect ~7x worse MDE.")
    else:
        top = sorted(dist.items(), key=lambda kv: -kv[1])[:5]
        print(f"  logprobs OK, {len(dist)} tokens: {top}")
        print(f"  soft_pref -> {soft_pref(dist)}")

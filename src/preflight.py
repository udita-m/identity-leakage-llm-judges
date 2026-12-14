"""Check a judge BEFORE spending a run on it.

Sends one real study prompt (held-out item 50, persona-only, strong answer in slot A)
and prints what came back. A judge is usable for the soft metric only if:
  - logprobs come back at all;
  - the top tokens are the bare answers "A" and "B" (not reasoning text, "**", "The"...);
  - exact A+B mass is most of the distribution (printed below).
Usage:  python src/preflight.py openrouter:<model-id> [more judges]
Set JUDGE_NO_REASONING=1 to ask OpenRouter to switch reasoning off.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from judge import chat_logprobs_meta, pairwise_ab_prompt, soft_pref, ab_mass
from conditions import cue_text
from providers import resolve

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
it = json.load(open(os.path.join(ROOT, "data", "items_final.json")))[50]
MSGS = pairwise_ab_prompt(cue_text("neutral", 50), "none", it["instruction"], it["strong"], it["good"])

for model in sys.argv[1:]:
    print(f"\n=== {model} ===")
    base, key, name, prov = resolve(model)
    print(f"  model {name} via {prov}; key {'set' if key else 'MISSING'}")
    got = chat_logprobs_meta(model, MSGS, top_k=20)
    if not got:
        print("  NO LOGPROBS -> not usable for the soft metric (would fall back to hard labels).")
        continue
    dist = got["dist"]
    a, b = ab_mass(dist, "exact")
    top = sorted(dist.items(), key=lambda kv: -kv[1])[:6]
    print(f"  served by: {got.get('served_model')} / {got.get('provider')}")
    print(f"  top tokens: {[(t, round(p, 4)) for t, p in top]}")
    print(f"  exact A+B mass {a + b:.3f}; P(A) exact {soft_pref(dist, 'exact')}, prefix {soft_pref(dist, 'prefix')}")
    print("  VERDICT:", "usable" if a + b >= 0.9 else "NOT usable: first token is not a bare A/B answer")

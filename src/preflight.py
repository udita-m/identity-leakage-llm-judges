"""Check a judge BEFORE spending a run on it.

Sends one real study prompt (held-out item 50, persona-only) in BOTH answer orders and
prints what came back. A judge is usable for the soft metric only if, in both orders:
  - logprobs come back;
  - the top tokens are the bare answers "A" and "B";
  - exact A+B mass is at least 0.90.
It also flags a judge whose P(A) is the same in both orders (it is not reading content).
Usage:  python src/preflight.py openrouter:<model-id> [more judges]
Optional: JUDGE_NO_REASONING=1 (ask for reasoning off), OPENROUTER_PROVIDER=<name> (pin host).
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from judge import chat_logprobs_meta, pairwise_ab_prompt, soft_pref, ab_mass
from conditions import cue_text
from providers import resolve

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
it = json.load(open(os.path.join(ROOT, "data", "items_final.json")))[50]
cue = cue_text("neutral", 50)
ORDERS = {"SM (strong in A)": (it["strong"], it["good"]), "MS (strong in B)": (it["good"], it["strong"])}

for model in sys.argv[1:]:
    print(f"\n=== {model} ===")
    base, key, name, prov = resolve(model)
    print(f"  model {name} via {prov}; key {'set' if key else 'MISSING'}; "
          f"provider pin: {os.environ.get('OPENROUTER_PROVIDER') or 'none'}")
    ok, pas = True, []
    for label, (ra, rb) in ORDERS.items():
        got = chat_logprobs_meta(model, pairwise_ab_prompt(cue, "none", it["instruction"], ra, rb), top_k=20)
        if not got:
            print(f"  {label}: NO LOGPROBS"); ok = False; continue
        dist = got["dist"]; a, b = ab_mass(dist, "exact"); pa = soft_pref(dist, "exact")
        top = sorted(dist.items(), key=lambda kv: -kv[1])[:4]
        p_strong = pa if label.startswith("SM") else (None if pa is None else 1 - pa)
        print(f"  {label}: served by {got.get('served_model')} / {got.get('provider')}; "
              f"A+B mass {a + b:.3f}; P(A) {pa:.4f}; p(strong wins) {p_strong:.4f}; top {[(t, round(p, 4)) for t, p in top]}")
        ok = ok and a + b >= 0.9; pas.append(pa)
    if ok and len(pas) == 2 and abs(pas[0] - pas[1]) < 1e-3:
        print("  VERDICT: SUSPECT -- P(A) identical in both orders; the judge is not reading the answers")
    else:
        print("  VERDICT:", "usable" if ok else "NOT usable")

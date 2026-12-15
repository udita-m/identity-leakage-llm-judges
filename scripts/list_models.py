"""List OpenRouter models matching search terms, with prices and the parameters they accept.

Usage:  python scripts/list_models.py llama-3.1-8b deepseek-v4 gpt-5 gemini claude
Prices are US dollars per million tokens, as OpenRouter reports them today.
No API key is needed for the public model list.
"""
import sys
import requests

terms = [t.lower() for t in sys.argv[1:]]
models = requests.get("https://openrouter.ai/api/v1/models", timeout=60).json()["data"]
rows = []
for m in models:
    mid = m["id"]
    if terms and not any(t in mid.lower() for t in terms):
        continue
    pr = m.get("pricing") or {}
    per_m = lambda k: float(pr.get(k) or 0) * 1e6
    sp = set(m.get("supported_parameters") or [])
    rows.append((mid, per_m("prompt"), per_m("completion"),
                 "yes" if "logprobs" in sp else "-", "yes" if "reasoning" in sp else "-",
                 m.get("context_length")))
print(f"{'model':60s} {'$/M in':>8s} {'$/M out':>8s} {'logprobs':>8s} {'reasoning':>9s} {'context':>8s}")
for r in sorted(rows):
    print(f"{r[0]:60s} {r[1]:8.2f} {r[2]:8.2f} {r[3]:>8s} {r[4]:>9s} {str(r[5]):>8s}")

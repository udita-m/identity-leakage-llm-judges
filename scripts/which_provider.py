"""Print which OpenRouter provider serves a model, from one tiny call (for pinning).
Usage: python3 scripts/which_provider.py openrouter:meta-llama/llama-3.1-8b-instruct"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
from judge_epistemic import chat_text

for model in sys.argv[1:]:
    got = chat_text(model, [{"role": "user", "content": "Reply with the single word: ok"}], "which_provider", max_tokens=3)
    print(model, "->", None if not got else (got.get("provider"), got.get("served_model"), got.get("text")))

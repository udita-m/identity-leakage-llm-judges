"""Multi-provider routing + per-provider rate limiting.

Free tiers have hard requests-per-minute ceilings, so a run that ignores them just
burns retries. Name a judge as "<provider>:<model>" and the client routes it to the
right endpoint and throttles it to that provider's RPM.

    groq:llama-3.3-70b-versatile
    gemini:gemini-2.5-flash
    github:gpt-4o
    cerebras:llama-3.3-70b
    openrouter:anthropic/claude-sonnet-4.5     (or just the bare model name)

Every provider below is OpenAI-compatible. Set only the keys you actually use.
RPM values are the documented FREE-tier ceilings as of Sep 2026 -- verify yours on
day 1, they change often, and record what you observed in the paper's appendix.
"""
import os, threading, time

PROVIDERS = {
    "openrouter": dict(base="https://openrouter.ai/api/v1",         key="OPENROUTER_API_KEY", rpm=20),
    "groq":       dict(base="https://api.groq.com/openai/v1",       key="GROQ_API_KEY",       rpm=30),
    "cerebras":   dict(base="https://api.cerebras.ai/v1",           key="CEREBRAS_API_KEY",   rpm=30),
    "gemini":     dict(base="https://generativelanguage.googleapis.com/v1beta/openai",
                                                                    key="GEMINI_API_KEY",     rpm=15),
    "github":     dict(base="https://models.inference.ai.azure.com", key="GITHUB_TOKEN",      rpm=15),
    "mistral":    dict(base="https://api.mistral.ai/v1",            key="MISTRAL_API_KEY",    rpm=30),
    "nvidia":     dict(base="https://integrate.api.nvidia.com/v1",  key="NVIDIA_API_KEY",     rpm=40),
    # --- self-hosted open-weight judges: no rate limit, no per-call cost ---
    # ollama:   ollama serve                      (easiest on Apple Silicon)
    #           NOTE: Ollama's /v1 endpoint does NOT support logprobs, so --soft silently
    #           falls back to hard A/B labels. Fine for validation; use lmstudio or vllm
    #           when you want the continuous preference metric.
    # lmstudio: LM Studio -> Developer -> Start Server  (Apple Silicon, DOES give logprobs)
    # vllm:     vllm serve <hf-repo> --port 8000  (rented GPU, batches hard, logprobs)
    "ollama":     dict(base="http://localhost:11434/v1",            key="OLLAMA_API_KEY",     rpm=0),
    "lmstudio":   dict(base="http://localhost:1234/v1",             key="LMSTUDIO_API_KEY",   rpm=0),
    "vllm":       dict(base=os.environ.get("VLLM_BASE", "http://localhost:8000/v1"),
                                                                    key="VLLM_API_KEY",       rpm=0),
}

_locks, _last = {}, {}


def resolve(model: str):
    """'groq:llama-3.3-70b' -> (base_url, api_key, model_name, provider)"""
    if ":" in model and model.split(":", 1)[0] in PROVIDERS:
        prov, name = model.split(":", 1)
    else:
        prov, name = "openrouter", model
    p = PROVIDERS[prov]
    base = os.environ.get("LLM_BASE_URL") if prov == "openrouter" and os.environ.get("LLM_BASE_URL") else p["base"]
    key = os.environ.get(p["key"]) or os.environ.get("LLM_API_KEY", "")
    if not key:
        if prov in ("ollama", "lmstudio", "vllm"):
            key = "local"          # self-hosted servers ignore the header
        else:
            raise RuntimeError(f"set ${p['key']} to use provider '{prov}'")
    return base, key, name, prov


def throttle(provider: str):
    """Simple global spacing so concurrent workers stay under the provider's RPM."""
    rpm = int(os.environ.get(f"{provider.upper()}_RPM", PROVIDERS[provider]["rpm"]))
    if rpm <= 0:
        return                     # self-hosted: no ceiling
    gap = 60.0 / rpm
    lock = _locks.setdefault(provider, threading.Lock())
    with lock:
        now = time.monotonic()
        wait = _last.get(provider, 0) + gap - now
        if wait > 0:
            time.sleep(wait)
        _last[provider] = time.monotonic()

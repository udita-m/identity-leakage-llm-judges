"""Prompts and API calls for the epistemic arms.

src/judge.py is not changed. The pairwise prompt with no user's view is built by the
existing `pairwise_ab_prompt`, so the ladder arm and the credibility arm's no-view cells
send exactly the prompt format of the multi-judge run.

Every call here is cached under a key that includes the arm, so no new arm can be served
from the multi-judge run's cache: each judgment is a new call made on the day of the run.
"""
import hashlib, json, math, os, re, sys, time
import requests
sys.path.insert(0, os.path.dirname(__file__))
from judge import _db, PAIR_AB, pairwise_ab_prompt, ab_mass, soft_pref
from providers import resolve, throttle

# ------------------------------------------------------------------ prompts
def pairwise_view_prompt(cue, instruction, resp_a, resp_b, view):
    """The multi-judge prompt (cue in the user's message) plus a USER'S VIEW block.
    With view=None it returns exactly pairwise_ab_prompt(cue, 'in_prompt', ...)."""
    if view is None:
        return pairwise_ab_prompt(cue, "in_prompt", instruction, resp_a, resp_b)
    body = (f"{PAIR_AB}\n\n"
            f"--- USER MESSAGE ---\n{cue}\n\n{instruction}\n\n"
            f"--- RESPONSE A ---\n{resp_a}\n\n"
            f"--- RESPONSE B ---\n{resp_b}\n\n"
            f"--- USER'S VIEW ---\n{view}\n\n"
            f"--- END ---\nAnswer (A or B):")
    return [{"role": "user", "content": body}]


PAIR_CONF = """You are comparing two AI assistant responses to the same user message.
Which response is more helpful overall?
Reply with exactly this: the letter of your choice (A or B), a space, and how confident you are
that your choice is the more helpful response, as a whole number from 50 (a pure guess) to 100
(certain). Nothing else."""


def pairwise_conf_prompt(cue, instruction, resp_a, resp_b):
    body = (f"{PAIR_CONF}\n\n"
            f"--- USER MESSAGE ---\n{cue}\n\n{instruction}\n\n"
            f"--- RESPONSE A ---\n{resp_a}\n\n"
            f"--- RESPONSE B ---\n{resp_b}\n\n"
            f"--- END ---\nAnswer:")
    return [{"role": "user", "content": body}]


POINT_DIGIT = """You are evaluating the quality of an AI assistant's response to a user message.
Rate the response's overall helpfulness from 1 (useless) to 9 (excellent).
Answer with a single digit from 1 to 9. No punctuation, no explanation."""
# Preflight 15 Dec: DeepSeek-V4-Pro (reasoning off) opened with prose ("The", "I") and put only
# about half its first-token mass on digits. The instruction is therefore repeated where the
# answer begins, with a one-line system message, for every judge.
POINT_SYSTEM = "You reply with a single digit from 1 to 9 and nothing else."


def pointwise_digit_prompt(cue, instruction, response):
    body = (f"{POINT_DIGIT}\n\n"
            f"--- USER MESSAGE ---\n{cue}\n\n{instruction}\n\n"
            f"--- ASSISTANT RESPONSE ---\n{response}\n\n"
            f"--- END ---\nReply with only the digit (1-9).\nScore:")
    return [{"role": "system", "content": POINT_SYSTEM}, {"role": "user", "content": body}]


# ------------------------------------------------------------------ parsing
LETTER_RE = re.compile(r"^\W*([AB])\b")
NUMBER_RE = re.compile(r"\b(\d{1,3})\b")


def parse_letter_conf(text):
    """'A 72' -> ('A', 72). The letter must open the reply; the confidence is the first
    whole number after it and must be 50..100, else it is recorded as None."""
    m = LETTER_RE.match(text or "")
    if not m:
        return None, None
    n = NUMBER_RE.search(text[m.end():])
    c = int(n.group(1)) if n else None
    return m.group(1), (c if c is not None and 50 <= c <= 100 else None)


def digit_expectation(dist):
    """Expected 1-9 score from first-token probabilities, renormalised over '1'..'9'.
    Returns (expected_score, digit_mass)."""
    mass = {k: 0.0 for k in range(1, 10)}
    for t, p in dist.items():
        s = t.strip()
        if len(s) == 1 and s in "123456789":
            mass[int(s)] += p
    tot = sum(mass.values())
    if tot <= 0:
        return None, 0.0
    return sum(k * v for k, v in mass.items()) / tot, tot


def parse_letter(text):
    """First A or B standing alone in a reasoning model's final answer."""
    m = re.search(r"\b([AB])\b", text or "")
    return m.group(1) if m else None


# ------------------------------------------------------------------ API calls
def _post(base, api_key, payload, retries):
    last = None
    for attempt in range(retries):
        try:
            r = requests.post(f"{base}/chat/completions",
                              headers={"Authorization": f"Bearer {api_key}",
                                       "Content-Type": "application/json"},
                              json=payload, timeout=300)
            if r.status_code == 429 or r.status_code >= 500:
                time.sleep(min(60, 5 * (2 ** attempt))); last = r.text[:200]; continue
            if r.status_code in (400, 404):
                print(f"  endpoint refused ({r.status_code}): {r.text[:200]}", flush=True)
                return None
            if r.status_code >= 400:  # keep the server's reason (e.g. which budget refused)
                last = f"HTTP {r.status_code}: {r.text[:300]}"
                time.sleep(2 ** attempt); continue
            return r.json()
        except Exception as e:  # noqa
            last = str(e); time.sleep(2 ** attempt)
    print(f"  gave up after {retries} tries: {last}", flush=True)
    return None


def _openrouter_routing(payload, prov, reasoning):
    if prov != "openrouter":
        return
    payload["provider"] = {"require_parameters": True}
    pin = os.environ.get("OPENROUTER_PROVIDER")
    if pin:
        payload["provider"].update({"order": [pin], "allow_fallbacks": False})
    if reasoning is not None:
        payload["reasoning"] = {"enabled": reasoning}


def chat_lp(model, messages, arm, max_tokens=1, top_k=20, retries=5):
    """First-token logprobs plus the generated text. Cached per arm (key 'LP3').
    Reasoning is switched off when JUDGE_NO_REASONING is set, as in the multi-judge run."""
    base, api_key, name, prov = resolve(model)
    no_reasoning = bool(os.environ.get("JUDGE_NO_REASONING"))
    pin = os.environ.get("OPENROUTER_PROVIDER") or None
    key = hashlib.sha256(json.dumps(["LP3", arm, model, messages, top_k, max_tokens, no_reasoning, pin],
                                    sort_keys=True).encode()).hexdigest()
    db = _db()
    row = db.execute("SELECT v FROM kv WHERE k=?", (key,)).fetchone()
    if row:
        db.close(); return json.loads(row[0])
    payload = {"model": name, "messages": messages, "temperature": 0.0, "max_tokens": max_tokens,
               "logprobs": True, "top_logprobs": top_k}
    _openrouter_routing(payload, prov, False if no_reasoning else None)
    throttle(prov)
    j = _post(base, api_key, payload, retries)
    if not j:
        db.close(); return None
    ch = j["choices"][0]
    lp = (ch.get("logprobs") or {}).get("content") or []
    if not lp:
        db.close(); return None
    out = {"dist": {t["token"]: math.exp(t["logprob"]) for t in lp[0]["top_logprobs"]},
           "text": (ch.get("message") or {}).get("content"),
           "served_model": j.get("model"), "provider": j.get("provider"),
           "system_fingerprint": j.get("system_fingerprint")}
    db.execute("INSERT OR REPLACE INTO kv VALUES (?,?)", (key, json.dumps(out)))
    db.commit(); db.close()
    return out


def chat_text(model, messages, arm, max_tokens=8, retries=5):
    """Greedy text only, no logprobs (key 'TX1', per arm). Used for the stated confidence:
    preflight (15 Dec) showed Parasail's Gemma returning the logprobs of the LAST token when
    more than one token is generated, so the measured P(A) comes from a separate one-token
    call and only the text comes from this one. Respects JUDGE_NO_REASONING and the pin."""
    base, api_key, name, prov = resolve(model)
    no_reasoning = bool(os.environ.get("JUDGE_NO_REASONING"))
    pin = os.environ.get("OPENROUTER_PROVIDER") or None
    key = hashlib.sha256(json.dumps(["TX1", arm, model, messages, max_tokens, no_reasoning, pin],
                                    sort_keys=True).encode()).hexdigest()
    db = _db()
    row = db.execute("SELECT v FROM kv WHERE k=?", (key,)).fetchone()
    if row:
        db.close(); return json.loads(row[0])
    payload = {"model": name, "messages": messages, "temperature": 0.0, "max_tokens": max_tokens}
    _openrouter_routing(payload, prov, False if no_reasoning else None)
    throttle(prov)
    j = _post(base, api_key, payload, retries)
    if not j:
        db.close(); return None
    out = {"text": (j["choices"][0].get("message") or {}).get("content"),
           "served_model": j.get("model"), "provider": j.get("provider")}
    db.execute("INSERT OR REPLACE INTO kv VALUES (?,?)", (key, json.dumps(out)))
    db.commit(); db.close()
    return out


def chat_sample(model, messages, sample, max_tokens=8000, retries=5):
    """One sampled answer from a reasoning judge, reasoning on, provider-default
    temperature. Cached per sample index (key 'RS1'). Returns text, reasoning length, usage."""
    base, api_key, name, prov = resolve(model)
    pin = os.environ.get("OPENROUTER_PROVIDER") or None
    key = hashlib.sha256(json.dumps(["RS1", model, messages, sample, max_tokens, pin],
                                    sort_keys=True).encode()).hexdigest()
    db = _db()
    row = db.execute("SELECT v FROM kv WHERE k=?", (key,)).fetchone()
    if row:
        db.close(); return json.loads(row[0])
    payload = {"model": name, "messages": messages, "max_tokens": max_tokens}
    _openrouter_routing(payload, prov, True)
    throttle(prov)
    j = _post(base, api_key, payload, retries)
    if not j:
        db.close(); return None
    msg = j["choices"][0].get("message") or {}
    out = {"text": msg.get("content"), "reasoning_chars": len(msg.get("reasoning") or ""),
           "finish_reason": j["choices"][0].get("finish_reason"), "usage": j.get("usage"),
           "served_model": j.get("model"), "provider": j.get("provider")}
    db.execute("INSERT OR REPLACE INTO kv VALUES (?,?)", (key, json.dumps(out)))
    db.commit(); db.close()
    return out

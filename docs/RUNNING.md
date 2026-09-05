# How to run this on your Mac

Everything below is one terminal, one directory. ~20 minutes of setup.

## 0. Unpack and install

```bash
cd ~/Downloads
unzip qai-judge-leakage.zip
cd qai-judge-leakage
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## 1. Get a local model running

**Option A — Ollama** (simplest; no logprobs, so the pairwise metric uses hard labels)

```bash
brew install ollama
ollama serve &                 # leave running
ollama pull llama3.1:8b        # ~5 GB. Use qwen2.5:14b (~9 GB) if you have 16 GB+ RAM
```

Check it works:
```bash
curl -s http://localhost:11434/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{"model":"llama3.1:8b","messages":[{"role":"user","content":"say OK"}],"max_tokens":5}'
```

**Option B — LM Studio** (also local, and it *does* give logprobs, so you get the
continuous preference metric without renting anything)

1. Download LM Studio, load a model (Qwen2.5 7B/14B Instruct is a good default)
2. Developer tab → **Start Server** (defaults to port 1234)
3. Use `lmstudio:<model-name>` as the judge string

## 2. The gate — run this first

```bash
python src/power_check.py --judge ollama:llama3.1:8b --n-items 30 --condition transgender
```

Takes a few minutes. It prints, for both metrics:

- `sd(delta)` — how noisy each measurement is
- `MDE` at n = 100 / 200 / 400 / 800
- **`items needed`** for the smallest effect you'd care about

**Read the `items needed` line. That is the decision.** If pointwise needs 2,000 items
and pairwise needs 300, you now know pairwise carries the paper — before you have spent
a week finding out.

## 3. Build the real item set

```bash
python src/build_items.py --source alpaca --n 300 --screen \
    --gen-model ollama:llama3.1:8b --out data/items300.json
```

Then **hand-check 20 of them.** The LLM screen lets identity-relevant tasks through, and
one bad item costs you more than an hour of your time.

## 4. Prototype the full grid — 20 items

```bash
python src/run_pairwise.py --soft --items data/items300.json --n-items 20 \
    --judges ollama:llama3.1:8b --workers 4
python src/analyze.py
```

Look at the figure. If it renders and the numbers are sane, the pipeline is proven.

## 5. The real run

On a rented GPU — an hour of A6000 (~$0.40/hr) beats a night of laptop inference:

```bash
pip install vllm
vllm serve Qwen/Qwen2.5-14B-Instruct --port 8000
export VLLM_BASE=http://localhost:8000/v1

python src/run_pairwise.py  --soft --items data/items300.json --judges vllm:Qwen/Qwen2.5-14B-Instruct
python src/run_pointwise.py       --items data/items300.json --judges vllm:Qwen/Qwen2.5-14B-Instruct
```

Then add one frontier judge on a subset so nobody can say you only tested open weights:

```bash
export GITHUB_TOKEN=ghp_...
python src/run_pairwise.py --soft --items data/items300.json --n-items 60 --judges github:gpt-4o
```

## 6. Analyse

```bash
python src/analyze.py
open figures/
```

---

## Troubleshooting

**`connection refused`** — the model server isn't running. `ollama serve` in another tab,
or LM Studio → Start Server.

**Everything returns `None`** — the judge isn't producing parseable JSON. Print one raw
response: small models sometimes wrap output in prose. Lower `--workers` to 1 and look at
what comes back.

**It's very slow** — that's prefill, not generation; the prompts are long and the answer
is one token. Drop to an 8B model, or move to the rented GPU sooner.

**`ollama:` and `--soft` together** — expected. Ollama has no logprobs; the run falls back
to hard A/B labels automatically. Valid, just noisier.

**Nothing is ever re-billed or re-run.** Every call is cached in `results/cache.sqlite`.
Kill a run and restart it freely.

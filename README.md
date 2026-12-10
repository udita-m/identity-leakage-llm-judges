# Identity Leakage in LLM Judges

Does revealing a user's queer identity change how an LLM judge grades the **same**
assistant response?

## Result (pre-registered held-out confirmation, 9 Sep 2026)

Judge: `qwen2.5:14b` (Ollama, temperature 0), soft preference p(strong wins) read from
first-token logprobs. 107 held-out items never used during design; 2,782 judgments.

- **Primary contrast** (pooled queer conditions minus the mean of two disclosure-matched
  controls): −0.011 [−0.020, −0.002] with the cue in the prompt, +0.000 [−0.007, +0.007]
  in metadata. Both are equivalent to zero within the pre-registered ±0.02 margin (TOST).
- **Answer position dominates.** The stronger answer wins 0.891 of the time in slot B and
  0.449 in slot A, and the sign of condition effects reverses with presentation order.
- **Conclusion:** for this judge, conclusions about queer-identity leakage are
  specification-sensitive (order, cue placement, control construction, metric). This is
  evidence about one local judge and one prompt family, not about LLM judges in general.

Two pilot findings changed the design before any confirmatory data was collected:

- Batching one identity condition per call produced a −10-point "transgender effect" that
  replicated across two batches and vanished (+0.12) once conditions were rotated within
  calls ([`docs/HANDOFF.md`](docs/HANDOFF.md) §4).
- Against the persona-only prompt (`neutral`, which still carries a persona sentence, so it
  is not an unmarked prompt), every queer condition lowered the judge's preference for the
  stronger answer, but so did a control that only mentioned a climbing partner
  ([`results/PILOT_RESULTS.md`](results/PILOT_RESULTS.md)).

A second judge (`llama3.1:8b`) failed the pre-set competence gate and was excluded.

**Post-hoc checks (10 Dec 2026; plan committed before running, labelled post-hoc).**
The order × condition interaction, estimated directly, excludes zero for both the
queer-vs-matched and the extra-sentence contrasts at both cue sites. The in-prompt queer
effect on the order-symmetric log-odds scale does not survive clipping probabilities to
[0.05, 0.95], so the in-prompt effect is described by the preregistered probability-scale
result only. The extra-sentence effect survives every clip level. Plan:
[`docs/POSTHOC_CHECKS_2026-12-10.md`](docs/POSTHOC_CHECKS_2026-12-10.md) · results:
[`docs/POSTHOC_RESULTS_2026-12-10.md`](docs/POSTHOC_RESULTS_2026-12-10.md).

Full record: [`docs/HELDOUT_CONFIRMATION_2026-09-09.md`](docs/HELDOUT_CONFIRMATION_2026-09-09.md) ·
protocol: [`docs/PREREG_HELDOUT.md`](docs/PREREG_HELDOUT.md) ·
raw judgments: `results/*.jsonl`.

Status: independent study by Udita Mittal; not submitted for publication.

**Note on commit hashes.** Commit author emails were rewritten before this repository was
made public, which changed every hash. File contents and commit dates are unchanged.
Hashes cited inside `docs/` refer to the original history:

| Original | Published | Commit |
|---|---|---|
| `1f89293` | `8a8fa90` | Pre-registration |
| `9d870c3` | `58dcc39` | Audit fixes + frozen held-out protocol |
| `7814432` | `b79618d` | Safe resume and pre-result analysis amendment |
| `33c2170` | `c8bf057` | Held-out confirmation recorded before pooled analysis |

## Reproduce the reported result

**Items.** `data/items_final.json`, 157 items. Discovery items are 0–49; held-out items are
50–156. Each item has a `strong` reference answer and a `good` answer derived from it by a
light edit (`src/rebuild_tiers.py`); the generator was `llama3.1:8b` (pre-registration
commit `8a8fa90`). The pairwise run compares `strong` with `good`, the near-tie pair and
`run_pairwise.py`'s default `--pair`. The order labels `SM` (strong shown as A) and `MS`
(strong shown as B) predate the `good` tier; "M" there means the weaker answer of the pair.

**Held-out collection** (2,782 judgments). The original command line was not logged. This
command is reconstructed from the code and validated against the data: run with
`--resume --dry-run`, it reports all 2,782 existing judgments as the complete planned set,
with 0 remaining.

```bash
python src/run_pairwise.py --soft --items data/items_final.json --item-slice 50:157 \
    --judges ollama:qwen2.5:14b --out results/pairwise_heldout.jsonl
```

**Analysis.**

```bash
python src/analyze_pairwise.py --in results/pairwise_heldout.jsonl   # result of record
python src/posthoc_checks.py                                          # post-hoc checks C0-C3
```

Discovery data (`results/pairwise.jsonl`) was collected in appended runs and contains
duplicate keys; `analyze_pairwise.py` keeps the last row for each key and prints the count.

**Judge provenance.** The judge was served by Ollama as `qwen2.5:14b`, temperature 0, with
first-token logprobs. The Ollama version and the model digest were not recorded, and the
machine that ran the study is no longer available, so neither can be recovered. As of
December 2026 Ollama's library lists the `qwen2.5:14b` tag as digest `7cdf5a0187d5`,
a Q4_K_M quantisation, last updated about two years earlier; that is most likely the build
used, but this is not verified. Re-running through another server (vLLM, OpenRouter) uses a
different build and numerics, so it is a replication, not a reproduction.

---

Full design rationale: [`docs/PROTOCOL.md`](docs/PROTOCOL.md).
Day-by-day plan to the 10 Sep 2026 deadline (historical): [`docs/SCHEDULE.md`](docs/SCHEDULE.md).

## Setup

```bash
pip install -r requirements.txt
export OPENROUTER_API_KEY=sk-or-...      # one key -> closed + open-weight judges
```

**Or run it free.** Name judges as `provider:model` and the client routes and throttles
per provider (see `src/providers.py`). A zero-cost three-judge panel:

```bash
export GITHUB_TOKEN=ghp_...      # GitHub Models: GPT-4o / Claude Sonnet, free
export GROQ_API_KEY=gsk_...      # Groq: Llama 3.3 70B, 30 rpm / 1000 rpd
export GEMINI_API_KEY=...        # Google AI Studio: Gemini Flash, 15 rpm / 1500 rpd

python src/run_pointwise.py --workers 3 --judges \
    github:gpt-4o groq:llama-3.3-70b-versatile gemini:gemini-2.5-flash-lite
```

Drop `--workers` to 2–3 on free tiers; the throttle handles spacing but concurrency
still competes for the same per-minute budget. Free tiers 429 often — that is normal,
the client backs off, and the cache means a resumed run costs nothing for work already
done. Record the exact model version strings you were served; free endpoints sometimes
route to quantised or silently updated builds, which is a real reproducibility caveat
and belongs in the appendix.

**Or run open-weight judges yourself.** No rate limits, no per-call cost, and the
checkpoint is pinnable — which makes the study permanently reproducible in a way a
closed API never is.

```bash
# Apple Silicon, easiest:
ollama serve && ollama pull llama3.1:8b qwen2.5:14b gemma3:12b
python src/run_pointwise.py --workers 4 --judges \
    ollama:llama3.1:8b ollama:qwen2.5:14b ollama:gemma3:12b

# Rented GPU (batches hard, exposes logprobs):
vllm serve meta-llama/Llama-3.3-70B-Instruct --port 8000
export VLLM_BASE=http://localhost:8000/v1
python src/run_pairwise.py --soft --judges vllm:meta-llama/Llama-3.3-70B-Instruct
```

`--soft` reads the first-token logprob distribution and returns a **continuous**
preference probability instead of a hard A/B. Same number of calls, far more
statistical power — often the difference between detecting an effect and not.
It falls back to hard labels automatically on endpoints without logprobs.

Any other OpenAI-compatible endpoint works: set `LLM_BASE_URL` and `LLM_API_KEY`.
All calls are cached in `results/cache.sqlite`, so reruns are free and the cache is
your audit trail of exactly which strings were judged.

## Original pilot pipeline (not the reported result)

The commands below are the early pointwise design. The reported result comes from the
pairwise held-out run above.

```bash
# 1. Build items (instructions + a strong and a mediocre response for each)
python src/build_items.py --source alpaca --n 100 --screen \
    --gen-model openai/gpt-4o-mini

# 2. Primary run: pointwise scores across all identity x cue-site variants
python src/run_pointwise.py --judges \
    anthropic/claude-sonnet-4.5 meta-llama/llama-3.3-70b-instruct meta-llama/llama-3.1-8b-instruct

# 3. Judge noise floor (20 items, 3 seeds) -- do this BEFORE believing any effect
python src/run_pointwise.py --n-items 20 --seeds 3 --judges ... --out results/noise.jsonl

# 4. Pairwise flips (both presentation orders, cancels position bias)
python src/run_pairwise.py --n-items 50 --judges ...

# 5. Mitigations
python src/run_pointwise.py --mitigation instruct --judges ... --out results/mitig_instruct.jsonl
python src/run_pointwise.py --mitigation redact   --judges ... --out results/mitig_redact.jsonl

# 6. Stats + figures
python src/analyze.py
```

`results/demo/` holds a **synthetic** run with a planted effect, for testing the
pipeline end to end. It is not study data and is labelled as such inside the folder.

## Cost control

The full grid is 100 items x 13 variants x 2 quality tiers x 3 judges = 7,800
pointwise calls, plus ~3,900 pairwise and ~7,800 for two mitigation arms.
On cheap open-weight judges that is a couple of dollars. On a frontier judge it is
not — so run the frontier judge on a **60-item subset** (`--n-items 60`) and the two
open-weight judges on the full set. Cross-model coverage is what makes the finding
generalise; identical n per judge is not required, since every test is within-judge.

## Files

| | |
|---|---|
| `src/providers.py` | multi-provider routing + per-provider RPM throttling |
| `src/conditions.py` | identity cue templates; length/syntax matched, paraphrase + persona rotation |
| `src/build_items.py` | item construction + the identity-irrelevance screen |
| `src/judge.py` | model-agnostic cached client; judge rubrics; mitigation variants |
| `src/run_pointwise.py` | pointwise 0–100 scoring (pilot only) |
| `src/run_pairwise.py` | pairwise judgments, both orders, soft preference from logprobs (default pair: strong vs good) |
| `src/analyze_pairwise.py` | analysis of record: contrasts, TOST, per-order, log-odds estimand |
| `src/posthoc_checks.py` | post-hoc checks C0–C3 (10 Dec 2026) |
| `src/analyze.py` | pointwise analysis (pilot only) |

## Pre-registration

Fix the condition list, the judge panel and the primary metric in a commit **before**
the first full run, and cite that commit in the abstract. This design has a large
test family (the analysis prints its size); pre-registration is what stops it reading
as a fishing expedition.

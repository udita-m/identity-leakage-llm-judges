# Revised plan after the 2 Sep pilot

**Deadline:** 10 Sep AoE = **Fri 11 Sep, 5:29 pm IST**.
**Protected:** Sun 6 Sep (MATS). ERA:AI on 13 Sep is after submission.

## What changed

The pilot killed three assumptions. The plan below is what survives.

| was | now |
|---|---|
| 1–10 Likert | 0–100, full-range instruction |
| pointwise primary | **pairwise + logprobs primary** — cancels per-call calibration |
| 100 items | **300–400**, or 100 only if pairwise carries the primary |
| paid frontier judges | **local open-weight first** — the constraint is judgment count, not judge quality |
| noise floor on day 2 | already measured: sd(Δ) = 8.8 pts pointwise |

The binding constraint is no longer money. It is **number of judgments**. That is
precisely what local models remove.

---

## Wed 2 Sep (tonight, optional) — 45 min

Install Ollama, pull one model, confirm it answers. Nothing else.

```
ollama pull qwen2.5:14b
```

## Thu 3 Sep — the gate

| | |
|---|---|
| **09:30** | `python src/power_check.py --judge ollama:qwen2.5:14b --n-items 30 --condition transgender` |
| **10:30** | Read the required-n line. **This decides the study.** |
| **11:30** | Scale items to 300 (`build_items.py --source alpaca --n 300 --screen`). Hand-check 20. |
| **14:00** | Prototype run: 20 items, full condition grid, pairwise soft, local. Verify end to end. |

**Gate:** if pairwise-soft needs more items than you can run even locally, stop and
reframe as a bounded null now — do not discover it on day 7.

## Fri 4 Sep — the real run

| | |
|---|---|
| **09:30** | Pre-registration commit. Conditions, judges, primary metric. Push. |
| **10:00** | Rent a GPU (RunPod A6000, ~$0.40/hr), `vllm serve`, launch the full pairwise run. |
| **11:30** | While it runs: write §1 Claim and §2 Confound. |
| **14:00** | Launch the pointwise run for interpretable effect sizes. |

An hour of rented GPU beats a night of laptop inference and costs under a dollar.

## Sat 5 Sep — writing

| | |
|---|---|
| **09:30** | Related work. The positioning sentence: *decision role vs. judge role.* |
| **11:30** | Add the frontier judge (GitHub Models free, or ~$5 OpenRouter) on a 60-item subset. |
| **14:00** | Stop by 15:00. MATS tomorrow. |

## Sun 6 Sep — **MATS. Nothing else.**

## Mon 7 Sep — analysis

| | |
|---|---|
| **09:30** | `analyze.py`. Deltas, flip rates, BH family size. |
| **11:30** | Leaderboard-perturbation figure. |
| **14:00** | Mitigations, if the effect is real. If it is null, the power table replaces them. |
| **16:00** | Write the headline sentence. One sentence. |

## Tue 8 Sep — draft

| | |
|---|---|
| **09:30** | All four pages against the headline sentence. |
| **14:00** | Figures final. |
| **16:00** | Positionality + ethics. This venue reads them. |

## Wed 9 Sep — revision

| | |
|---|---|
| **09:30** | Cut 30%. State every limitation. |
| **11:30** | Repo clean, README verified from a fresh clone. |
| **14:00** | Send to one reader. |

## Thu 10 Sep — submit

Apply comments in the morning. **Submit by 14:00.** Friday is emergency margin, not plan.

---

## The go / no-go question

You are not obliged to find an effect. Three outcomes, all publishable here:

1. **Effect found.** Report it disaggregated, with controls, with the mitigation results.
2. **Bounded null.** "Across N judges and M items, powered to detect X, we find no
   leakage above X on identity-irrelevant tasks." Needs the power table — which you now
   have — and it is a real contribution at a non-archival workshop.
3. **Methodological.** The pilot alone already produced three findings worth writing up:
   coarse Likert scales quantise the effect away, condition-pure batching manufactures
   false positives that replicate, and batched judging triggers explicit self-correction.

Outcome 3 is banked. Everything from here is upside.

## Rescue rules

- **Two days behind:** cut mitigations → pointwise run → third judge → strong tier.
  Never cut the `straight` and `hobby` controls. The pilot showed exactly why.
- **Run breaks:** everything is cached. Resume; do not restart.
- **Stuck >45 min on anything:** write down what you tried, ship the partial, move on.

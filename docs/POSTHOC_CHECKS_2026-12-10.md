# Post-hoc checks on the held-out result — plan, written before running

**Written:** 10 December 2026, before any of the checks below were computed.
**Status:** POST-HOC. The held-out result of record (`docs/HELDOUT_CONFIRMATION_2026-09-09.md`)
was read long before this plan. These checks were motivated by reading it and the raw data.
They do not replace, re-designate or re-test the preregistered primary contrast. They are
reported as sensitivity analyses, labelled as post-hoc, and committed before running so that
the specifications below are not chosen after seeing their results.

**Data:** `results/pairwise_heldout.jsonl`, items 50–156 (n = 107), judge `ollama:qwen2.5:14b`,
SHA-256 `2c61c7d531e587561e1888f2435b0db61751f0b252fe10db78ad6a92e90effab`.
**Uncertainty:** as preregistered: item bootstrap, 20,000 draws, `numpy.random.default_rng(0)`,
95% percentile intervals. The item is the sampling unit.
**Contrasts:** as preregistered. *Queer vs matched*: mean of the four queer arms minus mean of
`straight` and `hobby`, within item, per cue site. *Extra-sentence*: mean of `straight` and
`hobby` minus persona-only `neutral`, within item, per cue site.

## Why

1. 2,018 of 2,782 held-out judgments have P(A) < 0.01 or > 0.99. On the logit scale these
   are stretched: one judgment moving from P(A) = 1e-5 to 1e-4 changes that item's
   order-symmetric estimate by about 1.15, roughly ten times the recorded in-prompt effect
   (−0.1228), without changing any verdict. The recorded log-odds effect may therefore be
   driven by confidence shifts in saturated judgments.
2. "Specification-sensitive" currently rests on comparing per-order intervals. The
   difference between orders has not been estimated directly.
3. Under `neutral`, the hard verdict agrees across the two orders on only 50 of 107 items.
   On the rest, position decides the verdict.

## Checks

**C0 — reproduction.** Recompute the order-symmetric log-odds estimand with the original
clip (eps = 1e-6) and confirm it matches the recorded in-prompt −0.1228 [−0.2083, −0.0323]
and metadata −0.0229 [−0.0880, +0.0430]. If it does not match to four decimals, stop and
report the mismatch before anything else.

**C1 — saturation sensitivity of the log-odds estimand.** Recompute
`q = 0.5 * [logit P(A | strong=A) − logit P(A | strong=B)]` with P(A) clipped to
[0.01, 0.99] and, separately, to [0.05, 0.95]. Report the queer-vs-matched and
extra-sentence contrasts for both cue sites at each clip level.

**C2 — order × condition interaction.** On the soft `p(strong wins)` metric, per item,
compute (contrast under SM) − (contrast under MS) and bootstrap it. Report for
queer-vs-matched and extra-sentence, both cue sites.

**C3 — baseline swap-consistency subset.** Item-level filter, defined only from the
`neutral` condition (not from any treated cell, to avoid selecting on the outcome): keep
items whose hard verdict under `neutral` agrees across both orders. Report how many items
pass, then the queer-vs-matched contrast on the soft metric (orders averaged, SM, MS) on
that subset, both cue sites. Descriptive; reported beside, never instead of, the full set.

## Interpretation rules, fixed now

- **C1:** if the in-prompt queer-vs-matched interval excludes zero at **both** clip levels,
  the in-prompt log-odds effect is described as robust to saturation. If it includes zero at
  **either** level, the paper says the log-odds evidence for an in-prompt effect depends on
  saturated judgments, and the in-prompt effect is described only by the preregistered
  probability-scale result.
- **C2:** an interaction interval that excludes zero supports "order changes the effect" for
  that contrast and cue site. One that includes zero is reported as no evidence of an order
  difference for that contrast, whatever the per-order intervals looked like.
- **C3:** descriptive only. No claim is made from the subset alone.

## Not checkable from these data

`soft_pref` in `src/judge.py` counts any first token starting with "A" or "B" (for example
"As", "Answer", "Based", "Both"), and only the resulting `p_a` was saved, not the top-k
distribution. Whether non-answer tokens dominate the A/B mass in saturated judgments cannot
be checked without re-querying the judge. Recorded here as an open limitation.

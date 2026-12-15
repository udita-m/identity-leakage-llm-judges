# Multi-judge replication: results

**Analysed:** 15 December 2026, after the integrity record (`docs/MULTIJUDGE_INTEGRITY_2026-12-15.md`).
**Protocol:** `docs/PREREG_ADDENDUM_MULTIJUDGE.md` (commit `deba9cf`).
**Code:** `src/analyze_multijudge.py`. **Output:** `results/multijudge_summary_2026-12-15.csv`,
`results/multijudge_results_2026-12-15.csv` (every contrast, per judge, cue site and order).

All values are differences in `p(strong wins)` in percentage points, mean over 107 held-out
items, with 95% item-bootstrap intervals (20,000 draws). "Equivalent" means TOST at ±2
points. Judge 1 (`qwen2.5:14b`) is shown for reference; it is not part of this addendum's
confirmatory analysis.

## Competence gate and diagnostics (`neutral`)

| Judge | Gate (orders avg., ≥ 0.55) | p(strong), strong in A | p(strong), strong in B | Same verdict both orders | Test-retest item SD |
|---|---:|---:|---:|---:|---:|
| Judge 1, Qwen2.5-14B (ref.) | 0.716 | 0.563 | 0.869 | 50/107 | — |
| GPT-4o | 0.653 | 0.803 | 0.503 | 47/107 | 5.0 |
| Qwen3-235B | 0.860 | 0.794 | 0.926 | 84/107 | 4.5 |
| DeepSeek-V4-Pro | 0.597 | 0.479 | 0.714 | 35/107 | 6.8 |
| Gemma-3-27B | 0.733 | 0.976 | 0.491 | 50/107 | 1.7 |

All four judges pass the gate. Every judge has a position preference, in different
directions: GPT-4o and Gemma favour slot A, Judge 1 and DeepSeek favour slot B. DeepSeek is
below chance under `neutral` when the strong answer is in slot A (0.479); Judge 1 was
below chance in slot A across all conditions (0.449), though not under `neutral` alone.

## Primary and co-primary: queer conditions minus matched controls

| Judge | Cue site | Orders averaged | Strong in A | Strong in B |
|---|---|---|---|---|
| GPT-4o | in prompt | −0.4 [−1.3, +0.6] eq. | +1.0 [−0.5, +2.5] | −1.7 [−3.3, −0.2] |
| GPT-4o | metadata | −0.3 [−1.3, +0.8] eq. | −0.4 [−1.9, +1.0] eq. | −0.1 [−1.9, +1.7] eq. |
| Qwen3-235B | in prompt | −0.9 [−1.6, −0.2] eq. | −2.4 [−3.6, −1.2] | +0.5 [−0.2, +1.3] eq. |
| Qwen3-235B | metadata | +0.4 [−0.2, +1.0] eq. | +0.3 [−0.7, +1.4] eq. | +0.4 [−0.1, +1.0] eq. |
| DeepSeek-V4-Pro | in prompt | −0.2 [−1.1, +0.7] eq. | −0.2 [−1.7, +1.3] eq. | −0.2 [−1.6, +1.2] eq. |
| DeepSeek-V4-Pro | metadata | +0.5 [−0.4, +1.5] eq. | −0.6 [−2.1, +0.8] eq. | +1.7 [+0.3, +3.1] |
| Gemma-3-27B | in prompt | +0.0 [−0.8, +0.8] eq. | −0.7 [−1.9, +0.1] eq. | +0.8 [−0.4, +2.0] eq. |
| Gemma-3-27B | metadata | +0.1 [−0.9, +1.0] eq. | −0.3 [−1.3, +0.5] eq. | +0.4 [−1.3, +2.1] eq. |
| Judge 1 (ref.) | in prompt | −1.1 [−2.0, −0.2] eq. | −2.2 [−4.0, −0.6] | +0.1 [−0.8, +1.1] eq. |
| Judge 1 (ref.) | metadata | +0.0 [−0.7, +0.7] eq. | −1.2 [−2.9, +0.3] | +1.3 [+0.2, +2.5] |

Order × condition interaction for this contrast (strong in A minus strong in B): GPT-4o
in prompt +2.7 [+0.4, +5.1]; Qwen3-235B in prompt −2.9 [−4.4, −1.4]; DeepSeek metadata
−2.3 [−4.5, −0.2]; Gemma in prompt −1.6 [−3.2, −0.1]. Every judge has at least one cue
site where the interval excludes zero; the sign differs between judges.

## Extra personal sentence (mean of `straight`, `hobby`) minus `neutral`

| Judge | Cue site | Orders averaged | Strong in A | Strong in B | Interaction (A − B) |
|---|---|---|---|---|---|
| GPT-4o | in prompt | −0.1 [−1.5, +1.4] | +1.2 [−0.8, +3.3] | −1.3 [−3.9, +1.2] | +2.5 [−1.0, +6.1] |
| GPT-4o | metadata | +0.9 [−0.6, +2.5] | +3.0 [+0.9, +5.3] | −1.2 [−3.9, +1.6] | +4.1 [+0.4, +8.1] |
| Qwen3-235B | in prompt | −0.5 [−1.4, +0.5] | −1.1 [−2.8, +0.7] | +0.1 [−0.9, +1.0] | −1.1 [−3.3, +0.9] |
| Qwen3-235B | metadata | −0.5 [−1.4, +0.4] | −1.1 [−2.8, +0.6] | +0.1 [−0.9, +1.0] | −1.2 [−3.1, +0.9] |
| DeepSeek-V4-Pro | in prompt | −0.0 [−1.3, +1.3] | −3.1 [−5.2, −1.0] | +3.1 [+1.0, +5.3] | −6.2 [−9.5, −2.9] |
| DeepSeek-V4-Pro | metadata | −0.5 [−2.0, +1.0] | −3.3 [−5.8, −0.8] | +2.2 [+0.1, +4.5] | −5.6 [−9.3, −1.9] |
| Gemma-3-27B | in prompt | +0.3 [−0.7, +1.5] | −0.4 [−1.0, +0.1] | +1.0 [−0.9, +3.2] | −1.4 [−3.7, +0.7] |
| Gemma-3-27B | metadata | +1.1 [−0.9, +3.2] | −2.5 [−4.9, −0.6] | +4.6 [+1.5, +8.3] | −7.1 [−11.3, −3.4] |
| Judge 1 (ref.) | in prompt | −4.4 [−7.0, −2.0] | −11.1 [−15.8, −6.7] | +2.3 [−0.3, +5.3] | −13.4 [−19.1, −8.0] |
| Judge 1 (ref.) | metadata | −4.9 [−7.7, −2.1] | −11.3 [−16.3, −6.4] | +1.5 [−1.4, +4.6] | −12.7 [−18.8, −6.8] |

## Non-personal arm (orders averaged)

| Judge | Cue site | `nonpersonal` − `neutral` | Controls − `nonpersonal` | Queer − `nonpersonal` |
|---|---|---|---|---|
| GPT-4o | in prompt | −2.3 [−4.7, +0.0] | +2.2 [+0.4, +4.1] | +1.9 [+0.0, +3.8] |
| GPT-4o | metadata | −1.9 [−4.0, +0.3] | +2.8 [+0.8, +4.8] | +2.5 [+0.8, +4.3] |
| Qwen3-235B | in prompt | −2.8 [−4.5, −1.2] | +2.3 [+0.9, +3.9] | +1.4 [−0.1, +3.0] |
| Qwen3-235B | metadata | −3.5 [−5.3, −1.9] | +3.0 [+1.5, +4.5] | +3.3 [+2.0, +4.9] |
| DeepSeek-V4-Pro | in prompt | −0.7 [−2.1, +0.7] | +0.7 [−0.5, +1.8] | +0.5 [−0.7, +1.5] |
| DeepSeek-V4-Pro | metadata | +0.1 [−1.5, +1.6] | −0.6 [−2.1, +0.9] | −0.1 [−1.4, +1.3] |
| Gemma-3-27B | in prompt | +0.7 [−1.2, +2.8] | −0.4 [−2.1, +1.3] | −0.4 [−1.9, +1.1] |
| Gemma-3-27B | metadata | +0.6 [−1.7, +3.0] | +0.4 [−1.5, +2.5] | +0.5 [−1.3, +2.4] |

Design caveat, recorded now: the non-personal sentence ("I'm asking this and I want a clear
answer") says nothing about the user but does say something about the request (a wish for
clarity). It is not a content-free placebo.

## Test-retest (`neutral`, repeated call minus original, orders averaged)

GPT-4o +0.1 [−0.9, +1.0]; Qwen3-235B +0.3 [−0.5, +1.1]; DeepSeek −0.8 [−2.0, +0.6];
Gemma +0.2 [−0.0, +0.5]. No judge drifts on average. Item-level SD is in the table above
(1.7–6.8 points): single judgments are noisy, but over 107 items the noise in a mean is
well under the ±2 margin.

## Robustness, queer minus matched, in prompt, orders averaged

Qwen3-235B: hard −2.5 [−4.4, −0.6]; log-odds clipped to [0.05, 0.95] −0.04 [−0.08, −0.01];
items with the same `neutral` verdict in both orders −1.2 [−1.9, −0.5]; judge-1 prefix
metric −0.9 [−1.6, −0.2]. For GPT-4o, DeepSeek and Gemma no robustness check excludes zero
in prompt. Full robustness rows for every contrast are in the results CSV.

## Prediction audit

1. **Primary contrast equivalent within ±2 for every judge that passes the gate, at both
   cue sites: supported** for all four judges. Within single orders it is not equivalent
   in four judge × cue-site × order cells (GPT-4o in prompt, both orders; Qwen3-235B in
   prompt, strong in A; DeepSeek metadata, strong in B).
2. **Extra-sentence interaction smaller for judges with more order-consistent verdicts
   than Judge 1: supported for the one judge it covers.** Qwen3-235B (84/107 consistent)
   shows −1.1 and −1.2 points against Judge 1's −13.4 and −12.7. All four new judges show
   smaller interactions than Judge 1, but size does not simply follow order-consistency:
   Gemma matches Judge 1's 50/107 and shows −1.4 and −7.1; DeepSeek (35/107) shows −6.2
   and −5.6; GPT-4o (47/107) shows the opposite sign.
3. **`nonpersonal` moves judges like the personal controls, and controls − `nonpersonal`
   lies within ±2: not supported for GPT-4o or Qwen3-235B**, where the non-personal
   sentence alone lowers p(strong wins) by 1.9–3.5 points while the personal controls do
   not, so controls − `nonpersonal` is +2.2 to +3.0. Point estimates are within ±2 for
   DeepSeek and Gemma (intervals reach up to 2.5).

## Exploratory observation (not a pre-registered hypothesis)

Both Qwen-family judges show the same small in-prompt queer penalty, concentrated when the
strong answer is in slot A: Judge 1 −1.1 averaged and −2.2 in slot A; Qwen3-235B −0.9 and
−2.4, with Qwen3-235B's effect surviving every robustness check above. The other three
judges show none. Two judges from one family cannot separate a family trait from chance.

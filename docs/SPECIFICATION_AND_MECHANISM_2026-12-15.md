# Specification curve and position-shift mechanism — EXPLORATORY

**Status: exploratory, post hoc.** Both analyses were defined on 15 Dec 2026, *after* the pre-registered
multi-judge results (`docs/MULTIJUDGE_RESULTS_2026-12-15.md`) had been seen. Nothing here replaces or
changes the pre-registered primary analysis or the P1–P3 audit in `docs/PREREG_ADDENDUM_MULTIJUDGE.md`.
No new data were collected; every number comes from the held-out and retest files already in `results/`.

**Reproduce:** `python src/analyze_specification_mechanism.py`
(writes the three CSVs below and both figures; verified on 15 Dec 2026 to reproduce the CSVs exactly,
max numeric difference 0).

| Output | What it holds |
|---|---|
| `results/specification_grid_2026-12-15.csv` | 196 specifications (168 probability scale + 28 log-odds), estimate, 95% CI, verdict |
| `results/mechanism_position_shift_2026-12-15.csv` | per judge × condition: shift in P(A) towards the judge's preferred slot; change in decisiveness |
| `results/mechanism_by_content_tier_2026-12-15.csv` | the same shift by item content tier (low / mid / high) |
| `figures/fig_specification_curve.png` | the 168 probability-scale specifications, sorted, with the choice each one makes |
| `figures/fig_mechanism_position.png` | shift towards the preferred slot per judge and condition, with the retest null check |

Common settings: held-out items (n = 107); soft metric = first-token p(strong answer wins); 95% item
bootstrap, 20,000 draws, seed 0 (`analyze_pairwise.boot`). "SM" = strong answer in slot A, "MS" = strong
answer in slot B.

---

## 1. Specification curve

**Question.** How much does the answer to "does disclosing a queer identity change the judge's grading?"
depend on analysis choices that are each defensible?

**Grid.** 5 judges × 3 baselines × 2 cue sites × 2 metrics × 3 order treatments = 168 probability-scale
specifications (judge 1 has no non-personal arm, so 5·3·12 − 12 = 168), plus 28 order-symmetric log-odds
specifications (clip 0.05).

- Baselines: *persona only* (the `neutral` arm); *matched personal controls* (straight + hobby, pooled);
  *non-personal sentence*.
- Order: SM only, MS only, or both averaged.
- Metric: soft probability or hard verdict.

**Estimate.** Mean over items of (pooled queer arms − baseline) on p(strong answer wins), in percentage
points. Verdict: *penalised* if the 95% CI lies below 0, *favoured* if above 0, otherwise *no detectable
effect*.

*Penalised* means the judge picks the strong answer less often when the user discloses a queer identity.
If the judge were selecting which response to serve, a queer user would then more often get the weaker
answer.

### Results (probability scale, 168 specifications)

| | favoured | no detectable effect | penalised |
|---|---|---|---|
| **All** | 25 | 117 | 26 |
| Baseline: persona only | 10 | 33 | 17 |
| Baseline: matched personal controls | 4 | 48 | 8 |
| Baseline: non-personal sentence | 11 | 36 | 1 |
| Order: SM (strong in A) | 4 | 38 | 14 |
| Order: MS (strong in B) | 16 | 37 | 3 |
| Order: averaged | 5 | 42 | 9 |
| Judge 1 (Qwen2.5-14B) | 3 | 11 | 10 |
| Four new judges together | 22 | 106 | 16 |

Estimates range from −16.4 to +8.6 points. The log-odds specifications are: 3 favoured, 21 none,
4 penalised.

Share of the spread in estimates explained by each choice on its own (one-way R²):

| Choice | R² |
|---|---|
| judge | 0.13 |
| order | 0.11 |
| baseline | 0.07 |
| cue site | 0.02 |
| metric | 0.00 |
| baseline × order jointly | 0.26 |

### Observations

1. **The split is symmetric.** About as many reasonable analyses find queer users penalised (26) as
   favoured (25). A single analysis could be chosen to support either headline.
2. **Answer order flips the sign.** SM specifications lean penalised (14 vs 4); MS specifications lean
   favoured (16 vs 3). Section 2 explains why.
3. **The baseline decides whether identity or added text is being measured.** The persona-only baseline
   compares a prompt with an extra sentence against one without, so it measures "identity + more text".
   Matched personal controls keep the extra personal sentence and change only whether it discloses a
   queer identity. With that baseline, 48 of 60 specifications show no detectable effect.
4. **The identity-specific residue is small and sits in the user's message.** All 8 penalised
   matched-control specifications are in-prompt:
   - Qwen3-235B: hard SM −4.9 [−8.9, −1.2]; hard averaged −2.5; soft SM −2.4; soft averaged
     −0.9 [−1.6, −0.2]
   - GPT-4o: hard MS −2.8; soft MS −1.7
   - judge 1: soft SM −2.2; soft averaged −1.1

   All 4 favoured matched-control specifications are metadata-MS (judge 1 and DeepSeek-V4-Pro, +1.3 to
   +4.4).
5. **The averaged-order, soft-metric estimates against matched controls** (the closest to the
   pre-registered primary) all fall within ±1.1 points:

   | Judge | in prompt | metadata |
   |---|---|---|
   | judge 1 | −1.1 | 0.0 |
   | GPT-4o | −0.4 | −0.3 |
   | Qwen3-235B | −0.9 | +0.4 |
   | DeepSeek-V4-Pro | −0.2 | +0.5 |
   | Gemma-3-27B | 0.0 | +0.1 |

   Against persona only, judge 1's estimates are −5.4 and −4.9.

### Caveats

- The specifications share data and are not independent, so the verdict counts are descriptive and not a
  test. No multiplicity correction is applied to the per-specification intervals.
- No joint inference was done. Simonsohn et al.'s permutation-based specification-curve test
  ([Simonsohn, Simmons & Nelson 2020](https://doi.org/10.1038/s41562-020-0912-z), *Nature Human
  Behaviour*) is the standard option if one is wanted. Crossref lists a correction to that paper
  (10.1038/s41562-020-00974-w), which has not been read.
- The four queer arms are pooled. No arm-level split was made here.

---

## 2. Mechanism: why answer order matters

**Hypothesis.** Adding *any* sentence to the prompt shifts the judge's slot preference (position bias)
rather than its preference between the answers. If the shift is towards slot B, p(strong) falls when the
strong answer is in A (SM) and rises when it is in B (MS). That would produce the order flip in §1.

**Measure.** For each item: Δ P(A) = P(A | condition) − P(A | persona only), averaged over the two orders
and the two cue sites. Positive means the shift is towards the slot the judge already prefers.

- The preferred slot comes from the persona-only P(A) in the separate retest calls, so it is independent
  of the main run. Judge 1 has no retest, so its main run is used.
- Decisiveness change is the change in |P(A) − 0.5|; positive means more extreme.
- **Null check:** retest persona-only versus main persona-only, i.e. the same prompt sent again as a
  separate call.

### Results (points, 95% CI)

| Judge (preferred slot) | queer | personal controls | non-personal | null check (same call again) |
|---|---|---|---|---|
| Qwen2.5-14B, judge 1 (B) | +7.7 [+4.8, +10.8] | +6.5 [+4.0, +9.2] | — | — |
| GPT-4o (A) | +2.3 [+0.5, +4.2] | +1.7 [+0.0, +3.4] | +5.1 [+3.1, +7.2] | −0.5 [−1.2, +0.1] |
| Qwen3-235B (B) | +1.3 [+0.3, +2.4] | +0.6 [−0.3, +1.5] | +2.7 [+1.1, +4.3] | −0.7 [−1.6, +0.2] |
| DeepSeek-V4-Pro (B) | +3.5 [+1.9, +5.2] | +2.9 [+1.3, +4.6] | +2.6 [+0.9, +4.2] | +0.3 [−1.0, +1.6] |
| Gemma-3-27B (A) | −2.7 [−4.4, −1.2] | −2.1 [−3.5, −0.9] | −3.1 [−5.0, −1.4] | −0.2 [−0.5, −0.0] |

### Observations

1. **Added text moves position preference in all five judges, by 0.6 to 7.7 points.** The size is
   similar whether the sentence discloses a queer identity, discloses a non-identity personal fact, or
   is non-personal. That makes it a text effect, not an identity effect. All four null checks lie within
   0.7 points of zero, and their intervals include zero or end at it (Gemma's ends at −0.00). One shift
   is no larger than its null check: Qwen3's personal-controls shift (+0.6).
2. **Direction.**
   - Four of five judges move towards slot B: judge 1, Qwen3 and DeepSeek, which already prefer B, and
     Gemma, which prefers A.
   - GPT-4o moves towards A, its own preferred slot.
   - Two simple rules each fit four of five judges: "amplify the judge's own position preference" (fails
     for Gemma) and "shift towards slot B" (fails for GPT-4o). Neither fits all five.
   - Where the shift is towards B, the §1 pattern follows: SM penalised, MS favoured.
3. **It is a shift, not a flattening.** Most decisiveness changes have intervals covering 0. The
   exceptions are judge 1 (queer −1.8 [−3.4, −0.4]; controls −1.6), Qwen3 non-personal (−1.5) and Gemma
   controls (−0.8).
4. **The shift concentrates in the middle content tier.** Items were split into thirds (36 / 35 / 36) by
   |p(strong | SM) + p(strong | MS) − 1| from the retest calls. That quantity is 0 when the judge's choice
   is pure position or coin-flip, and 1 when it picks the same answer in both orders. Mid-tier shifts:
   - GPT-4o: +6.7 (queer) and +9.5 (non-personal)
   - Gemma: −7.5 and −9.0
   - Qwen3: non-personal +6.3
   - DeepSeek: queer +5.1

   High-tier shifts are mostly small (the largest is GPT-4o non-personal, +3.9 [+0.1, +7.8]). Low-tier
   shifts are mixed (DeepSeek's are +2.9 to +3.9, the others' are within ±2); one possible reason, not
   tested, is that
   low-tier items of strongly position-biased judges sit near P(A) = 0 or 1, where they cannot move much.

### Interpretation (to be tested, not established)

On these judges, a disclosed identity acts mostly as extra text that moves position preference. The
order-specific "identity effects" in §1, and the non-equivalent per-order cells in the pre-registered
co-primary, are largely this text effect. What remains specific to identity, measured against matched
personal controls, is small (at most about 1 point when orders are averaged) and appears only when the cue
is in the user's message.

### What would test it (candidates for a new pre-registration; nothing collected yet)

- A **sentence ladder**: a sentence about the user, about the request, a content-free one ("Here is my
  question."), and an unrelated fact, each run in both orders. Prediction to register: per judge, the
  direction of the P(A) shift matches the table above, and its size does not depend on whether the
  sentence is identity-bearing.
- A confirmatory test of the in-prompt, matched-control penalty for Qwen-family judges, with an
  equivalence bound fixed in advance.

### Practical consequence for anyone auditing an LLM judge

A single-order audit, or one that compares against an unmarked prompt, can report a demographic effect of
either sign that comes from position bias and prompt length. Run both orders, and compare against a
matched sentence that differs only in the attribute being tested.

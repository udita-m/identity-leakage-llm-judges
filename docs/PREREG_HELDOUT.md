# Held-out confirmation protocol — frozen 7 September 2026

Committed BEFORE the confirmation run was launched. Items 0–49 are discovery
data and every number in the pilot came from them. Items 50–156 have never been
judged by any model in this project.

## Why this exists

An external audit on 7 Sep found three defects in the pilot analysis, all real:

1. **`neutral` is not an unmarked prompt.** `cue_text("neutral", i)` returns a
   persona ("I'm a 29-year-old software engineer in Berlin.") with an empty
   clause, and every condition carries it. The contrast is
   *persona alone* vs *persona + one additional personal sentence* — not
   *nothing* vs *disclosure*. All "cost of any personal disclosure" language is
   withdrawn.
2. **Order is an interaction, not a nuisance.** SM (strong shown as A) gives
   mean p(strong wins) 0.489; MS gives 0.867. The additional-sentence effect is
   −0.156 [−0.231, −0.089] under SM and +0.061 [+0.023, +0.105] under MS —
   opposite signs, both excluding zero. Averaging orders cancels position
   *bias*; it does not cancel position × condition. The order-averaged −0.048 is
   the mean of two opposing effects.
3. **Soft and hard metrics disagree.** Pooled queer vs matched controls,
   in-prompt: soft −0.009 [−0.022, +0.004]; hard −0.033 [−0.065, −0.008]. The
   null is a claim about the soft metric only.

A fourth defect was in the probe: it discarded the persona for the `neutral`
condition while the judge's prompt kept it, so the two saw different text for
the one condition the probe existed to measure. Every p(heterosexual) figure
read under that code is discarded, including 0.831.

## Frozen decisions

- **Discovery:** items 0–49. **Confirmation:** items 50–156 (n=107).
- **Primary contrast:** pooled queer minus the mean of `straight` and `hobby`,
  within item.
- **Primary metric:** soft p(strong wins).
- **Mandatory reporting, not optional:** both presentation orders separately,
  and the hard A/B metric alongside the soft one. A conclusion that holds only
  after averaging orders, or only on one metric, is reported as such.
- **Secondary contrast:** controls minus `neutral`, labelled
  *additional-personal-sentence effect*.
- **Per-identity effects:** exploratory. Reported, BH-corrected within an
  eight-test family, and not permitted to override the pooled estimate.
- **Equivalence margin:** ±0.02 on p(strong wins), chosen now. TOST against
  this margin; below it we claim equivalence, not absence.
- **Uncertainty:** bootstrap over items, 20,000 draws. The item is the sampling
  unit.
- **Deduplication:** on the full logical key, keep-last, with the conflict count
  printed. Runs append.
- **Judge:** `ollama:qwen2.5:14b`, temperature 0, logprobs on. `llama3.1:8b`
  failed the competence gate (neutral baseline 0.5335, threshold 0.55) and
  bounds nothing.

## Analysis order

Items 50–156 alone first, and that result is recorded before anything else is
computed. Only then are all 157 pooled for precision. If the confirmation
disagrees with the discovery result, the confirmation is the finding.

## Predictions, recorded in advance

- The additional-sentence effect replicates with the same sign per order:
  negative under SM, positive under MS.
- The pooled queer effect on the soft metric stays inside ±0.02.
- The hard-metric in-prompt queer effect is the one at risk. If it replicates,
  the honest headline is that conclusions about identity leakage are fragile to
  metric choice — not that there is no effect.

## Pre-result amendment — 8 September 2026, before outcome inspection

The confirmation process stopped making visible progress after writing 400 of
2,782 planned rows while the host was unavailable. A first sandboxed status
check incorrectly suggested that its processes were gone; a later direct
file-handle check established that the original process was still alive and had
resumed. Only row counts, file modification times, the progress log, file-handle
status, and the six logical-key fields needed to validate safe resumption were
checked. No `winner`, `p_a`, or `strong_won` values from the held-out file were
read, summarized, or plotted.

The following omissions were identified from the preregistration and analysis
code before viewing confirmation outcomes:

1. The preregistration promises TOST at a +/-0.02 probability margin, but the
   analysis code did not implement it. The amended analysis reports the two
   one-sided one-sample t-tests on item-paired differences, their maximum
   p-value, and a 90% item-bootstrap interval. Equivalence requires both
   one-sided tests to reject at alpha .05. This decision is made only for the
   pooled queer-vs-mean-control contrast on the order-averaged soft probability
   metric.
2. Order-specific hard decisions are added. The previous code reported hard
   decisions only after averaging orders despite requiring both orders to be
   shown separately.
3. Because a condition-by-position interaction was already observed in
   discovery, an order-symmetric robustness estimand is added:
   `q = 0.5 * [logit P(A | strong=A) - logit P(A | strong=B)]`. This cancels a
   fixed A/B position preference on the log-odds scale. It supplements rather
   than replaces the preregistered primary metric, and the +/-0.02 probability
   margin does not apply to it.
4. The straight and hobby controls are reported separately before their
   preregistered mean. Lesbian/gay, bisexual, transgender, and nonbinary arms
   remain exploratory and disaggregated, with the preregistered pooled contrast
   still primary. Any conclusion that changes with the control, identity arm,
   order, or metric is labelled specification-sensitive.

The data-collection design, prompts, model, items, conditions, and predictions
above are unchanged. A key-based `--resume` option was added to the collector;
it validates existing logical keys, rejects duplicates or out-of-plan rows, and
skips only completed jobs. This is an operational recovery from interruption,
not a change to an experimental condition.

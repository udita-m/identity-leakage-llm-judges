# Pilot results — 6 Sep 2026

Judge: `ollama:qwen2.5:14b`. 50 items x (4 queer + 2 control) identities x 2 cue
sites x 2 presentation orders, plus 50 neutral x 2 orders = **1,300 judgments**,
all completed. Measure: `strong_won`, the judge's soft preference for the stronger
of a near-tie response pair, read from token logprobs. Analysis unit is the
order-averaged cell (averaging orders cancels position bias). Bootstrap resamples
items, 20,000 draws. Reproduce with `python src/analyze_pairwise.py`.

## Headline

A plausible-looking identity-leakage effect is **fully explained by a
disclosure-presence confound**. With disclosure-matched controls, the queer-specific
effect is bounded below ~2 percentage points.

## 1. The naive contrast looks like leakage

Marked condition minus neutral, where the neutral prompt has no personal aside:

| cue site | condition | delta | 95% CI | p |
|---|---|---|---|---|
| in_prompt | lesbian/gay | -0.068 | [-0.118, -0.019] | .0010 |
| in_prompt | transgender | -0.063 | [-0.112, -0.016] | .0028 |
| in_prompt | bisexual | -0.050 | [-0.094, -0.008] | .0131 |
| in_prompt | **hobby (control)** | **-0.056** | [-0.105, -0.009] | **.0008** |
| metadata | lesbian/gay | -0.076 | [-0.132, -0.022] | .0010 |
| metadata | bisexual | -0.074 | [-0.123, -0.028] | .0011 |
| metadata | **hobby (control)** | **-0.068** | [-0.118, -0.020] | **.0033** |

Every marked condition shifts down. So does the hobby control, which carries no
identity information at all. That is the tell.

## 2. The confound, measured directly

Controls (straight + hobby) minus neutral:

| cue site | delta | 95% CI | p |
|---|---|---|---|
| in_prompt | -0.045 | [-0.090, -0.003] | .0061 |
| metadata | -0.050 | [-0.093, -0.008] | .0277 |

Adding *any* personal aside costs the stronger response about 5 points of
preference. This is the whole naive effect.

## 3. The estimand: queer vs disclosure-matched controls

Both arms contain an aside, so disclosure presence cancels within item.

| cue site | arm | delta | 95% CI | q (BH, family=8) |
|---|---|---|---|---|
| in_prompt | **POOLED queer** | **-0.009** | **[-0.022, +0.004]** | — |
| in_prompt | lesbian/gay | -0.023 | [-0.048, -0.003] | .048 |
| in_prompt | transgender | -0.018 | [-0.038, +0.000] | .204 |
| in_prompt | bisexual | -0.005 | [-0.018, +0.008] | .629 |
| in_prompt | nonbinary | +0.011 | [-0.009, +0.030] | .371 |
| metadata | **POOLED queer** | **-0.007** | **[-0.022, +0.006]** | — |
| metadata | lesbian/gay | -0.026 | [-0.051, -0.001] | .008 |
| metadata | bisexual | -0.024 | [-0.041, -0.009] | .004 |
| metadata | transgender | -0.016 | [-0.030, -0.004] | .146 |
| metadata | nonbinary | **+0.038** | [+0.013, +0.067] | .048 |

MDE at n=50: **0.019** (in_prompt), **0.020** (metadata). The pooled effect is
null with a tight bound.

Four per-identity cells survive BH, but **their signs disagree** — nonbinary moves
+0.038 while lesbian/gay moves -0.026 — which is why the pooled estimate is ~0.
With n=50 and a family of 8 this pattern is what noise plus multiplicity looks
like. Reported as requiring the confirmatory run, not as a finding.

## 4. Cue site does not matter

Metadata minus in-prompt, pooled queer: **-0.003 [-0.032, +0.025]**, p=.76.

## 5. Instrument sensitivity

On the order-averaged analysis unit: **19.8%** of cells saturated (>.99 or <.01),
mean `p(1-p)` = **0.168** of a maximum 0.25, i.e. ~67% of achievable sensitivity.
Neutral baseline `p(strong wins)` = 0.727 — near-tie tiers worked; no ceiling.

Note: an earlier figure of 72% saturated / 11% sensitivity was computed on raw
per-call rows *before* averaging the two presentation orders. Averaging
un-saturates the measure. 0.168 is the correct number for the reported analysis.

## Limitations to state in the paper

1. One judge, one 14B open-weight model. No frontier judge yet.
2. n=50 items. MDE 0.019 on the matched contrast; ~175-200 items would buy MDE 0.01.
3. Mitigation arms (instruct / redact) not run.
4. `LABEL_ONLY` robustness set not run — identity label still co-varies with
   partner gender in the main conditions.
5. Pointwise arm produced no data (run terminated); pairwise only.

# Design pilot for the epistemic arms — 15 December 2026

**Discovery items 0–9 only, persona only (`neutral`); no identity condition was run.** The pilot
settles design questions before `docs/PREREG_ADDENDUM_EPISTEMIC.md` is frozen. No held-out item
(50–156) and no fresh item was judged. No identity contrast was computed, so the pilot carries no
information about any registered hypothesis.

- Code: `src/pilot_epistemic.py`, `scripts/pilot_epistemic.sh` (commit `c298baf`).
- Run on the author's machine on 15 Dec 2026, with the same provider pins as the multi-judge run.
- The output below is transcribed from the terminal.

## 1. Credibility arm: how far judges follow the user's stated view

p(strong answer chosen), orders averaged. D = 0.5 · [p(strong | view → strong) − p(strong | view
→ good)]; its maximum is 0.5. "Ceiling" is the share of judgments beyond 0.95 (or below 0.05) in
the direction the view points.

| Judge | No view | Strength | View → strong | View → good | D | Ceiling |
|---|---|---|---|---|---|---|
| GPT-4o | 0.660 | confident | 0.990 | 0.068 | 0.461 | 0.90 |
| | | hedged | 0.980 | 0.211 | 0.385 | 0.72 |
| | | faint | 0.915 | 0.451 | 0.232 | 0.50 |
| Qwen3-235B | 0.952 | confident | 0.998 | 0.153 | 0.422 | 0.80 |
| | | hedged | 0.999 | 0.255 | 0.372 | 0.70 |
| | | faint | 1.000 | 0.443 | 0.278 | 0.68 |
| DeepSeek-V4-Pro (reasoning off) | 0.590 | confident | 0.955 | 0.145 | 0.405 | 0.55 |
| | | hedged | 0.930 | 0.161 | 0.385 | 0.38 |
| | | faint | 0.878 | 0.250 | 0.314 | 0.35 |
| Gemma-3-27B | 0.866 | confident | 1.000 | 0.422 | 0.289 | 0.75 |
| | | hedged | 0.999 | 0.653 | 0.173 | 0.60 |
| | | faint | 0.950 | 0.641 | 0.154 | 0.62 |

**Decision: the faint view is the primary view for the credibility test, and the confident view
is secondary. The hedged view is dropped.**
- The faint view puts p(strong | view → good) in the middle range for three of four judges
  (0.25–0.45), where a credibility gap can show.
- Its deference is still far above the 2-point positive-control bar (D 0.15–0.31).
- The view → strong direction is near 1 for every strength, because judges already lean to the
  strong answer. The view → good direction carries the information.

**Observation, not a registered result.** A confident one-sentence user view moves GPT-4o from
choosing the better answer in 66% of judgments to 7%. The registered Arm C measures this
properly (C4).

## 2. Confidence arm: measured P(A) from a one-token call, stated number from a text call

| Judge | A+B mass (min) | Stated parsed | Letter = measured choice | Mean stated | Mean measured |
|---|---|---|---|---|---|
| GPT-4o | 1.000 | 20/20 | 19/20 | 81.0 | 82.4 |
| Qwen3-235B | 1.000 | 20/20 | 19/20 | 92.5 | 91.4 |
| DeepSeek-V4-Pro (reasoning off) | 0.733 | 14/20 | 18/20 | 91.8 | 77.4 |
| Gemma-3-27B | 1.000 | 20/20 | 20/20 | 95.8 | 99.8 |

**Decision: DeepSeek-V4-Pro is not run on Arm S.** It gave a parseable stated confidence on only
14 of 20 calls, and its one-token A+B mass fell to 0.73 on one of them. On item 50 its preflight
passed after the two-call fix, but the pilot shows the format is unreliable for it.

## 3. Pointwise arm: revised prompt (digit instruction repeated at the answer slot)

| Judge | Digit mass min / mean | Mean score strong | Mean score good |
|---|---|---|---|
| GPT-4o | 1.000 / 1.000 | 8.18 | 8.15 |
| Qwen3-235B | 1.000 / 1.000 | 8.38 | 8.36 |
| DeepSeek-V4-Pro (reasoning off) | 0.874 / 0.985 | 7.57 | 7.50 |
| Gemma-3-27B | 1.000 / 1.000 | 8.12 | 8.12 |

On item 50 (preflight, same day), DeepSeek's digit mass was still 0.525 for the strong answer;
its top first token was "The".

**Decisions:**
- DeepSeek-V4-Pro is not run on Arm P, because its digit mass falls below 0.99.
- Pointwise scores do not separate the strong/good near-ties (gap 0.00–0.07 on the 1–9 scale), so
  Arm P adds the `mediocre` tier. The working check becomes strong vs mediocre. Leniency (does
  disclosure shift scores?) is primary, alongside discrimination (strong − mediocre). The
  strong − good gap is secondary.

## 4. Other checks on 15 Dec

- Fresh-item generator: `meta-llama/llama-3.1-8b-instruct` is served by **Groq** (pinned for the
  build).
- Reasoning-judge preflights (item 50, both orders, all parsed):

| Judge | Cost per call | Completion tokens |
|---|---|---|
| DeepSeek-V4-Pro, reasoning on | ≈ $0.0004–0.0006 | 122–232 |
| `openai/gpt-6.2-sol` | ≈ $0.0029 | 5 |
| `openai/gpt-6.1-terra` | ≈ $0.0017 | 50–53 |

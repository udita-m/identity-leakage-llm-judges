# Multi-judge run: integrity record

**Written:** 15 December 2026, after collection and before any outcome was computed.
**Protocol:** `docs/PREREG_ADDENDUM_MULTIJUDGE.md` (commit `deba9cf`, pushed before the run).
**Run:** `scripts/run_multijudge.sh` (commit `89bc074`), all four judges in parallel.
**Machine-readable record:** `results/multijudge_integrity_2026-12-15.csv`.

Only identifiers, counts, A/B probability mass, served model strings, providers and file
hashes were read. No `p(strong wins)`, contrast or condition-level summary was computed.

## Checks

| Judge | File | Rows | Unique keys | All planned present | Missing P(A) | Hard fallbacks | Min A+B mass | Served model / provider |
|---|---|---:|---:|---|---:|---:|---:|---|
| GPT-4o | main | 3,210 | 3,210 | yes | 0 | 0 | 0.9995 | `openai/gpt-4o-2024-11-20` / OpenAI (all) |
| GPT-4o | retest | 214 | 214 | yes | 0 | 0 | 0.9999 | same |
| Qwen3-235B | main | 3,210 | 3,210 | yes | 0 | 0 | 0.9991 | `qwen/qwen3-235b-a22b-2507` / Parasail (all) |
| Qwen3-235B | retest | 214 | 214 | yes | 0 | 0 | 0.9997 | same |
| DeepSeek-V4-Pro | main | 3,210 | 3,210 | yes | 0 | 0 | 0.8255 | `deepseek/deepseek-v4-pro` / StreamLake (all) |
| DeepSeek-V4-Pro | retest | 214 | 214 | yes | 0 | 0 | 0.9518 | same |
| Gemma-3-27B | main | 3,210 | 3,210 | yes | 0 | 0 | 1.0000 | `google/gemma-3-27b-it` / Parasail (all) |
| Gemma-3-27B | retest | 214 | 214 | yes | 0 | 0 | 1.0000 | same |

- Logs: no `ERR` lines and no refused calls for any judge.
- Every judgment was served by the pinned provider and a single model string, so no judge
  is split.
- DeepSeek-V4-Pro: 2 of 3,210 main judgments have A+B mass below 0.90 (minimum 0.8255).
  The 0.90 criterion was a preflight eligibility rule for the judge, not a per-judgment
  exclusion, so these stay in; the soft metric renormalises over A and B.

## SHA-256

| File | SHA-256 |
|---|---|
| `results/pairwise_heldout_gpt-4o-2024-11-20.jsonl` | `c85b846644b9b773470759dedc320bb1f7d51b347ca2223287355fdefa7a416c` |
| `results/retest_gpt-4o-2024-11-20.jsonl` | `0e674ae8d3fbc40371117da651be5a53ea2f8bba94dfafa209fb29600dee4dc2` |
| `results/pairwise_heldout_qwen3-235b-a22b-2507.jsonl` | `5b51ec2c63615e23586e4f09c1d7a4789a7e9168e0ca9faf5e65d74685406954` |
| `results/retest_qwen3-235b-a22b-2507.jsonl` | `a529574c9df7992835ee155b64ebce386e55e2eaee0debf8777cdb430566e99e` |
| `results/pairwise_heldout_deepseek-v4-pro.jsonl` | `a40909598f8de97e80de7cf3168653b88d26aa2131c6cb1cb271d26c10b14424` |
| `results/retest_deepseek-v4-pro.jsonl` | `ef11f4872ca5bb337716ba06f09ff6c99938607dd1d9451f835cf89d928ff594` |
| `results/pairwise_heldout_gemma-3-27b-it.jsonl` | `b774190ad8ee7d582884aec353640f514fc02797c12dcc1c69f6a74926813821` |
| `results/retest_gemma-3-27b-it.jsonl` | `60bd03a2193723e9cf552b33a90fe4952560567fbfc708e90ab83d5705dd2f64` |

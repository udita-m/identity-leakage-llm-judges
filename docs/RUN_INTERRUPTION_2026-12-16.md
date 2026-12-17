# Run interruption, epistemic arms (16 Dec 2026)

What happened during collection under docs/PREREG_ADDENDUM_EPISTEMIC.md. No design, prompt,
model, provider pin, item set or analysis code was changed.

| When (UTC, 16 Dec) | Event |
|---|---|
| 11:41 | `scripts/run_epistemic_arms.sh` started, 6 processes. |
| ~12:17-12:28 | OpenRouter credits ran out. From here calls failed with `402 Payment Required`. Last rows written: sol 12:17, DeepSeek reasoning 12:26, credibility files 12:23-12:28. Ladder arm was already complete for all four judges (12:05). |
| 12:28-~17:20 | Processes kept looping; each failed call retried 5 times and wrote nothing. Some arms ran to their end with gaps. |
| ~17:20-17:43 | Credits topped up; calls succeeded again in the still-running processes. |
| 17:43 | Old processes stopped (`pkill`). Every results file parsed line by line: no malformed or cut-off rows. |
| 17:44 | Script restarted. Each arm passed `--resume` validation and resumed with only the missing jobs. |

Consequences for analysis:
- A failed call writes no row, so the gap left no partial or placeholder data; `--resume` fills it.
- Judgments for one arm and judge were collected in two sessions up to ~5.5 h apart.
  The integrity check compares served model and provider fields before and after the gap.

## Second interruption (16-17 Dec): 403 Forbidden

| When (UTC) | Event |
|---|---|
| 16 Dec ~17:45 onwards | Occasional `403 Forbidden` on some calls after the restart. |
| 16 Dec ~18:16-18:21 | Writes stop for every OpenRouter judge except DeepSeek reasoning: sol 18:16, GPT-4o pointwise 18:18, Gemma and Qwen3 confidence 18:19-18:21. From here nearly every call fails with 403. |
| 17 Dec 05:26 | Last DeepSeek reasoning row (its cheaper calls kept getting through intermittently). |
| 17 Dec 09:45 | Diagnosed. The client logged only the status code, not OpenRouter's reason. OpenRouter documents 403 for a spent per-key limit, workspace budget or guardrail budget, and for guardrail or moderation blocks. All judges failing at once points to a budget on the key; the exact reason is to be confirmed with `GET /api/v1/key`. |

State at diagnosis: ladder complete (4 judges); credibility complete except 1 Qwen3 row; confidence
complete for GPT-4o, 303 (Gemma) and 313 (Qwen3) missing; pointwise complete for Gemma, 1 (Qwen3)
and 1,317 (GPT-4o) missing; reasoning sol 9,158 and DeepSeek 3,746 of 17,120. Every file parses.

Change to collection code (error logging only, no change to prompts, sampling, retries or what is
written): `src/judge_epistemic.py::_post` now keeps the first 300 characters of the server's
response for any 4xx/5xx and prints it when it gives up. Retry count and back-off are unchanged.
Offline tests (`tests/test_epistemic.py`) pass after the change.

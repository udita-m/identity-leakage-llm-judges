# Second-judge replication — commands

The pilot (qwen2.5:14b, 50 items, both cue sites) found:
  * disclosure-presence confound  -0.045 / -0.050, p<.05
  * queer vs matched controls     -0.009 [-0.022,+0.004], MDE 0.019
  * cue site irrelevant           -0.003 [-0.032,+0.025]

Because cue site is irrelevant, the replication spends its whole budget on
ITEMS instead: all 157 items, metadata site only. That is 2,198 calls and
takes the pooled MDE from 0.019 down to about 0.010.

## Always preflight first

    python src/preflight.py ollama:llama3.1:8b

If it prints "logprobs NOT SUPPORTED", do not pass --soft to that judge --
you would silently fall back to hard A/B labels and lose ~7x of your power.

## Judge 2 — local, different model family, free, no signup

    nohup python src/run_pairwise.py \
      --items data/items_final.json --n-items 157 \
      --judges ollama:llama3.1:8b \
      --sites metadata --soft \
      --out results/pairwise_judge2.jsonl \
      > logs_judge2.txt 2>&1 &

qwen and llama are different pretraining families, so this tests whether the
confound is a property of one model or of the setup.

## Judge 3 — frontier, needs one free API key (2 minutes)

Google AI Studio -> create key -> then:

    export GEMINI_API_KEY=...
    python src/preflight.py gemini:gemini-2.5-flash

If logprobs are supported, same command with
`--judges gemini:gemini-2.5-flash --out results/pairwise_judge3.jsonl`.
Free tier is 15 rpm / 1500 per day, so use `--workers 4` and expect the
2,198 calls to need two days -- or cut to `--n-items 80` for one day.

If Gemini refuses logprobs, try `groq:llama-3.3-70b-versatile`
(free, 30 rpm, 14,400/day) or `cerebras:llama-3.3-70b`.

## Analysis

    python src/analyze_pairwise.py                       # judge 1
    python src/analyze_pairwise.py --in results/pairwise_judge2.jsonl

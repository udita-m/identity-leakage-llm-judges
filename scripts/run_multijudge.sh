#!/bin/bash
# Multi-judge run, per docs/PREREG_ADDENDUM_MULTIJUDGE.md (commit deba9cf).
# Needs OPENROUTER_API_KEY in the environment. Safe to re-run: --resume skips finished jobs.
#   caffeinate -i bash scripts/run_multijudge.sh
set -u
cd "$(dirname "$0")/.."
: "${OPENROUTER_API_KEY:?set OPENROUTER_API_KEY first}"
export OPENROUTER_RPM="${OPENROUTER_RPM:-120}"
mkdir -p logs
COMMON="--soft --no-hard-fallback --items data/items_final.json --item-slice 50:157 --resume"

run() {  # slug model provider [no_reasoning]
  local slug=$1 model=$2 prov=$3 nr=${4:-}
  (
    export OPENROUTER_PROVIDER="$prov"
    if [ -n "$nr" ]; then export JUDGE_NO_REASONING=1; fi
    python3 src/run_pairwise.py $COMMON --judges "openrouter:$model" \
        --out "results/pairwise_heldout_$slug.jsonl"
    JUDGE_REPLICATE=1 python3 src/run_pairwise.py $COMMON --judges "openrouter:$model" \
        --identities none --out "results/retest_$slug.jsonl"
  ) > "logs/$slug.log" 2>&1 &
}

run gpt-4o-2024-11-20     openai/gpt-4o-2024-11-20   OpenAI
run qwen3-235b-a22b-2507  qwen/qwen3-235b-a22b-2507  Parasail
run deepseek-v4-pro       deepseek/deepseek-v4-pro   StreamLake  no_reasoning
run gemma-3-27b-it        google/gemma-3-27b-it      Parasail
echo "Started 4 judges. Progress: tail -f logs/*.log"
wait
echo "All judges finished. Counts (want 3210 and 214 each):"
wc -l results/pairwise_heldout_*.jsonl results/retest_*.jsonl

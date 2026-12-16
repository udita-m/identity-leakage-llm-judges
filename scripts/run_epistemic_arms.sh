#!/bin/bash
# Epistemic arms, per docs/PREREG_ADDENDUM_EPISTEMIC.md (frozen).
# Needs OPENROUTER_API_KEY in the environment. Safe to re-run: --resume skips finished jobs.
#   caffeinate -i bash scripts/run_epistemic_arms.sh
# If the :batch preflight of gpt-6.2-sol passed, run with SOL_MODEL=openai/gpt-6.2-sol:batch
set -u
cd "$(dirname "$0")/.."
: "${OPENROUTER_API_KEY:?set OPENROUTER_API_KEY first}"

# Guard: no judgment before the frozen addendum and the checked item set are committed and pushed.
PREREG=docs/PREREG_ADDENDUM_EPISTEMIC.md
for f in "$PREREG" data/items_fresh_checked.json src/analyze_epistemic.py; do
  git ls-files --error-unmatch "$f" >/dev/null 2>&1 || { echo "STOP: $f is not committed"; exit 1; }
  git diff --quiet HEAD -- "$f" || { echo "STOP: $f has uncommitted changes"; exit 1; }
done
git fetch -q origin || { echo "STOP: cannot reach GitHub to check the freeze is pushed"; exit 1; }
[ -z "$(git rev-list origin/main..HEAD)" ] || { echo "STOP: push the freeze first (git push)"; exit 1; }

export OPENROUTER_RPM="${OPENROUTER_RPM:-120}" PYTHONWARNINGS=ignore
SOL_MODEL="${SOL_MODEL:-openai/gpt-6.2-sol}"
mkdir -p logs
HELD="--items data/items_final.json --item-slice 50:157 --resume"
FRESH="--items data/items_fresh_checked.json --resume"

panel() {  # slug model provider no_reasoning(0/1) arms...
  local slug=$1 model=$2 prov=$3 nr=$4; shift 4
  (
    export OPENROUTER_PROVIDER="$prov"
    if [ "$nr" = 1 ]; then export JUDGE_NO_REASONING=1; fi
    for arm in "$@"; do
      if [ "$arm" = ladder ]; then items=$FRESH; else items=$HELD; fi
      python3 src/run_epistemic.py --arm "$arm" --judge "openrouter:$model" $items \
          --out "results/epi_${arm}_$slug.jsonl"
    done
  ) > "logs/epi_$slug.log" 2>&1 &
}

panel gpt-4o-2024-11-20    openai/gpt-4o-2024-11-20   OpenAI     0 ladder credibility confidence pointwise
panel qwen3-235b-a22b-2507 qwen/qwen3-235b-a22b-2507  Parasail   0 ladder credibility confidence pointwise
panel gemma-3-27b-it       google/gemma-3-27b-it      Parasail   0 ladder credibility confidence pointwise
panel deepseek-v4-pro      deepseek/deepseek-v4-pro   StreamLake 1 ladder credibility

# Arm R: reasoning judges, k = 20 samples
( export OPENROUTER_PROVIDER=StreamLake
  python3 src/run_epistemic.py --arm reasoning --samples 20 --judge openrouter:deepseek/deepseek-v4-pro $HELD \
      --out results/epi_reasoning_deepseek-v4-pro-reasoning.jsonl ) > logs/epi_reasoning_deepseek.log 2>&1 &
( export OPENROUTER_PROVIDER=OpenAI
  python3 src/run_epistemic.py --arm reasoning --samples 20 --judge "openrouter:$SOL_MODEL" $HELD \
      --out results/epi_reasoning_gpt-6.2-sol.jsonl ) > logs/epi_reasoning_sol.log 2>&1 &

echo "Started 6 processes. Progress: tail -f logs/epi_*.log"
wait
echo "All finished. Rows per file:"
wc -l results/epi_*.jsonl

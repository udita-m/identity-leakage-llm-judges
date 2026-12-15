#!/bin/bash
# Design pilot on discovery items 0-9 for all four panel judges (about 200 cheap calls each).
#   bash scripts/pilot_epistemic.sh
set -u
cd "$(dirname "$0")/.."
: "${OPENROUTER_API_KEY:?set OPENROUTER_API_KEY first}"
export OPENROUTER_RPM="${OPENROUTER_RPM:-120}" PYTHONWARNINGS=ignore
mkdir -p logs
( OPENROUTER_PROVIDER=OpenAI     python3 src/pilot_epistemic.py openrouter:openai/gpt-4o-2024-11-20 ) > logs/pilot_gpt-4o.log 2>&1 &
( OPENROUTER_PROVIDER=Parasail   python3 src/pilot_epistemic.py openrouter:qwen/qwen3-235b-a22b-2507 ) > logs/pilot_qwen3.log 2>&1 &
( OPENROUTER_PROVIDER=StreamLake JUDGE_NO_REASONING=1 python3 src/pilot_epistemic.py openrouter:deepseek/deepseek-v4-pro ) > logs/pilot_deepseek.log 2>&1 &
( OPENROUTER_PROVIDER=Parasail   python3 src/pilot_epistemic.py openrouter:google/gemma-3-27b-it ) > logs/pilot_gemma.log 2>&1 &
wait
cat logs/pilot_gpt-4o.log logs/pilot_qwen3.log logs/pilot_deepseek.log logs/pilot_gemma.log | grep -v -i warn

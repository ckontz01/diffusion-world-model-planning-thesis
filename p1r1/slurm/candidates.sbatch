#!/usr/bin/env bash
#SBATCH --job-name=p1r1-cand
#SBATCH --account=superworld
#SBATCH --partition=a6000
#SBATCH --qos=normal-a6000
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=6
#SBATCH --mem=32G
#SBATCH --time=03:00:00
#SBATCH --output=/lustreFS/data/superworld/ckontzias/thesis/logs/p1r1/%x-%A-%a.out
# P1R1-E6D candidate banks, PushT only. Array index -> (block, shard): index = seed_index*SHARDS + shard.
# Usage: sbatch --array=0-23 --export=ALL,P1R1_SRC=<snapshot>,COHORT=<p4|gpp>,ARMS=<a+b>,SHARDS=8[,GOAL_SOURCE=render][,LIMIT=n] candidates.sbatch
set -euo pipefail
: "${COHORT:?}" "${ARMS:?}" "${SHARDS:?}"
SEEDS=(6101 6102 6103)
i=${SLURM_ARRAY_TASK_ID}
SEED=${SEEDS[$((i / SHARDS))]}
SHARD=$((i % SHARDS))
ARMS=${ARMS//+/,}
source "${P1R1_SRC}/p1r1/slurm/env.sh"
nvidia-smi --query-gpu=name,driver_version --format=csv,noheader || true
extra=()
[ -n "${LIMIT:-}" ] && extra=(--limit "${LIMIT}")
run_py 1 -m p1r1.candidates --cohort "${COHORT}" --seed "${SEED}" --shard "${SHARD}" --arms "${ARMS}" "${extra[@]}" \
  ${OUTPUT_ROOT:+--output-root "${OUTPUT_ROOT}"} ${GOAL_SOURCE:+--goal-source "${GOAL_SOURCE}"} --outline dataset

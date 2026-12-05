#!/usr/bin/env bash
#SBATCH --job-name=p1r1-ep
#SBATCH --account=superworld
#SBATCH --partition=defq
#SBATCH --qos=normal
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=6
#SBATCH --mem=32G
#SBATCH --time=06:00:00
#SBATCH --output=/lustreFS/data/superworld/ckontzias/thesis/logs/p1r1/%x-%A-%a.out
# Array index -> (task, seed, shard): index = task*NSEEDS*SHARDS + seed_index*SHARDS + shard.
# Usage: sbatch --array=0-71%N --export=ALL,P1R1_SRC=<snapshot>,COHORT=<p4|d3|dev>,ARMS=<a+b+...>,SHARDS=8[,LIMIT=n] episodes.sbatch
# SEED_LIST (joined with "+") replaces the confirmation study's seeds, e.g. 6104+6105 for P1R1-E3B.
set -euo pipefail
: "${COHORT:?}" "${ARMS:?}" "${SHARDS:?}"
TASKS=(pusht reacher cube)
SEED_LIST=${SEED_LIST:-6101+6102+6103}
SEEDS=(${SEED_LIST//+/ })
N=${#SEEDS[@]}
i=${SLURM_ARRAY_TASK_ID}
TASK=${TASKS[$((i / (N * SHARDS)))]}
SEED=${SEEDS[$(((i / SHARDS) % N))]}
SHARD=$((i % SHARDS))
ARMS=${ARMS//+/,}  # sbatch --export splits on commas, so arm lists are passed joined with "+"
source "${P1R1_SRC}/p1r1/slurm/env.sh"
nvidia-smi --query-gpu=name,driver_version --format=csv,noheader || true
extra=()
[ -n "${LIMIT:-}" ] && extra=(--limit "${LIMIT}")
run_py 1 -m p1r1.worker --cohort "${COHORT}" --task "${TASK}" --seed "${SEED}" --shard "${SHARD}" \
  --arms "${ARMS}" "${extra[@]}" ${OUTPUT_ROOT:+--output-root "${OUTPUT_ROOT}"} \
  ${GOAL_SOURCE:+--goal-source "${GOAL_SOURCE}"} ${OUTLINE:+--outline "${OUTLINE}"} \
  ${WORLD_MODEL:+--world-model "${WORLD_MODEL}"} ${CUBE_RESET:+--cube-reset "${CUBE_RESET}"}

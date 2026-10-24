#!/usr/bin/env bash
#SBATCH --job-name=p1r1-e3b-tr
#SBATCH --account=superworld
#SBATCH --partition=a6000
#SBATCH --qos=normal-a6000
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=03:00:00
#SBATCH --array=0-17
#SBATCH --output=/lustreFS/data/superworld/ckontzias/thesis/logs/p1r1/%x-%A-%a.out
# P1R1-E3B training (docs/p1r1/P1R1-E3B-PROTOCOL.md). Index 0-11: E10M diffusion and Gaussian proposers,
# index = task*4 + seed_index*2 + condition_index; index 12-17: Gaussian mixtures (M = 8), 12 + task*2 + seed_index.
set -euo pipefail
TASKS=(pusht reacher cube)
SEEDS=(6104 6105)
CONDITIONS=(vp_true gaussian_true)
i=${SLURM_ARRAY_TASK_ID}
source "${P1R1_SRC}/p1r1/slurm/env.sh"
nvidia-smi --query-gpu=name,driver_version --format=csv,noheader || true
if [ "${i}" -lt 12 ]; then
  TASK=${TASKS[$((i / 4))]}
  SEED=${SEEDS[$(((i / 2) % 2))]}
  CONDITION=${CONDITIONS[$((i % 2))]}
  run_py 1 -m p1r1.e3b_train --task "${TASK}" --condition "${CONDITION}" --seed "${SEED}"
else
  j=$((i - 12))
  TASK=${TASKS[$((j / 2))]}
  SEED=${SEEDS[$((j % 2))]}
  OUT=${R}/results/p1r1-e3b/gmm-train/${TASK}/m8/seed-${SEED}
  run_py 1 -m p1r1.train_gmm --task "${TASK}" --seed "${SEED}" --modes 8 --output-dir "${OUT}"
fi

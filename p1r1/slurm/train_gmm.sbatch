#!/usr/bin/env bash
#SBATCH --job-name=p1r1-gmm
#SBATCH --account=superworld
#SBATCH --partition=defq
#SBATCH --qos=normal
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=6
#SBATCH --mem=48G
#SBATCH --time=03:00:00
#SBATCH --array=0-17
#SBATCH --output=/lustreFS/data/superworld/ckontzias/thesis/logs/p1r1/%x-%A-%a.out
# index -> (task, seed, modes): 3 tasks x 3 seeds x modes {4, 8}. P1 data only.
set -euo pipefail
TASKS=(pusht reacher cube)
SEEDS=(6101 6102 6103)
MODES=(4 8)
i=${SLURM_ARRAY_TASK_ID}
TASK=${TASKS[$((i / 6))]}
SEED=${SEEDS[$(((i / 2) % 3))]}
M=${MODES[$((i % 2))]}
source "${P1R1_SRC}/p1r1/slurm/env.sh"
OUT=${R}/results/p1r1/gmm-train/${TASK}/m${M}/seed-${SEED}
run_py 1 -m p1r1.train_gmm --task "${TASK}" --seed "${SEED}" --modes "${M}" --output-dir "${OUT}"

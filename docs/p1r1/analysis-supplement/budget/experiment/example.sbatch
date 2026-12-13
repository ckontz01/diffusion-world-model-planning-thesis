#!/usr/bin/env bash
# Example for the original P1R1 environment. Supply local partition,
# account, QoS and log path through sbatch arguments as appropriate.
#SBATCH --job-name=icwm-budget
#SBATCH --array=0-143%16
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=24G
#SBATCH --time=00:40:00
set -euo pipefail
: "${P1R1_SRC:?Provide the original frozen P1R1 source tree}"
: "${BUDGET_SOURCE:?Provide the full path to experiment/evaluate.py in the mounted study directory}"
source "$P1R1_SRC/p1r1/slurm/env.sh"
run_py 1 -u "$BUDGET_SOURCE" main "$SLURM_ARRAY_TASK_ID"

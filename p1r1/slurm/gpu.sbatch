#!/usr/bin/env bash
#SBATCH --job-name=p1r1-gpu
#SBATCH --account=superworld
#SBATCH --partition=defq
#SBATCH --qos=normal
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=24G
#SBATCH --time=02:00:00
#SBATCH --output=/lustreFS/data/superworld/ckontzias/thesis/logs/p1r1/%x-%j.out
# One-off Python job that needs a GPU (MuJoCo EGL rendering, or the encoder on GPU).
# Usage: sbatch --export=ALL,P1R1_SRC=<snapshot>,PYARGS="-m p1r1.render_check --task reacher ..." gpu.sbatch
set -euo pipefail
: "${PYARGS:?}"
source "${P1R1_SRC}/p1r1/slurm/env.sh"
nvidia-smi --query-gpu=name,driver_version --format=csv,noheader || true
# shellcheck disable=SC2086
run_py 1 ${PYARGS}

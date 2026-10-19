#!/usr/bin/env bash
#SBATCH --job-name=p1r1-cpu
#SBATCH --account=superworld
#SBATCH --partition=defq
#SBATCH --qos=normal
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=01:00:00
#SBATCH --output=/lustreFS/data/superworld/ckontzias/thesis/logs/p1r1/%x-%j.out
# Usage: sbatch --export=ALL,P1R1_SRC=<snapshot>,PYARGS="-m p1r1.calibrate --output <path>" cpu.sbatch
set -euo pipefail
: "${PYARGS:?}"
source "${P1R1_SRC}/p1r1/slurm/env.sh"
# shellcheck disable=SC2086
run_py 0 ${PYARGS}

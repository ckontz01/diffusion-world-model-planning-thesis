#!/usr/bin/env bash
#SBATCH --job-name=p1r1-cohort
#SBATCH --account=superworld
#SBATCH --partition=defq
#SBATCH --qos=normal
#SBATCH --cpus-per-task=2
#SBATCH --mem=8G
#SBATCH --time=00:30:00
#SBATCH --output=/lustreFS/data/superworld/ckontzias/thesis/logs/p1r1/%x-%j.out
# Usage: sbatch --export=ALL,P1R1_SRC=<snapshot>,COHORT=<dev|p4> cohort.sbatch
set -euo pipefail
: "${COHORT:?}"
source "${P1R1_SRC}/p1r1/slurm/env.sh"
run_py 0 -m p1r1.cohort --cohort "${COHORT}"

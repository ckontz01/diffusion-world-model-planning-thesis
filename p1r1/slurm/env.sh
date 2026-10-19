# Sourced by every P1R1 job. Mirrors run_gdp_cem_e11_evaluate.slurm (image, environment,
# EGL rendering, deterministic cuBLAS), with the frozen E11 snapshot first on the path.
R=/lustreFS/data/superworld/ckontzias/thesis
IMAGE=${R}/containers/pytorch-2.5.1-cuda12.1-cudnn9-runtime.sif
ENV_DIR=${R}/envs/hi-lewm-artifact-py311-cu121-swm006
TOOLS_DIR=${R}/envs/hi-lewm-tools
CODE=${R}/src/hi-lewm
E11=${R}/snapshots/gdp-cem-e11-1c52b60488373719
: "${P1R1_SRC:?P1R1_SRC must point at the P1R1 source snapshot}"

run_py() {  # run_py <gpu 0|1> <python arguments...>
  local nv=()
  [ "$1" = 1 ] && nv=(--nv)
  shift
  JOB_TMP=/tmp/ckontzias-p1r1-${SLURM_JOB_ID:-local}-${SLURM_ARRAY_TASK_ID:-0}
  mkdir -p "${JOB_TMP}/apptainer"
  trap 'rm -rf -- "${JOB_TMP}"' EXIT
  export APPTAINER_TMPDIR=${JOB_TMP}/apptainer APPTAINER_CACHEDIR=${R}/tmp/apptainer-cache
  local egl=()
  [ -f /usr/share/glvnd/egl_vendor.d/10_nvidia.json ] && \
    egl=(--bind /usr/share/glvnd/egl_vendor.d/10_nvidia.json:/usr/share/glvnd/egl_vendor.d/10_nvidia.json:ro)
  apptainer exec "${nv[@]}" --cleanenv --bind "${R}:${R}" --bind "${JOB_TMP}:${JOB_TMP}" "${egl[@]}" \
    "${IMAGE}" env PATH="${TOOLS_DIR}/bin:${ENV_DIR}/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin" \
    PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH="${P1R1_SRC}:${E11}:${P1R1_SRC}/cluster/prometheus:${CODE}:${CODE}/third_party/lewm" \
    PYTHONHASHSEED=0 CUBLAS_WORKSPACE_CONFIG=:4096:8 MUJOCO_GL=egl PYOPENGL_PLATFORM=egl \
    __EGL_VENDOR_LIBRARY_FILENAMES="${P1R1_SRC}/dtv_success_cost_r2/nvidia-egl.json" \
    SDL_VIDEODRIVER=dummy MPLBACKEND=Agg OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 \
    SLURM_JOB_ID="${SLURM_JOB_ID:-}" SLURM_ARRAY_TASK_ID="${SLURM_ARRAY_TASK_ID:-}" TMPDIR="${JOB_TMP}" \
    "${ENV_DIR}/bin/python" "$@"
}

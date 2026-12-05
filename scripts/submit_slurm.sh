#!/usr/bin/env bash
#SBATCH --job-name=shiftguard
#SBATCH --output=logs/shiftguard-%j.out
#SBATCH --error=logs/shiftguard-%j.err
#SBATCH --time=04:00:00
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --gres=gpu:1
# Set account/partition to your cluster's approved allocation at submission.
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:?Submit from ShiftGuard root}"
mkdir -p logs
export MUJOCO_GL=egl PYOPENGL_PLATFORM=egl PYTHONPATH="$PWD/src"
PYTHON_BIN="${SHIFTGUARD_PYTHON:-$PWD/.venv/bin/python}"
nvidia-smi --query-gpu=name,memory.total,memory.free --format=csv
"$PYTHON_BIN" -m shiftguard.libero_pilot
# Submit only after the native OpenVLA pilot and external/LIBERO installation pass.
# Diagnostic alternative (CPU; omit --gres in a separate job request):
# "$PYTHON_BIN" -m shiftguard.cli diagnostic --config configs/diagnostic.json

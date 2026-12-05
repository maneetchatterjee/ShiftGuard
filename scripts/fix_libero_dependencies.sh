#!/usr/bin/env bash
set -euo pipefail
scp -q /mnt/m/Prompt_CAM/ShiftGuard/src/shiftguard/libero_pilot.py landau:/work/paul/shiftguard_20261206_001/src/shiftguard/libero_pilot.py
ssh -o BatchMode=yes landau 'bash -s' <<'REMOTE'
set -euo pipefail
cd /work/paul/shiftguard_20261206_001
.venv/bin/python -m pip install future==1.0.0 hydra-core==1.3.2 >> logs/install_libero.log 2>&1
cp logs/libero_pilot.log logs/libero_pilot_environment_import_failed.log
nohup env CUDA_VISIBLE_DEVICES=0 MUJOCO_GL=egl PYOPENGL_PLATFORM=egl HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 HF_HUB_DISABLE_IMPLICIT_TOKEN=1 PYTHONPATH=src .venv/bin/python -u -m shiftguard.libero_pilot > logs/libero_pilot.log 2>&1 &
echo $! > logs/libero_pilot.pid
cat logs/libero_pilot.pid
REMOTE

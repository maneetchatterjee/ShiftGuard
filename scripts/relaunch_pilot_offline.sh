#!/usr/bin/env bash
ssh -o BatchMode=yes landau 'bash -s' <<'REMOTE'
set -euo pipefail
cd /work/paul/shiftguard_20261206_001
if [ -f logs/libero_pilot.log ]; then cp logs/libero_pilot.log logs/libero_pilot_first_load_failed.log; fi
nohup env CUDA_VISIBLE_DEVICES=0 MUJOCO_GL=egl PYOPENGL_PLATFORM=egl HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 HF_HUB_DISABLE_IMPLICIT_TOKEN=1 PYTHONPATH=src .venv/bin/python -u -m shiftguard.libero_pilot > logs/libero_pilot.log 2>&1 &
echo $! > logs/libero_pilot.pid
cat logs/libero_pilot.pid
REMOTE

#!/usr/bin/env bash
set -euo pipefail
ROOT=/work/paul/shiftguard_20261206_001
scp -q /mnt/m/Prompt_CAM/ShiftGuard/src/shiftguard/libero_baselines.py landau:$ROOT/src/shiftguard/libero_baselines.py
ssh -o BatchMode=yes landau 'bash -s' <<'REMOTE'
set -euo pipefail
cd /work/paul/shiftguard_20261206_001
test -f vendor/safevla/results/libero_shiftguard_replication/stage_calibrate.done.json
if [ -f logs/libero_bounded.pid ] && kill -0 "$(cat logs/libero_bounded.pid)" 2>/dev/null; then echo ALREADY_RUNNING;exit 0;fi
nohup env CUDA_VISIBLE_DEVICES=0 MUJOCO_GL=egl PYOPENGL_PLATFORM=egl HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 HF_HUB_DISABLE_IMPLICIT_TOKEN=1 LIBERO_CONFIG_PATH=/work/paul/shiftguard_20261206_001/external/libero_config SAFEBENCH_TAG=_shiftguard_replication SAFEBENCH_GPUS=0 SAFEBENCH_GPU_WAIT_H=0 SAFEBENCH_POLICY=openvla PYTHONPATH=src .venv/bin/python -u -m shiftguard.libero_baselines > logs/libero_bounded.log 2>&1 &
echo $! > logs/libero_bounded.pid
cat logs/libero_bounded.pid
REMOTE

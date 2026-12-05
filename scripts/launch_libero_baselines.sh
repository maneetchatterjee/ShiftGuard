#!/usr/bin/env bash
set -euo pipefail
ssh -o BatchMode=yes landau 'bash -s' <<'REMOTE'
set -euo pipefail
cd /work/paul/shiftguard_20261206_001
if [ -f logs/libero_baselines.pid ] && kill -0 "$(cat logs/libero_baselines.pid)" 2>/dev/null; then echo ALREADY_RUNNING;exit 0;fi
nohup env CUDA_VISIBLE_DEVICES=0 MUJOCO_GL=egl PYOPENGL_PLATFORM=egl HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 HF_HUB_DISABLE_IMPLICIT_TOKEN=1 LIBERO_CONFIG_PATH=/work/paul/shiftguard_20261206_001/external/libero_config SAFEBENCH_TAG=_shiftguard_replication SAFEBENCH_GPUS=0 SAFEBENCH_GPU_WAIT_H=0 SAFEBENCH_POLICY=openvla .venv/bin/python -u vendor/safevla/bench/run_libero.py calibrate > logs/libero_gain_calibration.log 2>&1 &
echo $! > logs/libero_baselines.pid
cat logs/libero_baselines.pid
REMOTE

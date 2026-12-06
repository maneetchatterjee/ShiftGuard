#!/usr/bin/env bash
set -euo pipefail
ROOT=/work/paul/shiftguard_20261206_001
# Terminate only the PID whose command and resolved cwd match this isolated run.
ssh -o BatchMode=yes landau 'bash -s' <<'REMOTE'
set -euo pipefail
cd /work/paul/shiftguard_20261206_001
pid=$(cat logs/libero_bounded.pid)
if kill -0 "$pid" 2>/dev/null; then
  actual_cwd=$(readlink -f "/proc/$pid/cwd")
  expected_cwd=$(pwd -P)
  actual_cmd=$(tr '\0' ' ' < "/proc/$pid/cmdline")
  test "$actual_cwd" = "$expected_cwd"
  case "$actual_cmd" in *'python -u -m shiftguard.libero_baselines'*) ;; *) echo 'PID command mismatch';exit 1;; esac
  cp src/shiftguard/libero_baselines.py logs/libero_bounded_original_runner.py
  kill -TERM "$pid"
  for i in {1..10}; do if ! kill -0 "$pid" 2>/dev/null; then break;fi;sleep 1;done
  if kill -0 "$pid" 2>/dev/null; then kill -KILL "$pid";fi
fi
cp logs/libero_bounded.log logs/libero_bounded_stalled_after16.log
date -Is > logs/libero_bounded_resume_time.txt
REMOTE
scp -q /mnt/m/Prompt_CAM/ShiftGuard/src/shiftguard/libero_baselines.py landau:$ROOT/src/shiftguard/libero_baselines.py
ssh -o BatchMode=yes landau 'bash -s' <<'REMOTE'
set -euo pipefail
cd /work/paul/shiftguard_20261206_001
nohup timeout --signal=TERM --kill-after=10s 1800 env CUDA_VISIBLE_DEVICES=0 MUJOCO_GL=egl PYOPENGL_PLATFORM=egl HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 HF_HUB_DISABLE_IMPLICIT_TOKEN=1 LIBERO_CONFIG_PATH=/work/paul/shiftguard_20261206_001/external/libero_config SAFEBENCH_TAG=_shiftguard_replication SAFEBENCH_GPUS=0 SAFEBENCH_GPU_WAIT_H=0 SAFEBENCH_POLICY=openvla PYTHONPATH=src .venv/bin/python -u -m shiftguard.libero_baselines > logs/libero_bounded_resume.log 2>&1 &
echo $! > logs/libero_bounded.pid
cat logs/libero_bounded.pid
REMOTE

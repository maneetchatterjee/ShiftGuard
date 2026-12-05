#!/usr/bin/env bash
set -u
echo 'LOCAL WSL'
python3 - <<'PY'
import sys,importlib.util
print(sys.version)
print({m:importlib.util.find_spec(m) is not None for m in ['torch','mujoco','numpy','pytest','matplotlib','reportlab']})
PY
echo 'REMOTE LANDAU'
ssh -o BatchMode=yes -o ConnectTimeout=12 landau 'bash -s' <<'REMOTE'
hostname
pwd
command -v squeue || true
command -v sbatch || true
nvidia-smi --query-gpu=name,memory.free --format=csv,noheader || true
ls -d /work/paul/* /home/paul/* /home/paul/.[!.]* 2>/dev/null | head -70
find /work/paul /home/paul -maxdepth 3 -type d \( -iname '*safevla*' -o -iname '*openvla*' -o -iname '*libero*' -o -name envs \) 2>/dev/null | head -60
REMOTE

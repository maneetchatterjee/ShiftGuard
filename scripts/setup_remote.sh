#!/usr/bin/env bash
set -euo pipefail
ROOT=/work/paul/shiftguard_20261206_001
ssh -o BatchMode=yes landau "mkdir -p $ROOT"
tar -C /mnt/m/Prompt_CAM/ShiftGuard --exclude=.git --exclude=__pycache__ --exclude=.pytest_cache -czf /mnt/m/Prompt_CAM/ShiftGuard/outputs/source_initial.tar.gz src scripts configs vendor pyproject.toml
scp -q /mnt/m/Prompt_CAM/ShiftGuard/outputs/source_initial.tar.gz landau:$ROOT/source_initial.tar.gz
ssh -o BatchMode=yes landau 'bash -s' <<'REMOTE'
set -e
cd /work/paul/shiftguard_20261206_001
tar xzf source_initial.tar.gz
PY=/home/paul/maneet/envs/moonbot-x-py311/bin/python
$PY -m venv --system-site-packages .venv
.venv/bin/python - <<'PY'
import torch,mujoco,sys
print(sys.version,torch.__version__,mujoco.__version__,torch.cuda.is_available())
from pathlib import Path
p=Path('/home/paul/.cache/huggingface/hub/models--openvla--openvla-7b-finetuned-libero-spatial')
for snap in (p/'snapshots').glob('*'):
 print('openvla snapshot',snap.name,[(x.name,x.stat().st_size) for x in snap.glob('*') if x.is_file()][:25])
PY
find /home/paul -maxdepth 4 -type d -iname '*libero*' 2>/dev/null | head -20
REMOTE

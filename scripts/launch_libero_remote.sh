#!/usr/bin/env bash
set -euo pipefail
ROOT=/work/paul/shiftguard_20261206_001
tar -C /mnt/m/Prompt_CAM/ShiftGuard --exclude=__pycache__ -czf /mnt/m/Prompt_CAM/ShiftGuard/outputs/source_update.tar.gz src scripts configs
scp -q /mnt/m/Prompt_CAM/ShiftGuard/outputs/source_update.tar.gz landau:$ROOT/source_update.tar.gz
ssh -o BatchMode=yes landau 'bash -s' <<'REMOTE'
set -euo pipefail
cd /work/paul/shiftguard_20261206_001
tar xzf source_update.tar.gz
# Keep the inherited CUDA-12.1 torch rather than pip's incompatible latest CUDA build.
.venv/bin/python - <<'PY'
from pathlib import Path
import importlib.util,subprocess,sys
for name in ['torch','torchvision','triton']:
 s=importlib.util.find_spec(name)
 if s and s.origin and Path(s.origin).resolve().is_relative_to(Path(sys.prefix).resolve()):
  subprocess.run([sys.executable,'-m','pip','uninstall','-y',name],check=True)
PY
.venv/bin/python -m pip install --no-deps torchvision==0.19.1 >> logs/install_libero.log 2>&1
.venv/bin/python - <<'PY'
import torch,mujoco,transformers,tensorflow
print(torch.__version__,torch.cuda.is_available(),mujoco.__version__,transformers.__version__)
PY
if [ -f logs/libero_pilot.pid ] && kill -0 "$(cat logs/libero_pilot.pid)" 2>/dev/null; then
 echo ALREADY_RUNNING; exit 0
fi
nohup env CUDA_VISIBLE_DEVICES=0 MUJOCO_GL=egl PYOPENGL_PLATFORM=egl PYTHONPATH=src .venv/bin/python -u -m shiftguard.libero_pilot > logs/libero_pilot.log 2>&1 &
echo $! > logs/libero_pilot.pid
cat logs/libero_pilot.pid
REMOTE

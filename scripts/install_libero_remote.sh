#!/usr/bin/env bash
set -euo pipefail
ssh -o BatchMode=yes landau 'bash -s' <<'REMOTE'
set -euo pipefail
cd /work/paul/shiftguard_20261206_001
mkdir -p logs external
if [ ! -d external/LIBERO/.git ]; then git clone --depth 1 https://github.com/Lifelong-Robot-Learning/LIBERO.git external/LIBERO; fi
git -C external/LIBERO rev-parse HEAD > logs/libero_commit.txt
.venv/bin/python -m pip install 'mujoco==3.1.6' 'numpy==1.26.4' 'robosuite==1.4.1' 'transformers==4.40.1' 'tokenizers==0.19.1' 'timm==0.9.10' 'accelerate==0.30.1' 'tensorflow-cpu==2.15.0' 'bddl==1.0.1' 'easydict==1.13' 'cloudpickle==3.1.1' 'scikit-learn==1.7.2' 'gym==0.26.2' 'einops==0.8.1' 'sentencepiece==0.2.0' > logs/install_libero.log 2>&1
.venv/bin/python -m pip install --no-deps -e external/LIBERO >> logs/install_libero.log 2>&1
.venv/bin/python -m pip freeze > logs/environment_libero.txt
cat /home/paul/.libero/config.yaml 2>/dev/null || true
find external/LIBERO -maxdepth 3 -type d -name init_files
echo LIBERO_INSTALL_COMPLETE
REMOTE

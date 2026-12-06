#!/usr/bin/env bash
set -euo pipefail
ssh -o BatchMode=yes landau 'bash -s' <<'REMOTE'
cd /work/paul/shiftguard_20261206_001
tail -65 logs/libero_bounded_resume.log
sed -n '475,530p' /home/paul/.cache/huggingface/modules/transformers_modules/openvla/openvla-7b/47a0ec7fc4ec123775a391911046cf33cf9ed83f/modeling_prismatic.py
.venv/bin/python - <<'PY'
import inspect
from transformers.generation.utils import GenerationMixin
source=inspect.getsource(GenerationMixin._greedy_search).splitlines()
for i,line in enumerate(source):
 if 'while' in line or 'unfinished_sequences' in line or 'stopping_criteria' in line:print(i,line)
PY
REMOTE

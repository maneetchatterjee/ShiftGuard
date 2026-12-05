#!/usr/bin/env bash
ssh -o BatchMode=yes landau 'bash -s' <<'REMOTE'
cd /work/paul/shiftguard_20261206_001
head -65 logs/libero_pilot.log
find /home/paul/.cache/huggingface/modules -maxdepth 5 -name '*prismatic*' 2>/dev/null | head -20
.venv/bin/python - <<'PY'
from huggingface_hub.constants import HF_HUB_CACHE
import os,json
from pathlib import Path
print('cache',HF_HUB_CACHE)
for k in ['HF_HOME','TRANSFORMERS_CACHE','HF_HUB_CACHE','HF_ENDPOINT']:
 print(k,os.environ.get(k))
p=Path('/home/paul/.cache/huggingface/hub/models--openvla--openvla-7b-finetuned-libero-spatial/snapshots/962318cec55ac10993ff0f5f43eda9a270b4c873')
print('auto_map',json.loads((p/'config.json').read_text()).get('auto_map'))
print('preprocessor',json.loads((p/'preprocessor_config.json').read_text()).get('auto_map'))
PY
REMOTE

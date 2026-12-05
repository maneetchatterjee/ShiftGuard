#!/usr/bin/env bash
ssh -o BatchMode=yes -o ConnectTimeout=12 landau 'bash -s' <<'REMOTE'
find /work/paul /home/paul/maneet -maxdepth 2 -iname '*safe*' -o -maxdepth 2 -iname '*libero*' -o -maxdepth 2 -iname '*openvla*' 2>/dev/null
for exe in /home/paul/maneet/envs/moonbot-x-py311/bin/python /home/paul/miniconda3/envs/maneet/bin/python /home/paul/miniconda3/bin/python; do
  if [ -x "$exe" ]; then
    "$exe" - <<'PY'
import sys,importlib.util
print(sys.executable)
print({m:importlib.util.find_spec(m) is not None for m in ['torch','mujoco','libero','robosuite','transformers','numpy','pytest','matplotlib','scipy','sklearn']})
PY
  fi
done
find /home/paul/.cache/huggingface/hub -maxdepth 1 -iname '*vla*' 2>/dev/null
REMOTE

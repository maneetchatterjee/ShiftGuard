#!/usr/bin/env bash
set -euo pipefail
ROOT=/work/paul/shiftguard_20261206_001
DEST=/mnt/m/Prompt_CAM/ShiftGuard/results/libero_reproduction
mkdir -p "$DEST" /mnt/m/Prompt_CAM/ShiftGuard/results/remote_logs
for file in pilot.json completed.json task0_init48.json.gz task5_init48.json.gz task0_init48.mp4 task5_init48.mp4 task0_init48_last.png task5_init48_last.png; do
  scp -q "landau:$ROOT/results/libero_reproduction/$file" "$DEST/$file"
done
scp -q "landau:$ROOT/logs/libero_pilot.log" /mnt/m/Prompt_CAM/ShiftGuard/results/remote_logs/
scp -q "landau:$ROOT/logs/libero_commit.txt" /mnt/m/Prompt_CAM/ShiftGuard/results/remote_logs/
ssh -o BatchMode=yes landau "cd $ROOT && .venv/bin/python -m pip freeze" > /mnt/m/Prompt_CAM/ShiftGuard/results/remote_logs/environment_libero.txt

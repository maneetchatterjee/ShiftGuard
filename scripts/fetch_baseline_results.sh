#!/usr/bin/env bash
set -euo pipefail
ROOT=/work/paul/shiftguard_20261206_001
DEST=/mnt/m/Prompt_CAM/ShiftGuard/results/libero_replication
mkdir -p "$DEST"
ssh -o BatchMode=yes landau 'bash -s' <<'REMOTE'
set -euo pipefail
cd /work/paul/shiftguard_20261206_001
test -f vendor/safevla/results/libero_shiftguard_replication/bounded_preview/completion.json
tar -C vendor/safevla/results/libero_shiftguard_replication/bounded_preview -czf results/libero_replication.tar.gz .
REMOTE
scp -q "landau:$ROOT/results/libero_replication.tar.gz" /mnt/m/Prompt_CAM/ShiftGuard/outputs/libero_baselines.tar.gz
tar -xzf /mnt/m/Prompt_CAM/ShiftGuard/outputs/libero_baselines.tar.gz -C "$DEST"
scp -q "landau:$ROOT/vendor/safevla/checkpoints/libero_shiftguard_replication/gains.json" "$DEST/gains.json"
for name in libero_bounded.log libero_bounded_resume.log libero_bounded_original_runner.py libero_bounded_resume_time.txt libero_gain_calibration.log; do
  scp -q "landau:$ROOT/logs/$name" /mnt/m/Prompt_CAM/ShiftGuard/results/remote_logs/
done

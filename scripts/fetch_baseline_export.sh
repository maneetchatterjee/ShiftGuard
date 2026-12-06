#!/usr/bin/env bash
set -euo pipefail
ROOT=/work/paul/shiftguard_20261206_001
DEST=/mnt/m/Prompt_CAM/ShiftGuard/results/libero_replication
mkdir -p "$DEST"
timeout 45 ssh -o BatchMode=yes -o ConnectTimeout=12 -o ConnectionAttempts=1 landau 'bash -s' <<'REMOTE'
set -euo pipefail
cd /work/paul/shiftguard_20261206_001
test -f vendor/safevla/results/libero_shiftguard_replication/bounded_preview/completion.json
tar -czf results/libero_export.tar.gz \
  -C /work/paul/shiftguard_20261206_001/vendor/safevla/results/libero_shiftguard_replication/bounded_preview . \
  -C /work/paul/shiftguard_20261206_001/vendor/safevla/checkpoints/libero_shiftguard_replication gains.json \
  -C /work/paul/shiftguard_20261206_001/logs libero_bounded.log libero_bounded_resume.log libero_bounded_original_runner.py libero_bounded_resume_time.txt libero_gain_calibration.log
REMOTE
timeout 60 scp -o ConnectTimeout=12 -o ConnectionAttempts=1 -q "landau:$ROOT/results/libero_export.tar.gz" /mnt/m/Prompt_CAM/ShiftGuard/outputs/libero_export.tar.gz
tar -xzf /mnt/m/Prompt_CAM/ShiftGuard/outputs/libero_export.tar.gz -C "$DEST"

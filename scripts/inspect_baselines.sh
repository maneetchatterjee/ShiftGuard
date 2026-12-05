#!/usr/bin/env bash
set -euo pipefail
ssh -o BatchMode=yes landau 'bash -s' <<'REMOTE'
cd /work/paul/shiftguard_20261206_001
tail -30 logs/libero_gain_calibration.log
if [ -f logs/libero_baselines.pid ]; then ps -p "$(cat logs/libero_baselines.pid)" -o pid,stat,etime,args; fi
if [ -f vendor/safevla/checkpoints/libero_shiftguard_replication/gains.json ]; then cat vendor/safevla/checkpoints/libero_shiftguard_replication/gains.json; fi
REMOTE

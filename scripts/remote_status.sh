#!/usr/bin/env bash
ssh -o BatchMode=yes -o ConnectTimeout=12 landau 'bash -s' <<'REMOTE'
cd /work/paul/shiftguard_20261206_001
echo 'INSTALL'
tail -8 logs/install_libero.log 2>/dev/null || true
echo 'GPU'
nvidia-smi --query-gpu=index,name,memory.free,utilization.gpu --format=csv,noheader
echo 'LIBERO PILOT'
tail -12 logs/libero_pilot.log 2>/dev/null || true
echo 'DIAGNOSTIC'
tail -8 results/diagnostic/progress.log 2>/dev/null || true
REMOTE

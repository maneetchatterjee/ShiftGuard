#!/usr/bin/env bash
set -euo pipefail
ssh -o BatchMode=yes -o ConnectTimeout=12 landau 'bash -s' <<'REMOTE'
cd /work/paul/shiftguard_20261206_001
echo 'BOUNDED LIBERO'
if [ -f logs/libero_bounded_resume.log ]; then tail -12 logs/libero_bounded_resume.log;else tail -5 logs/libero_bounded.log;fi
echo 'GPU'
nvidia-smi --query-gpu=index,memory.free,utilization.gpu --format=csv,noheader
echo 'RECORDED TRACES'
find vendor/safevla/results/libero_shiftguard_replication/bounded_preview -name '*.json.gz' 2>/dev/null | wc -l
REMOTE

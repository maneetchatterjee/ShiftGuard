#!/usr/bin/env bash
set -euo pipefail
ssh -o BatchMode=yes -o ConnectTimeout=12 landau 'bash -s' <<'REMOTE'
cd /work/paul/shiftguard_20261206_001
echo 'BOUNDED LIBERO'
tail -5 logs/libero_bounded.log
echo 'GPU'
nvidia-smi --query-gpu=index,memory.free,utilization.gpu --format=csv,noheader
echo 'RECORDED TRACES'
find vendor/safevla/results/libero_shiftguard_replication/bounded_preview -name '*.json.gz' 2>/dev/null | wc -l
REMOTE

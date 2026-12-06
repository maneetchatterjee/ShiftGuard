#!/usr/bin/env bash
set -euo pipefail
ssh -o BatchMode=yes -o ConnectTimeout=12 landau 'bash -s' <<'REMOTE'
cd /work/paul/shiftguard_20261206_001
date -Is
if [ -f logs/libero_bounded.pid ]; then
  pid=$(cat logs/libero_bounded.pid)
  ps -p "$pid" -o pid,stat,etime,time,%cpu,wchan,args || true
  if [ -e "/proc/$pid/cwd" ]; then readlink "/proc/$pid/cwd"; fi
fi
stat -c '%y %s %n' logs/libero_bounded.log
tail -12 logs/libero_bounded.log
find vendor/safevla/results/libero_shiftguard_replication/bounded_preview -name 'completion.json' -print
REMOTE

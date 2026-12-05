#!/usr/bin/env bash
ssh -o BatchMode=yes -o ConnectTimeout=12 landau 'bash -s' <<'REMOTE'
ls -d /work/paul/*safe* /work/paul/*vla* /home/paul/maneet/* /home/paul/maneet/envs/* /work/paul/envs/* /home/paul/miniconda3/envs/* 2>/dev/null
find /work/paul /home/paul/maneet /home/paul/.cache/huggingface -maxdepth 5 \( -name risk.pt -o -name policy.pt -o -iname '*safevla*' -o -iname '*libero*' -o -iname '*openvla*' \) 2>/dev/null | head -100
REMOTE

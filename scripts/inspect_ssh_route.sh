#!/usr/bin/env bash
set -euo pipefail
for host in landau gateway tetra-temp; do
  echo "$host"
  ssh -G "$host" 2>/dev/null | awk '$1 ~ /^(hostname|user|port|proxyjump|proxycommand|controlpath|controlmaster)$/ {print}'
done

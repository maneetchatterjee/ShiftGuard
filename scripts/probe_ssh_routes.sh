#!/usr/bin/env bash
set +e
echo 'configured gateway route'
timeout 18 ssh -o BatchMode=yes -o ConnectTimeout=8 -o ConnectionAttempts=1 landau 'echo SHIFTGUARD_ROUTE_OK'
echo "status=$?"
echo 'existing alternate tunnel to the same authorized target'
timeout 18 ssh -o BatchMode=yes -o ConnectTimeout=8 -o ConnectionAttempts=1 -o 'ProxyCommand=ssh -o BatchMode=yes -o ConnectTimeout=8 -W %h:%p tetra-temp' landau 'echo SHIFTGUARD_ROUTE_OK'
echo "status=$?"

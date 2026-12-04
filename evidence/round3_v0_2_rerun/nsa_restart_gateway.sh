#!/bin/bash
set -e
export XDG_RUNTIME_DIR=/tmp/xdg-runtime-box-3
export OPENSHELL_LOCAL_TLS_DIR=$HOME/.local/state/openshell/tls
export OPENSHELL_COMPUTE_DRIVER=podman
GPID=$(pgrep -f 'openshell-gateway$' | head -1 || true)
if [ -n "$GPID" ]; then kill "$GPID"; sleep 2; fi
if [ ! -S "$XDG_RUNTIME_DIR/podman/podman.sock" ]; then
  mkdir -p "$XDG_RUNTIME_DIR/podman"
  nohup podman system service --time=0 unix://$XDG_RUNTIME_DIR/podman/podman.sock >/tmp/podman_svc.log 2>&1 &
  sleep 2
fi
nohup openshell-gateway >/workspace/openshell-battery-v02-2026-12-03/logs/gateway_stdout.log 2>&1 &
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15; do
  if openshell status 2>/dev/null | grep -q Connected; then exit 0; fi
  sleep 2
done
exit 1

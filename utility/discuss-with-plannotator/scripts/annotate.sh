#!/usr/bin/env bash
set -euo pipefail

if [ "${1:-}" = "-h" ] || [ "${1:-}" = "--help" ] || [ "$#" -lt 1 ]; then
  printf 'usage: annotate.sh <file> [extra plannotator annotate flags...]\n'
  [ "$#" -ge 1 ] && exit 0 || exit 1
fi

target=$1
shift

env_args=("PLANNOTATOR_BROWSER=none")

if command -v tailscale >/dev/null 2>&1 && tailscale status >/dev/null 2>&1; then
  port=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1",0)); print(s.getsockname()[1]); s.close()')
  env_args+=(
    "PLANNOTATOR_REMOTE=1"
    "PLANNOTATOR_PORT=$port"
    "PLANNOTATOR_URL_HOST=auto"
  )
fi

exec env "${env_args[@]}" plannotator annotate "$target" --gate --json "$@"

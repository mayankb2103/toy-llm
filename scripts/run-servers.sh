#!/usr/bin/env bash

set -Eeuo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

PORT="${TOYLLM_WEB_PORT:-8501}"
SERVER_PID=""

if ! command -v uv >/dev/null 2>&1; then
  echo "uv is required. Install it from https://docs.astral.sh/uv/." >&2
  exit 1
fi

stop_servers() {
  local exit_code="$1"
  trap - EXIT INT TERM

  echo
  echo "Stopping ToyLLM..."
  if [[ -n "$SERVER_PID" ]] && kill -0 "$SERVER_PID" 2>/dev/null; then
    kill "$SERVER_PID"
    wait "$SERVER_PID" 2>/dev/null || true
  fi

  exit "$exit_code"
}

trap 'stop_servers $?' EXIT
trap 'stop_servers 130' INT TERM

echo "Starting ToyLLM: http://127.0.0.1:${PORT}"
echo "Use the Debug mode toggle in the web sidebar."
echo "Press Ctrl+C to stop."
echo

uv run toyllm-web \
  --port "$PORT" \
  --log-level WARNING \
  --chunk-delay 0.04 &
SERVER_PID="$!"

if wait "$SERVER_PID"; then
  exit_code=0
else
  exit_code=$?
fi
echo "ToyLLM exited with status ${exit_code}." >&2
exit "$exit_code"

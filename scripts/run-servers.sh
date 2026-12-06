#!/usr/bin/env bash

set -Eeuo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

DEBUG_PORT="${TOYLLM_DEBUG_PORT:-8501}"
LATENCY_PORT="${TOYLLM_LATENCY_PORT:-8502}"
SERVER_PIDS=()

if [[ "$DEBUG_PORT" == "$LATENCY_PORT" ]]; then
  echo "Debug and latency ports must be different." >&2
  exit 1
fi

if ! command -v uv >/dev/null 2>&1; then
  echo "uv is required. Install it from https://docs.astral.sh/uv/." >&2
  exit 1
fi

prefix_output() {
  local label="$1"

  while IFS= read -r line || [[ -n "$line" ]]; do
    printf '[%s] %s\n' "$label" "$line"
  done
}

stop_servers() {
  local exit_code="$1"
  trap - EXIT INT TERM

  echo
  echo "Stopping ToyLLM servers..."
  for pid in "${SERVER_PIDS[@]}"; do
    if kill -0 "$pid" 2>/dev/null; then
      kill "$pid"
    fi
  done

  for pid in "${SERVER_PIDS[@]}"; do
    wait "$pid" 2>/dev/null || true
  done

  exit "$exit_code"
}

trap 'stop_servers $?' EXIT
trap 'stop_servers 130' INT TERM

echo "Starting ToyLLM servers:"
echo "  Debug:   http://127.0.0.1:${DEBUG_PORT}"
echo "  Latency: http://127.0.0.1:${LATENCY_PORT}"
echo "Press Ctrl+C to stop both."
echo

uv run toyllm-web \
  --port "$DEBUG_PORT" \
  --log-level DEBUG \
  --chunk-delay 0.04 \
  > >(prefix_output "debug:${DEBUG_PORT}") 2>&1 &
SERVER_PIDS+=("$!")

uv run toyllm-web \
  --port "$LATENCY_PORT" \
  --log-level WARNING \
  --chunk-delay 0 \
  > >(prefix_output "latency:${LATENCY_PORT}") 2>&1 &
SERVER_PIDS+=("$!")

while true; do
  for pid in "${SERVER_PIDS[@]}"; do
    if ! kill -0 "$pid" 2>/dev/null; then
      if wait "$pid"; then
        exit_code=0
      else
        exit_code=$?
      fi
      echo "A ToyLLM server exited with status ${exit_code}." >&2
      exit "$exit_code"
    fi
  done
  sleep 1
done

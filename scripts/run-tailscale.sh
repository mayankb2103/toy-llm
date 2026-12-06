#!/usr/bin/env bash

set -Eeuo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

PORT="${TOYLLM_TAILSCALE_PORT:-8510}"
APP_PID=""
SERVE_PID=""
CAFFEINATE_PID=""

tailscale_command() {
  local app_cli="/Applications/Tailscale.app/Contents/MacOS/Tailscale"

  if [[ -x "$app_cli" ]]; then
    printf '%s\n' "$app_cli"
    return
  fi
  if command -v tailscale >/dev/null 2>&1; then
    command -v tailscale
    return
  fi

  echo "Tailscale CLI is unavailable. Install Tailscale and enable CLI integration." >&2
  exit 1
}

TAILSCALE="$(tailscale_command)"
export TAILSCALE_BE_CLI=1

stop_services() {
  local exit_code="$1"
  trap - EXIT INT TERM

  echo
  echo "Stopping ToyLLM Tailscale access..."
  for pid in "$CAFFEINATE_PID" "$SERVE_PID" "$APP_PID"; do
    if [[ -n "$pid" ]] && kill -0 "$pid" 2>/dev/null; then
      kill "$pid"
    fi
  done
  for pid in "$CAFFEINATE_PID" "$SERVE_PID" "$APP_PID"; do
    if [[ -n "$pid" ]]; then
      wait "$pid" 2>/dev/null || true
    fi
  done

  exit "$exit_code"
}

trap 'stop_services $?' EXIT
trap 'stop_services 130' INT TERM

if ! command -v uv >/dev/null 2>&1; then
  echo "uv is required. Install it from https://docs.astral.sh/uv/." >&2
  exit 1
fi

if lsof -nP -iTCP:"$PORT" -sTCP:LISTEN 2>/dev/null | grep -q LISTEN; then
  echo "Port $PORT is already in use; no services were changed." >&2
  exit 1
fi

STATUS_JSON="$("$TAILSCALE" status --json)"
BACKEND_STATE="$(
  python3 -c 'import json,sys; print(json.load(sys.stdin).get("BackendState", ""))' \
    <<<"$STATUS_JSON"
)"
HOSTNAME="$(
  python3 -c \
    'import json,sys; print(json.load(sys.stdin).get("Self", {}).get("DNSName", "").rstrip("."))' \
    <<<"$STATUS_JSON"
)"

if [[ "$BACKEND_STATE" != "Running" || -z "$HOSTNAME" ]]; then
  echo "Tailscale is not connected; no services were changed." >&2
  exit 1
fi

if [[ "$("$TAILSCALE" serve status --json)" != "{}" ]]; then
  echo "Tailscale Serve already has a configuration; no services were changed." >&2
  exit 1
fi

echo "Starting ToyLLM locally on http://127.0.0.1:${PORT}..."
uv run toyllm-web \
  --port "$PORT" \
  --log-level DEBUG \
  --chunk-delay 0.04 &
APP_PID="$!"

for _ in {1..60}; do
  if ! kill -0 "$APP_PID" 2>/dev/null; then
    echo "ToyLLM exited before becoming ready." >&2
    exit 1
  fi
  if curl --fail --silent "http://127.0.0.1:${PORT}/_stcore/health" >/dev/null; then
    break
  fi
  sleep 0.25
done

if ! curl --fail --silent "http://127.0.0.1:${PORT}/_stcore/health" >/dev/null; then
  echo "ToyLLM did not become ready." >&2
  exit 1
fi

echo "Starting tailnet-only HTTPS access..."
"$TAILSCALE" serve "$PORT" &
SERVE_PID="$!"

for _ in {1..60}; do
  if ! kill -0 "$SERVE_PID" 2>/dev/null; then
    echo "Tailscale Serve exited before becoming ready." >&2
    exit 1
  fi
  if "$TAILSCALE" serve status --json | grep -q "http://127.0.0.1:${PORT}"; then
    echo
    echo "ToyLLM is available on your tailnet:"
    echo "  https://${HOSTNAME}/"
    echo
    echo "Only devices permitted by your tailnet policy can connect."
    echo "Press Ctrl+C to stop ToyLLM and remove this Serve configuration."
    break
  fi
  sleep 0.25
done

if ! "$TAILSCALE" serve status --json | grep -q "http://127.0.0.1:${PORT}"; then
  echo "Tailscale Serve did not become ready." >&2
  exit 1
fi

if command -v caffeinate >/dev/null 2>&1; then
  caffeinate -i -w "$$" &
  CAFFEINATE_PID="$!"
fi

while kill -0 "$APP_PID" 2>/dev/null && kill -0 "$SERVE_PID" 2>/dev/null; do
  sleep 1
done

echo "ToyLLM or Tailscale Serve stopped unexpectedly." >&2
exit 1

#!/usr/bin/env bash

set -Eeuo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

TOYLLM_PORT="${TOYLLM_TAILSCALE_PORT:-8510}"
PORTAL_PORT="${TOYLLM_PORTAL_PORT:-8512}"
MYFINANCE_DIR="${MYFINANCE_DIR:-$ROOT_DIR/../myFinance}"
MYFINANCE_HTTPS_PORT=8443
JELLYFIN_HTTPS_PORT=8444
TOYLLM_HTTPS_PORT=8445

APP_PID=""
PORTAL_PID=""
CAFFEINATE_PID=""
MYFINANCE_STARTED=false
SERVE_PIDS=()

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

myfinance_command() {
  "$MYFINANCE_DIR/.venv/bin/python" -m scripts.remote_server "$@"
}

start_serve() {
  local https_port="$1"
  local target_port="$2"
  local pid

  "$TAILSCALE" serve --https="$https_port" "$target_port" &
  pid="$!"
  SERVE_PIDS+=("$pid")

  for _ in {1..80}; do
    if ! kill -0 "$pid" 2>/dev/null; then
      echo "Tailscale Serve on HTTPS port $https_port exited before readiness." >&2
      exit 1
    fi
    if "$TAILSCALE" serve status --json \
      | grep -q "http://127.0.0.1:${target_port}"; then
      return
    fi
    sleep 0.25
  done

  echo "Tailscale Serve on HTTPS port $https_port did not become ready." >&2
  exit 1
}

stop_services() {
  local exit_code="$1"
  local pids=()
  trap - EXIT INT TERM

  echo
  echo "Stopping tailnet application hub..."
  for pid in "$CAFFEINATE_PID" "$PORTAL_PID" "$APP_PID"; do
    if [[ -n "$pid" ]]; then
      pids+=("$pid")
    fi
  done
  if (( ${#SERVE_PIDS[@]} )); then
    pids+=("${SERVE_PIDS[@]}")
  fi

  if (( ${#pids[@]} )); then
    for pid in "${pids[@]}"; do
      if kill -0 "$pid" 2>/dev/null; then
        kill "$pid"
      fi
    done
    for pid in "${pids[@]}"; do
      wait "$pid" 2>/dev/null || true
    done
  fi
  if [[ "$MYFINANCE_STARTED" == true ]]; then
    (
      cd "$MYFINANCE_DIR"
      myfinance_command stop
    ) || true
  fi

  exit "$exit_code"
}

trap 'stop_services $?' EXIT
trap 'stop_services 130' INT TERM

if ! command -v uv >/dev/null 2>&1; then
  echo "uv is required. Install it from https://docs.astral.sh/uv/." >&2
  exit 1
fi
if [[ ! -x "$MYFINANCE_DIR/.venv/bin/python" ]]; then
  echo "myFinance is unavailable at $MYFINANCE_DIR." >&2
  exit 1
fi

for port in "$TOYLLM_PORT" "$PORTAL_PORT"; do
  if lsof -nP -iTCP:"$port" -sTCP:LISTEN 2>/dev/null | grep -q LISTEN; then
    echo "Port $port is already in use; no services were changed." >&2
    exit 1
  fi
done

if ! curl --fail --silent --max-time 3 http://127.0.0.1:8096/ >/dev/null; then
  echo "Jellyfin is not available on port 8096; no services were changed." >&2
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

EXISTING_SERVE="$("$TAILSCALE" serve status --json)"
if ! EXISTING_SERVE="$EXISTING_SERVE" python3 - "$HOSTNAME" "$MYFINANCE_HTTPS_PORT" <<'PY'
import json
import os
import sys

hostname = sys.argv[1]
port = int(sys.argv[2])
status = json.loads(os.environ["EXISTING_SERVE"])
allowed = f"{hostname}:{port}"
for entry in status.get("Foreground", {}).values():
    for authority in entry.get("Web", {}):
        if authority != allowed:
            raise SystemExit(1)
PY
then
  echo "An unrelated Tailscale Serve endpoint already exists; no services were changed." >&2
  exit 1
fi

MYFINANCE_STATUS="$(
  cd "$MYFINANCE_DIR"
  myfinance_command status
)"
if [[ "$MYFINANCE_STATUS" == "No managed remote server is running;"* ]]; then
  echo "Starting myFinance on isolated HTTPS port $MYFINANCE_HTTPS_PORT..."
  (
    cd "$MYFINANCE_DIR"
    myfinance_command start --mode real
  )
  MYFINANCE_STARTED=true
elif [[ "$MYFINANCE_STATUS" != "Managed remote server: ready"* ]]; then
  echo "myFinance is not ready: $MYFINANCE_STATUS" >&2
  exit 1
fi

echo "Starting ToyLLM locally on http://127.0.0.1:${TOYLLM_PORT}..."
uv run toyllm-web \
  --port "$TOYLLM_PORT" \
  --log-level WARNING \
  --chunk-delay 0.04 &
APP_PID="$!"

echo "Starting tailnet landing portal on http://127.0.0.1:${PORTAL_PORT}..."
TOYLLM_TAILNET_HOST="$HOSTNAME" TOYLLM_PORTAL_PORT="$PORTAL_PORT" \
  uv run python scripts/tailnet_portal.py &
PORTAL_PID="$!"

for _ in {1..80}; do
  if ! kill -0 "$APP_PID" 2>/dev/null || ! kill -0 "$PORTAL_PID" 2>/dev/null; then
    echo "A local application exited before becoming ready." >&2
    exit 1
  fi
  if curl --fail --silent "http://127.0.0.1:${TOYLLM_PORT}/_stcore/health" >/dev/null \
    && curl --fail --silent "http://127.0.0.1:${PORTAL_PORT}/healthz" >/dev/null; then
    break
  fi
  sleep 0.25
done

if ! curl --fail --silent "http://127.0.0.1:${TOYLLM_PORT}/_stcore/health" >/dev/null \
  || ! curl --fail --silent "http://127.0.0.1:${PORTAL_PORT}/healthz" >/dev/null; then
  echo "The portal or ToyLLM did not become ready." >&2
  exit 1
fi

start_serve 443 "$PORTAL_PORT"
start_serve "$JELLYFIN_HTTPS_PORT" 8096
start_serve "$TOYLLM_HTTPS_PORT" "$TOYLLM_PORT"

SERVE_STATUS="$("$TAILSCALE" serve status --json)"
if ! grep -q "http://127.0.0.1:${PORTAL_PORT}" <<<"$SERVE_STATUS" \
  || ! grep -q "http://127.0.0.1:8096" <<<"$SERVE_STATUS" \
  || ! grep -q "http://127.0.0.1:${TOYLLM_PORT}" <<<"$SERVE_STATUS"; then
  echo "The shared Tailscale Serve configuration did not become ready." >&2
  exit 1
fi

if command -v caffeinate >/dev/null 2>&1; then
  caffeinate -i -w "$$" &
  CAFFEINATE_PID="$!"
fi

echo
echo "Tailnet application hub is available:"
echo "  Portal:    https://${HOSTNAME}/"
echo "  myFinance: https://${HOSTNAME}/myFinance → :${MYFINANCE_HTTPS_PORT}"
echo "  Jellyfin:  https://${HOSTNAME}/jellyfin  → :${JELLYFIN_HTTPS_PORT}"
echo "  ToyLLM:    https://${HOSTNAME}/toyllm    → :${TOYLLM_HTTPS_PORT}"
echo
echo "The applications use separate browser origins despite the portal paths."
echo "Press Ctrl+C to stop the portal and ToyLLM routes."

while kill -0 "$APP_PID" 2>/dev/null && kill -0 "$PORTAL_PID" 2>/dev/null; do
  for pid in "${SERVE_PIDS[@]}"; do
    if ! kill -0 "$pid" 2>/dev/null; then
      echo "A Tailscale Serve endpoint stopped unexpectedly." >&2
      exit 1
    fi
  done
  sleep 1
done

echo "The portal or ToyLLM stopped unexpectedly." >&2
exit 1

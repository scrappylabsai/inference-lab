#!/usr/bin/env bash
# Qwen4-35B-A3B on ONE DGX Spark with Flare -- the launcher we measured with (Flare v0.6.2, 2026-12-05). SparkTrack kit.
# Set BIND to your LAN address if your network device is not enP7s7. Needs the core in the local Flare cache first:
#   flare pull JMNI-Labs/Qwen4-35B-A3B-FLARE --revision gb10-tp1   (and their publisher.json next to this script)
# Prebuilt signed core from the local Flare cache; never contacts Hugging Face (--offline).
set -euo pipefail
FLARE="${FLARE:-$HOME/opt/flare/flare}"
REPO="${REPO:-JMNI-Labs/Qwen4-35B-A3B-FLARE}"; REV="${REV:-gb10-tp1}"
KEY="${KEY:-db3c7645da6e0e04b4ca6dcc031286f476827d15d58b461d6db522f966f2d44d}"   # JMNI-Labs signing key, read from their publisher.json 12-05
PUBLISHER="${PUBLISHER:-JMNI-Labs}"
SERVED="${SERVED:-qwen4-35b-a3b}"
BIND="${BIND:-$(ip -4 -o addr show dev enP7s7 | awk '{print $4}' | cut -d/ -f1 | head -1)}"
PORT="${PORT:-8099}"
MEM_LIMIT="${MEM_LIMIT:-0.62}"          # same budget as the vLLM lane; GB10 freezes instead of OOM-killing
STATE="$HOME/.local/state/qwen4-flare"; mkdir -p "$STATE"
awk -v m="$MEM_LIMIT" 'BEGIN{ if (m+0 > 0.68 || m+0 <= 0) exit 1 }' || { echo "MEM_LIMIT $MEM_LIMIT outside (0, 0.68]"; exit 2; }
[ -n "$BIND" ] || { echo "no LAN address"; exit 2; }
# one model server per Spark: refuse to start beside the vLLM lane
if docker ps --format "{{.Names}}" 2>/dev/null | grep -qx qwen4-spark; then echo "qwen4-spark (vLLM) is running; stop it first"; exit 4; fi
sync; echo 3 | sudo -n tee /proc/sys/vm/drop_caches >/dev/null || { echo "could not drop the page cache"; exit 3; }
"$FLARE" run "$REPO" --revision "$REV" --offline \
  --publisher-keys "${PUBLISHER_KEYS:-$(dirname "$0")/jmni-publisher.json}" --dangerously-approve-key "$KEY" --dangerously-accept-publisher "$PUBLISHER" \
  --host "$BIND" --port "$PORT" --no-advertise --served-model-name "$SERVED" \
  --memory-limit "$MEM_LIMIT" ${EXTRA_ARGS:-} &
FPID=$!
# memory guard: 1 s samples; stops the flare process this script started if MemAvailable < 10 GiB
( low_f=999; low_a=999
  while sleep 1; do
    kill -0 "$FPID" 2>/dev/null || exit 0
    f=$(awk '/^MemFree:/{print int($2/1048576)}' /proc/meminfo); a=$(awk '/^MemAvailable:/{print int($2/1048576)}' /proc/meminfo)
    [ "$f" -lt "$low_f" ] && low_f=$f; [ "$a" -lt "$low_a" ] && low_a=$a
    echo "$(date +%FT%T) minMemFree=${low_f}GiB minMemAvailable=${low_a}GiB" > "$STATE/memguard_low.txt"
    if [ "$f" -lt 6 ]; then sync; echo 1 | sudo -n tee /proc/sys/vm/drop_caches >/dev/null; echo "$(date +%FT%T) dropped page cache (MemFree ${f} GiB)" >> "$STATE/memguard.log"; fi
    if [ "$a" -lt 10 ]; then echo "$(date +%FT%T) KILL flare pid $FPID: MemAvailable ${a} GiB" >> "$STATE/memguard.log"; kill -KILL "$FPID"; exit 0; fi
  done ) &
GUARD=$!
trap 'kill "$GUARD" 2>/dev/null; kill -TERM "$FPID" 2>/dev/null' EXIT INT TERM
wait "$FPID"

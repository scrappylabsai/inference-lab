#!/usr/bin/env bash
# One run of our standard battery against any OpenAI-compatible server.
# Usage: battery.sh LABEL BASE MODEL [needle sizes in K tokens...]   e.g. battery.sh mylane http://YOUR-SERVER:8888/v1 my-model 32 128 220
# Speed (one user), reasoning set at high and xhigh, long-document recall, tools + image smoke test, eyes test.
set -uo pipefail
L="$1"; B="$2"; M="$3"; shift 3; SIZES=("${@:-32 128 220}")
H="$(cd "$(dirname "$0")" && pwd)"; R="${OUT:-$H/out}"; mkdir -p "$R"
curl -s -m 10 "$B/models" | grep -q "\"$M\"" || { echo "server does not list $M"; exit 1; }
echo "== $L smoke $(date +%T)";          python3 "$H/smoke.py" "$B" "$M" 2>&1 | tee "$R/smoke-$L.txt" | cut -c1-300
echo "== $L speed $(date +%T)";          python3 "$H/tps.py" "$B" "$M" 3 2>&1 | tee "$R/speed-$L.txt" | grep MEDIAN
echo "== $L thinkset high $(date +%T)";  python3 "$H/thinkset.py" "$B" "$M" "$L" high  2>&1 | tee "$R/thinkset-$L-high.txt"  | grep THINKSET
echo "== $L thinkset xhigh $(date +%T)"; python3 "$H/thinkset.py" "$B" "$M" "$L" xhigh 2>&1 | tee "$R/thinkset-$L-xhigh.txt" | grep THINKSET
echo "== $L needle $(date +%T)";         python3 "$H/needle.py" "$B" "$M" ${SIZES[@]} 2>&1 | tee "$R/needle-$L.txt" | grep NEEDLE
echo "== $L eyes $(date +%T)"
( cd "$H/eyes" && [ -f key.json ] || python3 gen.py >/dev/null
  cd "$H/eyes" && EYES_MODEL=$M timeout 900 python3 run.py "$L" "$B/chat/completions" > "$R/eyes-$L.txt" 2>&1; python3 score.py "$L" > "$R/eyes-score-$L.txt" 2>&1 )
tail -1 "$R/eyes-score-$L.txt"
echo "== $L done $(date +%T)"

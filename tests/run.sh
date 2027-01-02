#!/usr/bin/env bash
# All checks before a change to the roadmap is offered: bash tests/run.sh          One: bash tests/run.sh ui_page4
# Needs node 22+, python3 with playwright (pip install playwright) and Chrome.
from=$PWD; cd "$(dirname "$0")" || exit 1
export PORT=${PORT:-8799} SHOTS=${SHOTS:-/tmp/roadmap-shots} PYTHONDONTWRITEBYTECODE=1; mkdir -p "$SHOTS"
up(){ node server.mjs >"$SHOTS/server.log" 2>&1 & pid=$!; for _ in $(seq 40); do curl -s -o /dev/null "http://127.0.0.1:$PORT/__state" && return; sleep .2; done; cat "$SHOTS/server.log"; return 1; }
down(){ kill "$pid" 2>/dev/null; wait "$pid" 2>/dev/null; }
python3 -c 'import playwright' 2>/dev/null || pip install -q playwright --break-system-packages || exit 1
if [ "$1" = shot ]; then shift; o=$1; shift; case $o in /*) ;; *) o=$from/$o;; esac; up && python3 shot.py "$o" "$@"; r=$?; down; exit $r; fi
python3 syntax.py || exit 1
all="ui_rollover ui_page4 ui_edit_size ui_sync ui_reminder ui_conflict ui_steady ui_when api_briefing api_market api_independence api_found api_push ui_domino ui_ideal ui_bucket ui_align ui_independence ui_prompts ui_found ui_donelog ui_criterion ui_timetable ui_calwidth ui_phone_filter ui_calendar ui_memo_scroll ui_drag ui_caltools ui_repeat ui_weekday ui_phone_rows ui_lines ui_todaypomo ui_steps"
# Each test has a server and a port of its own, so several run side by side. JOBS=1 runs them one after another.
JOBS=${JOBS:-$(( $(nproc)*3 ))}; out=$(mktemp -d); base=$PORT
one(){ local t=$1 began=$SECONDS r=1 try; export PORT=$2
  for try in 1 2; do # a second look only for a failure that may come from the crowd
    node server.mjs >"$out/$t.server" 2>&1 & local pid=$!
    for _ in $(seq 60); do curl -s -o /dev/null "http://127.0.0.1:$PORT/__state" && break; sleep .2; done
    if [ -f "$t.mjs" ]; then timeout 240 node "$t.mjs" >"$out/$t" 2>&1; r=$?; else timeout 240 python3 "$t.py" >"$out/$t" 2>&1; r=$?; fi
    kill $pid 2>/dev/null; wait $pid 2>/dev/null; [ $r = 0 ] && break
  done
  if [ $r = 0 ]; then echo "통과  $t ($(grep -c ^PASS "$out/$t")개, $((SECONDS-began))초$([ $try = 2 ] && echo ', 두 번째에'))"; else touch "$out/failed"; echo "실패  $t"; grep -v ^PASS "$out/$t" | tail -25; fi; }
n=0; for t in ${*:-$all}; do while [ "$(jobs -rp | wc -l)" -ge "$JOBS" ]; do wait -n; done; n=$((n+1)); one "$t" $((base+n)) & done; wait
fail=0; [ -e "$out/failed" ] && fail=1; rm -rf "$out"
[ $fail = 0 ] && echo "모두 통과 (${SECONDS}초)" || echo "실패가 있습니다 (${SECONDS}초)"; exit $fail

#!/usr/bin/env bash
# All checks before a change to the roadmap is offered: bash tests/run.sh          One: bash tests/run.sh ui_page4
# Needs node 22+, python3 with playwright (pip install playwright) and Chrome.
from=$PWD; cd "$(dirname "$0")" || exit 1
export PORT=${PORT:-8799} SHOTS=${SHOTS:-/tmp/roadmap-shots} PYTHONDONTWRITEBYTECODE=1; mkdir -p "$SHOTS"
up(){ node server.mjs >"$SHOTS/server.log" 2>&1 & pid=$!; for _ in $(seq 40); do curl -s -o /dev/null "http://127.0.0.1:$PORT/__state" && return; sleep .2; done; cat "$SHOTS/server.log"; return 1; }
down(){ kill "$pid" 2>/dev/null; wait "$pid" 2>/dev/null; }
python3 -c 'import playwright' 2>/dev/null || pip install -q playwright --break-system-packages || exit 1
if [ "$1" = shot ]; then shift; o=$1; shift; case $o in /*) ;; *) o=$from/$o;; esac; up && python3 shot.py "$o" "$@"; r=$?; down; exit $r; fi
fail=0
python3 syntax.py || fail=1
for t in ${*:-api_briefing api_market api_independence api_found api_push ui_sync ui_rollover ui_conflict ui_steady ui_domino ui_ideal ui_bucket ui_align ui_edit_size ui_when ui_independence ui_prompts ui_page4 ui_found ui_donelog ui_criterion ui_timetable ui_calwidth ui_reminder ui_phone_filter ui_calendar ui_memo_scroll ui_drag ui_caltools}; do
  up || exit 1
  if [ -f "$t.mjs" ]; then out=$(node "$t.mjs" 2>&1); else out=$(timeout 240 python3 "$t.py" 2>&1); fi; r=$?; down
  if [ $r = 0 ]; then echo "통과  $t ($(grep -c ^PASS <<<"$out")개)"; else fail=1; echo "실패  $t"; grep -v ^PASS <<<"$out" | tail -25; fi
done
[ $fail = 0 ] && echo "모두 통과" || echo "실패가 있습니다"; exit $fail

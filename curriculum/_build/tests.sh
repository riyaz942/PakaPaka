#!/bin/bash
# Every Python test of the curriculum, in four processes (about 1 minute). PY=python for another interpreter.
# The tests that need the sources in data/ are skipped without them; the last line counts them.
cd "$(dirname "$0")" || exit 1
PY=${PY:-.venv/bin/python}
OUT=$(mktemp -d)
modules() { ls "$@" | sed 's|/|.|g; s|\.py$||'; }
run() { local name=$1; shift; "$PY" -m unittest "$@" > "$OUT/$name.log" 2>&1 || touch "$OUT/failed"; }
run build wordlist.test_build &
run wordlist $(modules wordlist/test_*.py | grep -v test_build$) &
run reports $(modules reports/test_*.py) &
run rest $(modules test_*.py import/test_*.py generate_content/test_*.py) &
wait
[ -e "$OUT/failed" ] && grep -h -A25 "^ERROR:\|^FAIL:" "$OUT"/*.log
for log in "$OUT"/*.log; do echo "$(basename "$log" .log): $(grep "^Ran" "$log") $(tail -1 "$log")"; done
[ ! -e "$OUT/failed" ]

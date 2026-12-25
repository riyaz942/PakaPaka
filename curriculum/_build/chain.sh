#!/bin/bash
# Builds the whole curriculum from the word list to the reports. Every step must pass.
#   ./chain.sh          about 3 minutes, the reports included
#   ./chain.sh quick    without the reports, about 1 minute
# generate.py passes while only the pool failures of known_pool_failures.json are left (content work, not a wrong list).
cd "$(dirname "$0")" || exit 1
PY=.venv/bin/python
step() { local t=$SECONDS; echo "== $*"; "$@"; local r=$?; echo "-- exit $r, $((SECONDS-t)) s"; return $r; }
(cd data && shasum -a 256 -c --quiet ../sources.sha256) || {
  echo "A source file is not the one that made the committed list. To take a newer file on purpose: write its new sum in"
  echo "sources.sha256, run the chain again, and read what changed in the list."; exit 1; }
step $PY wordlist/build.py || exit 1
step $PY import/build_vocab_word_types.py || exit 1
step $PY import/build_skeleton.py || exit 1
step $PY import/build_decomposition.py || exit 1
step $PY wordlist/references.py || exit 1
step $PY ladder.py || exit 1
step $PY generate.py || exit 1
step $PY generate_deps.py || exit 1
[ "$1" = quick ] && exit 0
step $PY reports/coverage.py || exit 1
step $PY reports/content_marks.py || exit 1
for report in ladder_report kanji_priority dependency_order; do step $PY reports/$report.py || exit 1; done

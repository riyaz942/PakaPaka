#!/usr/bin/env bash
# Runs one single-session content workflow level by level. Each session is a
# new `claude -p` process. With --compact the runner publishes validated drafts.
# See "Unattended runner" in docs/workflows/README.md.
set -euo pipefail

usage() {
  cat <<'EOF'
Usage: scripts/run-content-lane.sh --workflow <name> --levels <N|A-B>
         [--type <type>] [--prompt "<values>"] [--model <model>] [--effort <level>] [--compact] [--repair-once] [--defer-grammar]

  --workflow  radical-kanji-vocab-mnemonic | grammar-pool | build-answers |
              reading-passages | example-sentences | content-review
              (docs/workflows/<name>-single-session-workflow-automation-prompt.md)
  --levels    one level (6) or a range (1-20)
  --type      radical | kanji | vocab | grammar (required for the mnemonic lane);
              content-review: one kind of text (default: all)
  --prompt    other values for the workflow, comma-separated,
              e.g. "slug-count = 5" or "type = radical, slug-count = 5"
  --model     claude --model (default: the CLI default)
  --effort    claude --effort: low | medium | high | xhigh | max
  --compact   vocabulary mnemonics, examples and their independent reviews.
              Validate before publishing and respect the batch maximum.
  --repair-once  one extra tool-free session for failed compact vocabulary
                 drafts. Only the failed cards can change. Includes model cost.
  --defer-grammar  keep one blocked example card per level open for manual
                   review if only above-level grammar prevents repair.

Before each session, the script counts the items left at the level
(generate_content/lane_remaining.py) and skips the level when there are none.
The batch size (slug-count, point-count or seed-count; from --prompt, else the
prompt's example value) is a target. The script splits the items left into
equal sessions near that size. A remainder of up to 3 items (and at most half
the batch size) goes into the other sessions, not into a session of its own.
With point-count = 6: 7 or 9 items left -> 1 session; 10 -> 5 + 5; 13 -> 7 + 6.
Compact generation and content review always respect the requested maximum.
Each session commits its own work and ends with "LEVEL_STATUS: done" or
"LEVEL_STATUS: more". The script stops when a session fails, leaves
uncommitted changes, gives no status line, or says "more" with no new commit or with no item closed.
EOF
}

unset PAKA_GRAMMAR_HOLDS
workflow="" levels="" kind="" extra="" model="" effort="" compact=0 repair_once=0 defer_grammar=0
while [ $# -gt 0 ]; do
  case "$1" in
    --workflow) workflow="${2:-}"; shift 2 ;;
    --levels)   levels="${2:-}";   shift 2 ;;
    --type)     kind="${2:-}";     shift 2 ;;
    --prompt)   extra="${2:-}";    shift 2 ;;
    --model)    model="${2:-}";    shift 2 ;;
    --effort)   effort="${2:-}";   shift 2 ;;
    --compact)  compact=1; shift ;;
    --repair-once) repair_once=1; shift ;;
    --defer-grammar) defer_grammar=1; shift ;;
    -h|--help)  usage; exit 0 ;;
    *) echo "Unknown argument: $1" >&2; usage >&2; exit 2 ;;
  esac
done
[ -n "$workflow" ] && [ -n "$levels" ] || { usage >&2; exit 2; }
if [ "$repair_once" = 1 ] && { [ "$compact" != 1 ] || [ "$workflow" = content-review ]; }; then
  echo "--repair-once requires compact vocabulary generation" >&2; exit 2
fi

if [[ "$levels" =~ ^([0-9]+)-([0-9]+)$ ]]; then
  first="${BASH_REMATCH[1]}" last="${BASH_REMATCH[2]}"
elif [[ "$levels" =~ ^[0-9]+$ ]]; then
  first="$levels" last="$levels"
else
  echo "--levels must be N or A-B, got: $levels" >&2; exit 2
fi

cd "$(git rev-parse --show-toplevel)"
if [ "$defer_grammar" = 1 ]; then
  if [ "$workflow" != example-sentences ] || [ "$repair_once" != 1 ]; then
    echo "--defer-grammar requires example-sentences with --repair-once" >&2; exit 2
  fi
  export PAKA_GRAMMAR_HOLDS="$PWD/.content-runs/grammar-holds"
fi
prompt_file="docs/workflows/${workflow}-single-session-workflow-automation-prompt.md"
[ -f "$prompt_file" ] || { echo "No workflow prompt: $prompt_file" >&2; exit 2; }
command -v jq >/dev/null || { echo "jq is required" >&2; exit 2; }

# The batch-size value of the prompt, for example `<point-count = 6>`.
count_default="$(grep -m1 -oE '<[a-z]+-count = [0-9]+>' "$prompt_file" || true)"
[[ "$count_default" =~ ^\<([a-z]+-count)\ =\ ([0-9]+)\>$ ]] \
  || { echo "No <...-count = N> value in $prompt_file" >&2; exit 2; }
count_key="${BASH_REMATCH[1]}" size="${BASH_REMATCH[2]}"
if [ "$compact" = 1 ]; then
  case "$workflow:$kind" in
    radical-kanji-vocab-mnemonic:vocab) lane=vocab; source_file=mnemonics; size=10 ;;
    example-sentences:|example-sentences:vocab) lane=examples; source_file=examples; size=20 ;;
    content-review:vocab|content-review:examples) lane="$kind"; size=20 ;;
    *) echo "--compact requires vocabulary mnemonics, examples or their reviews" >&2; exit 2 ;;
  esac
fi

# Split --prompt into its values. The script sets the batch-size value for each
# session, so take it out of the others.
other_values=""
while IFS= read -r pair; do
  [[ "$pair" =~ ^[[:space:]]*(.*[^[:space:]])[[:space:]]*$ ]] || continue
  pair="${BASH_REMATCH[1]}"
  if [[ "$pair" =~ ^${count_key}[[:space:]]*=[[:space:]]*(.*)$ ]]; then
    size="${BASH_REMATCH[1]}"
  else
    other_values+="- $pair"$'\n'
  fi
done < <(printf '%s\n' "$extra" | tr ',' '\n')
[[ "$size" =~ ^[1-9][0-9]*$ ]] || { echo "$count_key must be a positive number, got: $size" >&2; exit 2; }

if [ "$compact" = 1 ]; then
  [ -z "$other_values" ] || { echo "--compact accepts only $count_key in --prompt" >&2; exit 2; }
  if [ "$workflow" = content-review ] && [ "$size" -gt 20 ]; then
    echo "Review at most 20 texts per session" >&2; exit 2
  fi
fi

# Sessions for $1 items at $size items per session. A remainder of up to 3
# items, and at most half of $size, goes into the other sessions.
sessions_for() {
  local sessions=$(( ($1 + size - 1) / size )) rest=$(( $1 % size )) slack=$(( size / 2 ))
  [ "$slack" -le 3 ] || slack=3
  if [ "$compact" = 1 ] || [ "$workflow" = content-review ]; then slack=0; fi
  if [ "$sessions" -gt 1 ] && [ "$rest" -gt 0 ] && [ "$rest" -le "$slack" ]; then
    sessions=$((sessions - 1))
  fi
  echo "$sessions"
}

# Finder rewrites .DS_Store at any time, so it does not count as a change.
dirty() { git status --porcelain | grep -v '\.DS_Store$' || true; }
stop() { echo; echo "STOPPED: $*" >&2; echo "Total cost so far: \$$total_cost" >&2; exit 1; }

total_cost=0
summary="All levels done"
[ -z "$(dirty)" ] || stop "the working tree has uncommitted changes. Commit or stash them first."

run_dir=".content-runs/$(date +%Y%m%d-%H%M%S)-$workflow"
mkdir -p "$run_dir"

# The workflows use no MCP server and no skill, so leave both out of each
# session. That makes the start of every session smaller.
claude_args=(-p --output-format json --permission-mode auto --permission-prompts none
             --strict-mcp-config --disable-slash-commands)
[ -z "$model" ]  || claude_args+=(--model "$model")
[ -z "$effort" ] || claude_args+=(--effort "$effort")

# A prompt names its level value `levels` (a range) or `level`. The run value
# must use the same name, or the session keeps the example value in the prompt.
if grep -q '<levels = ' "$prompt_file"; then level_key=levels; else level_key=level; fi

echo "Workflow: $workflow | levels $first-$last | $count_key $size | branch $(git branch --show-current)"
echo "Logs: $run_dir"

# Items still to do at a level, from the same selection as the lane's Step 1.
remaining() {
  (cd curriculum/_build && .venv/bin/python -m generate_content.lane_remaining \
     --workflow "$workflow" --level "$1" ${kind:+--type "$kind"})
}

batch_tool=(generate_content.vocab_batch)
if [ "$workflow" = content-review ]; then batch_tool=(generate_content.content_review batch); fi
run_batch() {
  (cd curriculum/_build && .venv/bin/python -m "${batch_tool[@]}" "$@" \
     --dir "../../$batch_dir" --lane "$lane" --level "$level" --limit "$batch")
}

run_model() {
  local prompt=$1 output=$2 claude_ok=1
  shift 2
  claude "${claude_args[@]}" "$@" < "$prompt" > "$output" || claude_ok=0
  cost="$(jq -r '.total_cost_usd // 0' "$output" 2>/dev/null || echo 0)"
  total_cost="$(awk -v a="$total_cost" -v b="$cost" 'BEGIN { printf "%.4f", a + b }')"
  [ "$claude_ok" = 1 ] || stop "claude exited with an error. Read $output"
  [ "$(jq -r '.is_error // false' "$output")" = false ] || stop "the session ended with an error. Read $output"
}

author_model() {
  jq -er --arg model "$model" '.modelUsage | keys |
    if length > 1 then map(select(. == $model or startswith("claude-" + $model + "-"))) else . end |
    select(length == 1) | .[0]' "$1"
}

repair_batch() {
  local repair_log="$run_dir/$name-repair.json" author_cost=$cost
  local args=(--dir "../../$batch_dir" --lane "$lane" --level "$level" --limit "$batch")
  (cd curriculum/_build && .venv/bin/python -m generate_content.repair_batch prepare "${args[@]}") \
    || stop "batch is not eligible for automatic repair. Read $log"
  echo "   starting one repair session for level $level. Log: $repair_log"
  run_model "$batch_dir/repair.prompt.md" "$repair_log" --tools ""
  [ "$(author_model "$repair_log")" = "$author" ] || stop "repair model changed. Read $repair_log"
  [ "$head_before" = "$(git rev-parse HEAD)" ] && [ -z "$(dirty)" ] || stop "working tree changed during repair"
  (cd curriculum/_build && .venv/bin/python -m generate_content.repair_batch merge "${args[@]}" --log "../../$repair_log") \
    || stop "repair failed. Read $repair_log"
  echo "   repair session cost: \$$cost"
  cost="$(awk -v a="$author_cost" -v b="$cost" 'BEGIN { printf "%.4f", a + b }')"
  batch_dir="$batch_dir/repaired"
  if [ "$defer_grammar" = 1 ]; then
    local kept
    kept="$(jq -er '.slugs | length' "$batch_dir/selection.json")" || stop "missing repair selection"
    if [ "$kept" != "$batch" ]; then
      [ "$kept" -eq "$((batch - 1))" ] && [ -f "$PAKA_GRAMMAR_HOLDS/level-$level.json" ] \
        || stop "unexpected repair selection"
      batch="$kept"
      subject="feat(content): draft $batch vocabulary $source_file for level $level"
    fi
  fi
}

publish_batch() {
  local author subject
  local files=(curriculum/vocabulary/items.json)
  if [ "$workflow" = content-review ]; then
    files+=(curriculum/_build/review_records.json)
    subject="chore(review): AI review of $batch texts of level $level"
  else
    files+=("curriculum/vocabulary/$source_file.json")
    subject="feat(content): draft $batch vocabulary $source_file for level $level"
    if [ "$lane" = examples ]; then files+=(curriculum/_build/reports/reference-draft.json); fi
  fi
  [ "$head_before" = "$(git rev-parse HEAD)" ] && [ -z "$(dirty)" ] || stop "working tree changed during drafting"
  author="$(author_model "$log")" || stop "cannot identify a single author model in $log"
  if ! jq -er '.result | split("\n") | map(select(length > 0)) | last' "$log" | grep -qx BATCH_READY; then
    [ "$repair_once" = 1 ] || stop "the batch was not ready. Read $log"
    repair_batch
  fi
  if [ "$batch" = 0 ]; then
    left="$(remaining "$level")" || stop "could not verify the held example"
    [ "$left" = 0 ] && [ "$before" = 1 ] || stop "unexpected remaining work after deferral"
    status=done
    return
  fi
  run_batch apply --model "$author" || stop "could not validate and ingest $batch_dir"
  (cd curriculum/_build && .venv/bin/python generate.py) || stop "generate.py failed after $batch_dir"
  [ -z "$(dirty | grep -Fvx -f <(printf ' M %s\n' "${files[@]}") || true)" ] \
    || stop "unexpected changes after $batch_dir"
  left="$(remaining "$level")" || stop "could not verify the batch"
  [ "$left" -eq "$((before - requested))" ] || stop "unexpected remaining count after $batch_dir"
  git commit --only -m "$subject" -- "${files[@]}" \
    || stop "local commit failed after $batch_dir"
  if [ "$left" = 0 ]; then status=done; else status=more; fi
}

for ((level = first; level <= last; level++)); do
  if [ "$defer_grammar" = 1 ] && [ -f "$PAKA_GRAMMAR_HOLDS/level-$level.json" ]; then
    summary="Runnable batches done (check grammar holds)"
    echo "Grammar hold recorded for level $level: $(jq -r .slug "$PAKA_GRAMMAR_HOLDS/level-$level.json")"
  fi
  left="$(remaining "$level")" || stop "could not count the items left at level $level (see the error above)"
  if [ "$left" = 0 ]; then
    echo; echo "== Level $level: nothing left, skipped"
    continue
  fi
  echo; echo "== Level $level: $left item(s) left, $(sessions_for "$left") session(s) planned"
  session=0
  while :; do
    session=$((session + 1))
    sessions="$(sessions_for "$left")"
    batch=$(( (left + sessions - 1) / sessions ))
    requested=$batch
    name="level-$(printf %02d "$level")-session-$session"
    started=$SECONDS
    prompt_path="$run_dir/$name.prompt.md"
    log="$run_dir/$name.json"

    head_before="$(git rev-parse HEAD)"
    if [ "$compact" = 1 ]; then
      batch_dir="$run_dir/$name"
      run_batch prepare || stop "could not prepare $batch_dir"
      {
        if [ "$workflow" = content-review ]; then
          cat curriculum/_build/generate_content/prompts/{persona,cast-bible}.md
          cat docs/workflows/review-batch.md
        else
          cat docs/workflows/vocabulary-batch.md
        fi
        printf '\nBatch directory at the repository root is %s\n' "$batch_dir"
        printf 'Check with (cd curriculum/_build && .venv/bin/python -m %s check --dir ../../%s --lane %s --level %s --limit %s)\n\n' \
          "${batch_tool[*]}" "$batch_dir" "$lane" "$level" "$batch"
        cat "$batch_dir/brief.md"
        if [ "$workflow" = content-review ]; then
          printf '\nThe JSON block goes in %s/review.reply.md. Run the supplied check. End with BATCH_READY only after PASS.\n' "$batch_dir"
        fi
      } > "$prompt_path"
    else
      {
        cat "$prompt_file"
        printf '\n---\n\nValues for this run. They replace the example values in angle brackets above.\n\n'
        printf -- '- %s = %s\n' "$level_key" "$level"
        [ -z "$kind" ] || printf -- '- type = %s\n' "$kind"
        printf -- '- %s = %s\n' "$count_key" "$batch"
        printf '%s' "$other_values"
        printf '\nThis run is unattended. Nobody can answer a question, so do not ask one.\n'
        printf 'Do the whole workflow, then its last step: commit, then LEVEL_STATUS.\n'
      } > "$prompt_path"
    fi
    echo "-- level $level, session $session: $batch of $left item(s), running..."
    run_model "$prompt_path" "$log"
    status="$(jq -r '.result // ""' "$log" 2>/dev/null \
      | grep -oE 'LEVEL_STATUS: (done|more)' | tail -1 | sed 's/LEVEL_STATUS: //' || true)"
    before="$left"
    if [ "$compact" = 1 ]; then publish_batch; fi
    echo "   status: ${status:-none} | cost: \$$cost | log: $log | elapsed: $((SECONDS - started))s"
    [ -z "$(dirty)" ] || stop "level $level session $session left uncommitted changes (it found issues). Run git status and read $log"

    case "$status" in
      done)
        if [ "$defer_grammar" = 1 ] && [ -f "$PAKA_GRAMMAR_HOLDS/level-$level.json" ]; then
          summary="Runnable batches done (check grammar holds)"
          echo "   level $level has a grammar hold"
        else
          echo "   level $level is done"
        fi
        break ;;
      more) [ "$head_before" != "$(git rev-parse HEAD)" ] \
              || stop "level $level session $session said more but made no commit. Read $log"
            if [ "$compact" = 0 ]; then
              left="$(remaining "$level")" || stop "could not count the items left at level $level (see the error above)"
            fi
            [ "$left" -lt "$before" ] \
              || stop "level $level session $session made a commit, but $left item(s) are left and $before were left before it. The next session would do the same work again. Read $log"
            [ "$left" != 0 ] \
              || stop "level $level session $session said more, but lane_remaining.py counts 0 items left. They must use the same selection" ;;
      *)    stop "level $level session $session gave no LEVEL_STATUS line. Read $log" ;;
    esac
  done
done

echo
echo "$summary: $first-$last. Total cost: \$$total_cost"

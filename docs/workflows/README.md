# Generation workflow runbooks

Maintainer runbooks for generating curriculum content **without API credentials**. These are tooling,
not app features — each is backed by real CLIs under `curriculum/_build/generate_content/`.

Three lanes, and most content types have more than one:

- **Web-chat lane** — the agent drives a browser chat (Gemini web) end to end. Two files per lane: the
  human-readable `…-workflow.md` (what the process is) and the `…-automation-prompt.md` (the prompt
  that runs it).
- **Subagent lane** — no browser; a Claude Code subagent generates against the same gates.
- **Single-session lane** — no browser and no subagent; the session itself writes the content, one
  small batch per session. Same auto-select, same gates, same repair budget as the subagent lane.

| Content | Web-chat lane | Subagent lane | Single-session lane |
| --- | --- | --- | --- |
| Grammar lessons | [workflow](./grammar-web-chat-workflow.md) · [automation](./grammar-web-chat-workflow-automation-prompt.md) | [automation](./grammar-subagent-workflow-automation-prompt.md) | — |
| Radical / kanji / vocab / grammar mnemonics | [workflow](./radical-kanji-vocab-mnemonic-web-chat-workflow.md) · [automation](./radical-kanji-vocab-mnemonic-web-chat-workflow-automation-prompt.md) | [automation](./radical-kanji-vocab-mnemonic-subagent-workflow-automation-prompt.md) | [automation](./radical-kanji-vocab-mnemonic-single-session-workflow-automation-prompt.md) |
| Example sentences | [workflow](./example-sentences-web-chat-workflow.md) · [automation](./example-sentences-web-chat-workflow-automation-prompt.md) | [automation](./example-sentences-subagent-workflow-automation-prompt.md) | [automation](./example-sentences-single-session-workflow-automation-prompt.md) |
| Radical mnemonic art | [workflow](./radical-art-web-chat-workflow.md) · [automation](./radical-art-web-chat-workflow-automation-prompt.md) | — | — |
| Reading passages | — | [automation](./reading-passages-subagent-workflow-automation-prompt.md) | [automation](./reading-passages-single-session-workflow-automation-prompt.md) |
| Reading passage naturalness review | — | [automation](./reading-passage-naturalness-subagent-workflow-automation-prompt.md) | — |
| Grammar sentence pool | — | — | [automation](./grammar-pool-single-session-workflow-automation-prompt.md) |
| Grammar Build accepted answers (sentence check + alternates) | — | — | [automation](./build-answers-single-session-workflow-automation-prompt.md) |
| Independent review of every text (rubric) | — | — | [automation](./content-review-single-session-workflow-automation-prompt.md) |

The naturalness review is built into **both** reading-passage generation lanes —
Step 4 of the subagent lane, Step 5 of the single-session lane — so a passage
leaves either run having been read for naturalness, not only gated for mechanics.
It is the one place the single-session lane spawns a subagent, because the
session that wrote a passage is exactly the model that must not review it. The
review's own runbook is for the other job: backfilling a level, or re-reviewing
after `REVIEW_VERSION` changes.
| Semantic content audit (Tier 2) | — | [automation](./semantic-audit-subagent-workflow-automation-prompt.md) | — |

## Unattended runner

`scripts/run-content-lane.sh` runs a single-session lane level by level, with no
coordinator session. For each level it starts a new `claude -p` session with the
lane's prompt, waits, and starts the next session until the level is done:

```bash
scripts/run-content-lane.sh --workflow radical-kanji-vocab-mnemonic --levels 1-20 \
  --prompt "type = radical, slug-count = 5" --model opus --effort high
```

- `--workflow` is the file name before `-single-session-workflow-automation-prompt.md`.
- The batch size (`slug-count`, `point-count` or `seed-count`, from `--prompt` or the
  workflow default) is a target. Before each session the script counts the items
  left at the level and splits them into equal sessions near that size. A remainder of
  up to 3 items, and at most half the batch size, goes into the other sessions. With
  `point-count = 6`: 7 or 9 items left → 1 session; 10 → 5 + 5; 13 → 7 + 6.
  Compact generation and independent review treat the batch size as a maximum.
- Each session commits its own work only when it found no issues, and ends with
  `LEVEL_STATUS: done` or `LEVEL_STATUS: more` (the last step of each prompt).
- The script stops when a session leaves uncommitted changes, fails, gives no
  status line, or says `more` with no new commit. Fix the cause, commit, then run
  the script again. A level run picks only the open items (below), so it continues
  from where it stopped and does not touch a finished item.
- The working tree must be clean before the start (`.DS_Store` does not count).
- Logs and the cost of each session go to `.content-runs/` (git ignores it).

### Compact vocabulary batches

Use `--compact` for vocabulary mnemonics (up to 10 words by default) and
examples (up to 20 sets). The Level 13 pilot uses Opus at high effort.
Run each generation step followed by a separate review. Repeat that pair
for any flagged cards. The local overnight launcher handles this sequence.

```bash
scripts/run-content-lane.sh --workflow radical-kanji-vocab-mnemonic --type vocab --compact --levels 13 --model opus --effort high
scripts/run-content-lane.sh --workflow content-review --type vocab --compact --levels 13 --model opus --effort high
scripts/run-content-lane.sh --workflow example-sentences --compact --levels 13 --model opus --effort high
scripts/run-content-lane.sh --workflow content-review --type examples --compact --levels 13 --model opus --effort high
```

Python selects open cards in order. Each batch shares the original writing
rules. Each word keeps its own readings, components, examples, vocabulary
and grammar limits. Only the numbered reference lists are shared across
example cards. The checker compares each range to the original prompt.

The [author instructions](./vocabulary-batch.md) ask for one JSON object
keyed by slug. Each changed reply gets up to four attempts. A failed check
leaves the replies and the per-word errors in the session folder. After a
successful model exit and `BATCH_READY`, the runner checks the selection and
every reply again, merges the drafts, runs `generate.py`, verifies the open
count and commits locally. When an example drops its last link to a retired
word, the same commit removes that entry from `reference-draft.json`.

With `--compact`, a fresh [review session](./review-batch.md) writes only
its reply in the session folder. The runner checks the selection, text and
findings again before recording the AI review. A quota interruption leaves
the unfinished batch in the queue. Completed batches stay committed.
Human approval remains a separate step in Studio.

The local overnight launcher also passes `--repair-once` for compact
vocabulary and example generation. If the author exits successfully but
cannot finish a batch, the runner reproduces the last validation failures.
One fresh session with tools disabled can propose replacements for those
cards only. The runner adds its cost to the total and stores the original
batch alongside a `repaired/` candidate. A valid candidate goes through the
same checks, publication and independent review. A stale check, changed
selection or unrelated edit stops the run. This option
does not authorize changes to code, levels or review decisions.

With `--defer-grammar` on compact example generation, the runner can set
aside one card per level if the repair session explicitly replies `BLOCKED`
and the only remaining errors on that one card concern above-level grammar.
It rechecks the other replies before saving them. The local record at
`.content-runs/grammar-holds/level-N.json` names the card and the session.
The overnight launcher reports unfinished cards separately on restart and
at the end. Normal worklists and release checks still include them. After
resolving the conflict, run the example lane without `--defer-grammar` to
retry the card and archive its local hold file. Other repair failures stop
the run.

For the pilot, compare the logged elapsed time and cost per word, the first
review's findings and the attempts in `checks.json`. Use `selection.json` to
sample the last cards of each batch for repetition, natural Japanese and
correct readings before increasing the size.

## Ladder work list

The unit of work is a **ladder level**: a number from 1 to 60. Content before release is
levels 1–20. Folders are `level-NN/` (level 6 is `level-06`). The tools take `--level N`,
`--levels 1-20` or `--slugs a,b`.

**One command says what is open, for every lane.** The lanes and the runner select from it:

```bash
cd curriculum/_build
.venv/bin/python -m generate_content.worklist --levels 1-3              # each open item with its reason
.venv/bin/python -m generate_content.worklist --levels 1-3 --quiet      # only the counts
.venv/bin/python -m generate_content.worklist --levels 1-3 --check      # exits 1 while an item is open or has no review
.venv/bin/python -m generate_content.worklist --levels 1-3 --check --human   # also until the operator read each text
```

An item is open when it has no text; when its text does not fit the card, the parts, the words
or the grammar of its level; when the operator flagged it (`flagged_for_rewrite`); or when the
independent review found an error in it. The command reads the content files of now, so a run
that stopped is counted correctly. Two lanes keep their own selection: `build-answers`, and
`reading-passages` (it writes new seeds; the lane `passage` of the list shows the passages to repair by hand).

**Who read which text** is in `curriculum/_build/review_records.json`, with a fingerprint of the
text. A record counts only while the text is the same, so a change through any path (a lane,
Studio, an editor) ends the review. Only the review control in Studio records the operator. Only
`content_review ingest` records an AI review. Do not set `review_status: reviewed` by hand: it
has no effect without the record.

The lists below are a report of the ladder. They are in
`curriculum/_build/reports/ladder-worklist.json`. The report script computes them from the
ladder and the content, so they hold no marks. Refresh the file before you read it.

Before release (levels 1–20):

- Radical mnemonics (`radical_mnemonics`): the mnemonic runbooks (`--type radical`), first.
- Kanji mnemonics (`kanji_mnemonics`): the mnemonic runbooks (`--type kanji`), after the
  radicals.
- Radical mnemonics built from a later part (`radical_mnemonics_part_later`): the mnemonic
  runbooks (`--type radical --slugs <list>`). The list holds the radicals whose mnemonic names a
  part radical taught at a later level. Some can also be in `radical_mnemonics`. A person reads
  each one, because names are matched as text.
- Kanji mnemonics with a wrong radical (`kanji_mnemonics_radical_mismatch`): the mnemonic
  runbooks (`--type kanji --slugs <list>`). The list holds the kanji whose mnemonic names a
  radical that no radical is called, or that is taught later than the kanji.
- Grammar sentences (`grammar_pool_points`): the grammar sentence pool runbook, then the
  accepted answers runbook. `generate_pool select --failing [--levels 1-20]` prints these points
  and the points that use a later or a retired word.
- Grammar links (`grammar_links_above_level`): no runbook. The links are edited in the grammar
  source data.
- Grammar mnemonics (`grammar_mnemonics_above_level`): the mnemonic runbooks (`--type grammar`).
  The list holds the points whose Japanese example uses a word above the point's level.
- Reading passages (`reading_passages`): the passage runbooks. Each entry is a level from 2 to
  20 with fewer than 3 passages, and how many are missing.

Later phase:

- Vocabulary examples (`vocab_examples_above_level`): the example sentence runbooks, with
  `--slugs <list>`.
- Vocabulary mnemonics (`vocab_mnemonics_pending`): the mnemonic runbooks
  (`--type vocab --slugs <list>`). The list holds the words whose mnemonic does not name every kanji of the word.

The live counts are in `curriculum/_build/reports/ladder-report.md`. Do not copy them into
the docs. To refresh the report and the lists, run this from `curriculum/_build`. It takes a
few minutes, because it runs the pool check and the tokenizer on every grammar point:

```bash
.venv/bin/python reports/ladder_report.py
```

To print a list as a `--slugs` value:

```bash
.venv/bin/python -c "import json; print(','.join(json.load(open('reports/ladder-worklist.json'))['grammar_mnemonics_above_level']))"
```

Which of these have actually been *run* is tracked in
[../working-history.md](../working-history.md) — the runbook existing does not mean the content exists.

Curriculum Studio's **Guide** tab (`npm run studio` → <http://localhost:4701/guide>) is the
interactive index over this folder: the same stages and commands, with live gap counts per level
and links from every completeness percentage and audit finding into the step that fixes it. These
files stay the full detail; the Guide is the summary you work from.

## Redo one field: the regenerate mark

`review_status` says whether a whole item is draft or reviewed. To redo **one field** of an
item, mark that field in the item's sidecar `_meta.regenerate` list:

```bash
python3 curriculum/_build/regenerate.py mark  <kind> <field> <slug> [<slug> ...]
python3 curriculum/_build/regenerate.py clear <kind> <field> <slug> [<slug> ...]
python3 curriculum/_build/regenerate.py list  <kind> <field>
```

| Kind | Fields you can mark | Sidecar |
| --- | --- | --- |
| `radicals` | `mnemonic_text`, `visual_mnemonic_url` (the art) | `radicals/mnemonics.json` |
| `kanji` | `meaning_mnemonic`, `reading_mnemonic` | `kanji/mnemonics.json` |
| `vocabulary` | `meaning_mnemonic`, `reading_mnemonic`, `example_sentences` | `vocabulary/mnemonics.json`, `vocabulary/examples.json` |
| `grammar` | `mnemonic_text` | `grammar/mnemonics.json` |

A lane selects on the mark for the field it writes, so one lane never redoes another lane's
work, and it clears the mark when the new content installs. Today only the radical art lane
reads a mark (`visual_mnemonic_url`). The other lanes' selectors must add the same check
before a mark on their field has any effect. The mark lives in the sidecar and is the source
of truth: `generate.py` does not copy it into the level files. Grammar lessons keep their
metadata in lesson frontmatter, so they cannot be marked yet.

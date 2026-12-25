# Curriculum JSON source

Authoritative curriculum content for the mobile app. JSON files here are validated and compiled to `mobile/assets/curriculum-seed/curriculum.db` (Git LFS).

## Layout

- `schema/curriculum.schema.json` — JSON Schema (`$defs` per file type)
- `metadata.json` — semantic version and maintainer counts
- `radicals/`, `kanji/`, `vocabulary/`, `grammar/`, `readings/` — one generated `items.json` per
  item type (`readings/items.json` holds `passages`). Every item has a `level` (1–60) and a
  `sort_order` that runs through the whole file: by level, then the order inside the level
- `radicals/mnemonics.json`, `kanji/mnemonics.json`, `vocabulary/mnemonics.json`,
  `vocabulary/examples.json` and `grammar/lessons/<slug>.md` — generated content, one file (or
  one lesson) for every level, keyed by slug. `_build/generate.py` inlines it into the item
  files, so moving an item to another level does not move its content
- `dependencies/graph.json` — precomputed radical → kanji → vocabulary edges. Every kanji → word
  edge is `requires` (gates the lesson): the ladder never puts a kanji after a word written with
  it

**A new item carries only its readings and meanings.** Its mnemonic and examples come with the content work.

### The build

`_build/chain.sh` makes the whole curriculum, from the word list to the reports (about 3 minutes; `chain.sh quick` leaves
out the reports, about 1 minute). `_build/tests.sh` runs every Python test (about 1 minute).

| Step | Reads | Writes |
| --- | --- | --- |
| `wordlist/build.py` | JMdict, the JLPT lists, the subtitle counts, the hand tables | `word_list.json`, `../replacements.json` (old words → new words) |
| `import/build_vocab_word_types.py` | JMdict, `conjugation_class_overrides.json` | word types, conjugation classes |
| `import/build_skeleton.py`, `import/build_decomposition.py` | KANJIDIC2, KanjiVG, `shape_reviewed.json` | `skeleton.json` (kanji), `decomposition.json` (radicals) |
| `wordlist/references.py` | the grammar pool, the examples, the passages | the same files with the word links of now, `reports/reference-draft.json` (the sentences that wait) |
| `ladder.py` | all of the above, `levels.json` | `ladder.json` (only when each check passes) |
| `generate.py`, `generate_deps.py` | all of the above, `kanji_cards.json`, the content files | the five `items.json` files, `dependencies/graph.json` |

The rules and each decision: `docs/superpowers/specs/2026-12-12-curriculum-word-list-restructure-design.md` and
`docs/superpowers/specs/2026-12-24-curriculum-decision-ledger.md`.

**The hand decisions** are in tables that no script writes. The operator approved levels 1–3, the N5 and N4 exceptions and the radical
names of 23 December 2026; AI review made the others (design §37.3). The tables: `word_list_overrides.json` (words to add or remove, cards,
right and wrong answers, spellings, register labels, places), `jlpt_reviewed.json`, `jlpt_equivalences.json`, `jlpt_exceptions.json`
and `jlpt_n1_pins.json` (the JLPT rows), `same_spelling.json`, `subtitle_review.json`, `beginner_layer.json`,
`beginner_manifest.json` (levels 1–3 as approved), `kanji_cards.json` (kanji meanings, answers and on'yomi), `levels.json`. A row
that has no effect, or that names something that is not there, stops the build.

`word_list.json` is also an input: a word keeps the slug that it got there. Do not delete it.

The dictionaries are not committed. `_build/sources.sha256` names the exact files that made the committed list, and `chain.sh`
stops on another file:

```bash
curriculum/_build/fetch_furigana_dataset.sh
curriculum/_build/import/fetch_sources.sh --kanjivg    # JMdict, KANJIDIC2, KRADFILE, KanjiVG
curriculum/_build/import/fetch_sources.sh --wordlist   # the JLPT lists, the subtitle counts
```

### Levels

Every radical, kanji, word, grammar point and passage sits on one of 60 levels. `_build/ladder.py` assigns them, and
`_build/ladder.json` holds the result and **is checked in**. CI does not run `ladder.py`, because the dictionaries are not there.
[`_build/reports/ladder-report.md`](_build/reports/ladder-report.md) shows the levels (`reports/ladder_report.py`).

### Moving an item to another level

**Edit `_build/levels.json` only.** It maps `"<kind>:<slug>"` to a level from 1 to 60, for any
radical, kanji, word, grammar point or passage, and it wins over the ladder's level. Then run
`chain.sh`. The slug, the id and the content
files stay the same.

A pinned kanji takes its slot at that level ahead of the ranking, so the level keeps its size.

**A slug does not follow its level, and names no level.** `yen` is `yen` wherever it lands,
because `user.db` and the id registry are keyed by it. `validate-schema` rejects a slug that
starts with `n1-`–`n5-` or `k-`. `_build/slug-renames.json` records every old slug and the slug
that replaced it.

### Regenerating

Run `_build/chain.sh`. When only a content file changed (a mnemonic, an example, a lesson), `generate.py` and
`generate_deps.py` are enough:

```bash
curriculum/_build/.venv/bin/python curriculum/_build/generate.py
curriculum/_build/.venv/bin/python curriculum/_build/generate_deps.py
```

`generate.py` exits 1 when `ladder.json` and the datasets do not name the same items, or when a grammar sentence fails the pool
check and is not in `_build/known_pool_failures.json`. That file names the failures that wait for the content work; it only gets
shorter. CI runs these two commands and fails when they change a committed file.

A shipped `review_status` is “reviewed” only when `_build/review_records.json` has a human record of exactly this text. Studio
writes the record. A later change of the text ends it.

### Authoring queue

A mnemonic or an example is owed when a learner *reaches* an item. The live list for the authors is
`python -m generate_content.worklist --levels 1-3` (from `_build/`). Two reports count what is left, and `chain.sh` writes both:

- [`_build/reports/content-marks.json`](_build/reports/content-marks.json): one mark for each item whose text is missing or no
  longer fits the list, and what must be ready before a release (`reports/content_marks.py --release --db <compiled db>`).
- [`_build/reports/ladder-report.md`](_build/reports/ladder-report.md) and `ladder-worklist.json`: the work lists that the
  authoring workflows read (`docs/workflows/README.md`).

See [docs/superpowers/specs/2026-11-18-level-ladder-design.md](../docs/superpowers/specs/2026-11-18-level-ladder-design.md).

## Commands (repo root)

```bash
npm ci
npm run validate-schema
npm run compile-curriculum
```

Set `COMPILE_OUTPUT_PATH` to write elsewhere (CI uses `dist/curriculum.db`). Add
`-- --update-registry` when the change adds or removes an item, passage or question (see
[Item ID assignment](#item-id-assignment)).

## Radical mnemonic images (FR37b)

**Decision:** radical images live **in the repo and are bundled with the app** — no CDN, and **no kanji images**. Files go under `mobile/assets/radicals/{slug}.webp` (Git LFS preferred), with a hard per-image size budget so the pack stays small (~5–12 MB for ~150 radicals). The path holds no level, so art does not move when a radical rebands.

Curriculum rows will point at those bundled assets (schema/app wiring lands with Phase 3). Seed data may still carry legacy placeholder `https://…` values until then; the app shows **text fallback** when an image is missing — that is expected, not a hosting plan.

See **[docs/content/radical-mnemonic-images.md](../docs/content/radical-mnemonic-images.md)** for asset spec, paths, size budget, and verification.

## Item ID assignment

`user.db` stores progress by id, so an id never changes after it first ships. Compile reads every id from [`id-registry.json`](id-registry.json), which has one section for each id space:

| Section | Key | Table |
| --- | --- | --- |
| `items` | `<item_type>:<slug>` | `items.id` |
| `passages` | `passage:<slug>` | `reading_passages.id` |
| `passage_questions` | `<passage-slug>#<question index>` | `passage_questions.id` |

Moving an item to a different level, re-sorting, or adding items elsewhere does not change an id. Each section has `next_id`, `ids`, `retired` and `aliases`.

- **Add an item, passage or question:** run `npm run compile-curriculum -- --update-registry`, then commit the registry. The new key gets `next_id`.
- **Remove one:** the same command moves its key to `retired`. The id is never given to a different key.
- **Rename a slug after launch:** add `"<old key>": "<new key>"` to `aliases`. The new key keeps the old id.
- **Never edit an id by hand.**

Without `--update-registry`, the compile fails when a key has no id, or when a registry key is not in the build. So CI cannot make or drop an id without a person seeing it.

## Content hash

`curriculum_metadata.content_hash` is SHA-256 over sorted JSON paths under `curriculum/` (excluding `schema/`), each entry: relative path + NUL + file bytes + NUL. `npm run compile-curriculum` runs schema validation first; a failed validation exits before any SQLite write.

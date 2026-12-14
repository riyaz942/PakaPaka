# Word-list restructure, Part A: curriculum build — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the new word list (about 9,000 words), the kanji set (2,050), the simpler radicals and
the new ladder, with the reports and Studio views that the operator needs to review them.

**Architecture:** A new Python package `curriculum/_build/wordlist/` builds a checked-in
`_build/word_list.json` from the JLPT lists, the subtitle counts, JMdict, the hand-kept beginner layer
and the overrides. `build_skeleton.py`, `build_decomposition.py`, `ladder.py` and `generate.py` read it.
The build also writes `curriculum/replacements.json` (merged words) for the compile (Part B) and
`_build/reports/word-list-report.json` for Studio. CI keeps running `generate.py` with no source data.

**Tech Stack:** Python 3.12 (`curriculum/_build/.venv`, `unittest`, fugashi + unidic-lite), Node/tsx for
Studio (`web/`, `tsx --test`), React for Studio pages.

**Spec:** `docs/superpowers/specs/2026-12-12-curriculum-word-list-restructure-design.md` (revision 4: the second and third reviews of 2026-12-14).
Part B (compile + app): `docs/superpowers/plans/2026-12-14-word-list-app-migration.md`.

**Execution** (operator, 2026-12-14): subagent-driven, one fresh implementer per task and an
independent reviewer after each task, then a whole-branch review.

**Reference code (local only, not in git):** `.workbench/level-preview/gen.py` and
`objective_sentences.py` hold a working prototype of almost every rule below (function names are
given per task). Port the logic; do not import from `.workbench/`.

## Global Constraints

- Branch `curriculum/cleanup`. Merge `main` about once a week; rebuild generated files after a merge, never merge them by hand.
- Run Python with `curriculum/_build/.venv/bin/python`. Tests are `unittest`, co-located `test_*.py`.
- Source data goes into `curriculum/_build/data/` (gitignored) through `import/fetch_sources.sh`. No subtitle text, JLPT CSV, WaniKani data or anime list is ever checked in. Credit lines go into `NOTICE`.
- Never write to `curriculum.db`. Ids come only from `curriculum/id-registry.json`; a word that stays keeps its slug, id and content.
- Do not change `.workbench/wanikani-compare/compare.html`. WaniKani is a check only.
- No mass regeneration of reviewed mnemonics; no `PROMPT_VERSION` bump. Content regeneration is a separate project and starts only after the operator reviews the final preview (Task 13).
- Level sizes: 45, 70, 90 in levels 1–3; ramp B 115, 125, 135, 145 in levels 4–7 (decision 13, operator 2026-12-14; the flat option is one line); 150–170 in levels 8–60. Total about 9,000.
- **Items are keyed by slug** through the whole build, never by JMdict `seq` alone: two items can share one entry (本 "book" and 本 "counter" are both seq 1522150). A new word gets a key `seq:<n>` until Task 5 gives it a slug. A pin names one item (spelling, reading and meaning), never a bare spelling.
- **Every separately taught item counts** in the level sizes, the reports and the level counts, the items that stay apart from a merge (§5.6) too. The build asserts that `word_list.json`, `ladder.json`, `vocabulary/items.json` and the compiled db hold the same count per level.
- Formal speech (a humble or honorific verb, or a JMdict note "more formal than") does not come before `FORMAL_SPEECH_LEVEL = 20`, unless a grammar point below level 20 uses the word; it comes in groups of at most `FORMAL_PER_LEVEL = 5` a level (by register, then rank). A word whose use a grammar point teaches waits for that point (よう → ように).
- Kanji per level: 18, 24, 28, then 30 to level 20; levels 21–60 share the rest evenly. Kanji total 2,000–2,100 (target 2,050).
- JLPT target: every N5–N2 word in the list or named in `jlpt_exceptions.json`, where every decision stays `pending` until the operator decides it (decision 15); at least 80% of **all** N1 rows, unrounded: `ceil(0.8 × rows)`, unmatched rows count as missing (2,126 of 2,657 in the preview), checked after the layer, the overrides and the items that stay apart.
- Same-spelling words (decision 16, approved): the hand-kept `same_spelling.json` holds the review's rule and teaching order; the everyday standalone reading comes before the specialised one (a suffix, a counter, a compound reading). Pin conflicts fail the build before level assignment.
- The anime list stays local: `curriculum/_build/data/jiten_anime_freq.csv` (gitignored), downloaded by the operator; only report numbers are used.
- Hard pins use at most 90% of the kanji slots up to each level, and at most 110 words a level.

## Review Focus

- A hand-list word with homographs (本 "book" / 本 "counter", 四 し / よん) must keep its own slug and id — never the other word's. Test in Task 3.
- A kanji spelling in a beginner sentence (私) must pin the beginner word (わたし), not the tokenizer's reading (わたくし). Test in Task 4.
- Two builds from the same inputs must give byte-identical `word_list.json` and `ladder.json` (ties broken by JMdict `seq`, then slug). Test in Task 5.
- An override that removes a beginner-layer word or an N5–N2 word must fail the build with the word named, not drop it silently. Test in Task 5.
- Two pins that break a same-spelling order (a later reading pinned below the first reading's exact pin) must fail before level assignment, with both pins named; a pin on a later reading alone pulls the first reading to its level. Test in Task 5.
- A build run without the source data must stop with the `fetch_sources.sh --wordlist` command in the message, and CI (`generate.py`) must not need the sources at all. Test in Task 5.

---

### Task 1: Sources and subtitle counts with part of speech

**Files:**
- Modify: `curriculum/_build/import/fetch_sources.sh` (new `--wordlist` flag; `--all` includes it)
- Create: `curriculum/_build/import/count_subtitles.py`
- Test: `curriculum/_build/import/test_count_subtitles.py`
- Modify: `NOTICE`

**Interfaces:**
- Produces: `count_lines(lines: Iterable[str], tagger, headwords: set[str]) -> Counter[tuple[str, str, str]]` keyed `(dictionary form, hiragana reading, pos)`; `UNIDIC_TO_JMDICT_POS: dict[str, str]`; CLI `count_subtitles.py <ja.txt.gz> <out.json>` writing `[[form, reading, pos, count], …]` to `_build/data/subtitle_counts.json`.

- [ ] **Step 1: Write the failing test** `test_pos_splits_adverb_and_auxiliary`: count `["そうですね。", "雨が降りそうだ。"]`; assert the keys with form `そう` carry two different `pos` values. `test_compound_run_counts_as_one`: `["日本語を話します。"]` gives a key with form `日本語` (pos `''` for runs is allowed). `test_particles_skipped`: no key has form `を`.
- [ ] **Step 2: Run** `cd curriculum/_build && .venv/bin/python -m unittest import.test_count_subtitles -v` → FAIL (module missing).
- [ ] **Step 3: Implement** by porting `.workbench/level-preview/count_subs.py`, adding pos1 to the key. `UNIDIC_TO_JMDICT_POS`: 名詞→`n`, 代名詞→`pn`, 動詞→`v`, 形容詞→`adj-i`, 形状詞→`adj-na`, 副詞→`adv`, 連体詞→`adj-pn`, 接続詞→`conj`, 感動詞→`int`, 助動詞→`aux`. `--wordlist` fetches `https://object.pouta.csc.fi/OPUS-OpenSubtitles/v2024/mono/ja.txt.gz` and `src/n1.csv`…`n5.csv` from `jamsinclair/open-anki-jlpt-decks` at a pinned commit sha (record the sha in the script) into `data/jlpt/`. NOTICE: tanos (Jonathan Waller, CC BY), OPUS OpenSubtitles v2024 (cite Lison & Tiedemann 2016).
- [ ] **Step 4: Run the tests** → PASS. Run the fetch and the count once; check the printed line count is about 3.1 M.
- [ ] **Step 5: Commit** `feat(curriculum): fetch JLPT and subtitle sources, count subtitles by part of speech`.

### Task 2: Strict JLPT matching and grammar-form rules

**Files:**
- Create: `curriculum/_build/wordlist/__init__.py`, `wordlist/index.py`, `wordlist/grammar_forms.py`, `wordlist/jlpt.py`
- Test: `curriculum/_build/wordlist/test_jlpt.py`, `wordlist/test_grammar_forms.py`

**Interfaces:**
- Produces:
  - `index.JmdictIndex` with `by_key(form, reading) -> list[Entry]`, `by_form(form)`, `entry(seq)`, `gloss_words(seq, sense=None) -> set[str]` (stemmed). `Entry` is the `sources.load_jmdict_entries()` dict.
  - `grammar_forms.GRAMMAR_AFFIXES` = `{'お','ご','みたい','がる','にくい','づらい','がたい','かねる','がち','っぽい','次第','おき','らしい'}`.
  - `grammar_forms.grammar_form(entry, index, tagger, *, listed: bool, named: bool) -> str | None` returning `'particle or auxiliary'`, `'affix'`, `'potential form'`, `'phrase'` or `None`. `listed` = a JLPT row lists it; `named` = the beginner layer or an override names it.
  - `jlpt.JlptRow(level: int, expression: str, reading: str, meaning: str)`; `jlpt.load_rows(data_dir) -> list[JlptRow]`; `jlpt.split_row(row) -> list[JlptRow]`; `jlpt.clean(text) -> list[str]` (candidate spellings); `jlpt.match(rows, index, tagger) -> JlptMatch` with `.words: dict[int, int]` (seq → highest JLPT level), `.grammar: list[tuple[JlptRow, str]]`, `.unmatched: list[tuple[JlptRow, str]]`, `.sense_ties: list[JlptRow]`; `jlpt.coverage(match, list_keys: set[tuple[str, str]], list_seqs: set[int]) -> dict[int, dict]` with keys `matched`, `in_list`, `outside_set`, `coverage`, `strict`.

- [ ] **Step 1: Write the failing tests** (real JMdict; `skipUnless` the data file exists):
  - `split_row(回る、回す / まわる、まわす)` → 2 rows; `split_row(足; 脚 / あし)` → 1 row.
  - `clean('けっこん (する)')` contains `'けっこん'`; `clean('〜だけ')` contains `'だけ'`.
  - `match`: いる "to be" → entry form 居る; いる "to need" → 要る; だけ → in `.grammar`; ラジオカセ → in `.unmatched`.
  - `grammar_form`: 話せる → `'potential form'`; 何も (listed=False) → `'phrase'`; 何も (listed=True) → `None`; みたい → `'affix'`; こんにちは → `None` (interjection); が → `'particle or auxiliary'`; そう (adverb entry) → `None`.
  - `coverage`: a matched word outside the kanji set counts in `matched` but not `in_list`; an unmatched row lowers `strict` only; a word with the same (form, reading) as a list word counts as covered.
- [ ] **Step 2: Run** `.venv/bin/python -m unittest wordlist.test_jlpt wordlist.test_grammar_forms -v` → FAIL.
- [ ] **Step 3: Implement.** Port from `gen.py`: the JLPT loop, `grammar_form`, `phrase_parts`, `E2U`, the stem/gloss helpers, `coverage`. Sense match = most shared gloss words with the row meaning, then `is_common`, then lowest seq; record a tie when the top two share the score.
- [ ] **Step 4: Run the tests** → PASS.
- [ ] **Step 5: Commit** `feat(curriculum): strict JLPT matching and grammar-form rules`.

### Task 3: Today's words — sense match, displayed spelling, merge review

**Files:**
- Create: `curriculum/_build/wordlist/current_words.py`
- Test: `curriculum/_build/wordlist/test_current_words.py`

**Interfaces:**
- Consumes: `JmdictIndex` (Task 2).
- Produces:
  - `CurrentWord(slug, form, reading, meaning, level, sort_order)`; `load_current() -> list[CurrentWord]` (from `vocabulary/items.json` + `ladder.json`).
  - `match_current(words, index) -> dict[str, int]` (slug → seq). Sense match like Task 2; a する verb maps to its noun only when it has no entry of its own.
  - `display_form(word: CurrentWord | None, entry, kanji_set: set[str]) -> str` — kept word: today's spelling; new word: JMdict spelling (kana when the first sense is "usually kana"); any spelling with a kanji outside `kanji_set` → JMdict spelling.
  - `merge_kind(a: CurrentWord, b: CurrentWord, seq: int, index) -> str` → `'merge' | 'reading' | 'kanji' | 'meaning'`.
  - `review_merges(words, matches, index) -> list[MergePair]`, `MergePair(kept: str, other: str, kind: str)`; kept = earlier `(level, sort_order)`. A pair of kind `reading`, `kanji` or `meaning` keeps both slugs as list items with the same seq (Task 5 places and counts each).

- [ ] **Step 1: Write the failing tests** (real data, `skipUnless`): おす "male" → not the seq of 押す; わた "cotton" → seq of 綿; 制する → its own entry; pairs: 電話/電話する `merge`, こと/事 `merge`, メガネ/眼鏡 `merge`, 四 し/四 よん `reading`, 速い/早い `kanji`, 本 "book"/本 "counter" `meaning`, 上げる/あげる `meaning`; `display_form` keeps 要る for the kept word; `match_current` gives `hon` and `hon-counter` the same seq and both slugs survive (no dict keyed by seq loses one); `review_merges` on the real list gives 58 `merge` and 12 others (assert `50 <= merges <= 66` to allow the POS-aware counts to move numbers a little).
- [ ] **Step 2: Run** → FAIL.
- [ ] **Step 3: Implement.** Port `cur_seq`, `form_of`, `same_sense`, `merge_kind` from `gen.py` (hiragana-normalise readings before comparing; a する pair needs different forms).
- [ ] **Step 4: Run** → PASS.
- [ ] **Step 5: Commit** `feat(curriculum): match today's words by sense and review merges`.

### Task 4: Beginner layer data and sentence check

**Files:**
- Create: `curriculum/_build/beginner_layer.json`, `curriculum/_build/wordlist/beginner.py`
- Test: `curriculum/_build/wordlist/test_beginner.py`

**Interfaces:**
- Produces:
  - `beginner_layer.json`: `{"names": {"スミス": "すみす", "山田": "やまだ"}, "objectives": [{"id": "hello", "can_do": "…", "by_level": 1, "groups": [], "add": ["こんにちは", …], "sentences": [{"ja": "…", "grammar": ["…"], "readings": {"三百円": "さんびゃくえん"}}]}], "exact_levels": {"1": ["これ", "私(わたし)", "何(なに)", "何(なん)", …], "2": […], "3": […], "4": […]}, "wait_for_grammar": {"よう": "youni"}}` — a kanji spelling with more than one reading carries `(reading)`; a bare spelling names only the beginner word of that spelling. Port the 16 objectives (spec §5.2: `hello` at level 1 is new), groups, `add` lists, exact levels and 79 sentences from `gen.py` `OBJECTIVES`, `LAYER_AT`, `LAYER_ADD`, `WORD_WAITS_FOR_GRAMMAR` and `objective_sentences.SENTENCES` / `NAMES`. Level 1 is the hand-picked 45 of the `hello` objective and the level-1 exact list.
  - `load_layer(path=…) -> Layer`.
  - `ItemKey = str` — today's slug, or `seq:<n>` for a new word.
  - `sentence_words(text, readings, tagger, index, items) -> SentenceWords` (`keys: list[ItemKey]`, `problems: list[str]`). Rules (port `objective_sentences._analyse`): particles and symbols skipped; a run of 2–4 tokens is one word when it is a headword, and a run with a particle only when it is an item (はじめまして); a conjugated surface that is an item counts as that item (ください, not 下さる); a kanji spelling that a beginner word has means that word (私 → わたし); **proper nouns are checked** (日本, アメリカ) unless `names` lists them; a number with a counter needs its reading in `readings` unless the pair is a taught word (三つ), and then needs the number words and the counter; a problem when it has none.
  - `layer_pins(layer, current, index, kanji_of, kanji_slots: list[int]) -> tuple[dict[ItemKey, int], list[str]]` → (item → pin level, skipped words with reason). Rules: exact levels first; sentence words before group words; group words only when in today's levels 1–12 or N5; earliest level wins; 90% kanji budget; ≤110 words a level; an item that stays apart (Task 3) pins from its own group.
  - `check_sentences(layer, item_level: dict[ItemKey, int], grammar_level: dict[str, int], …) -> list[SentenceResult]` (`objective`, `level`, `ja`, `words_above`, `grammar_above`, `to_check`). Grammar = the listed points plus `generate_content/grammar_detect.detect(ja, 60)` matches; a match inside a taught multi-token item is skipped (はじめまして is not て-form); an ambiguous match goes to `to_check` (the operator reads it), not to a failure.

- [ ] **Step 1: Write the failing tests:** level 1 holds こんにちは, ありがとう, すみません, はじめまして and exactly 3 number words (一 二 三); これ 1, この 2, こちら 3, こんな 4; 本 pins at 1, not 8; 私 わたし pins at 1 and 私 わたくし is not pinned; `sentence_words("私は学生です。")` holds the わたし key; `コーヒーをください。` holds the ください item key; `日本へ行きます。` holds 日本 (a proper noun is checked); `山田さんです。` gives no problem (a listed name); `三百円です。` without `readings` gives a problem naming 三百円, with `{"三百円": "さんびゃくえん"}` it holds 三, 百 and 円; 本 "counter" (an item that stays apart, Task 3) pins at 8 by its own group; a test layer whose sentence uses a word pinned at 9 for a level-3 objective returns one failure naming the word; `はじめまして。` has no grammar failure; on the real layer `layer_pins` gives no skipped sentence word and all 79 sentences pass.
- [ ] **Step 2: Run** → FAIL.
- [ ] **Step 3: Implement** by porting `offer()`, the pin sort `(prio, level, today)`, the budget, `objective_sentences.check` and `_analyse`.
- [ ] **Step 4: Run** → PASS.
- [ ] **Step 5: Commit** `feat(curriculum): beginner layer with representative sentences`.

### Task 5: Build the word list

**Files:**
- Create: `curriculum/_build/wordlist/build.py`, `wordlist/register.py`, `wordlist/same_spelling.py`, `curriculum/_build/word_list_overrides.json` (`{"add": [], "remove": [], "pin": {}}`), `curriculum/_build/jlpt_exceptions.json`, `curriculum/_build/same_spelling.json`, `curriculum/_build/review_cues.json`
- Create (generated, checked in): `curriculum/_build/word_list.json`, `curriculum/replacements.json`, `curriculum/_build/reports/word-list-report.json`
- Test: `curriculum/_build/wordlist/test_build.py`

**Interfaces:**
- Consumes: Tasks 1–4.
- Produces:
  - `jlpt_queue(match, counts, index) -> list[int]` — N5…N1; inside a level by subtitle count, then JMdict frequency.
  - `subtitle_queue(counts, index, ok: Callable[[int], bool]) -> list[int]`.
  - `merge_queues(jq, sq, *, early_places: int, early_share: float = 0.75, late_share: float) -> list[int]` — a word in both takes its earlier position.
  - `solve_late_share(...) -> float` — smallest share that meets the JLPT target: every N5–N2 word, and `n1_target(rows) = ceil(0.8 × rows)` N1 words, where rows = matched + unmatched N1 rows. The build checks the target again, unrounded, after the layer, the overrides and the items that stay apart are in, and fails naming the count.
  - `check_exceptions(match, list_keys, exceptions) -> tuple[list[str], list[str]]` — (missing: N5–N2 words and unmatched N5–N2 rows that `jlpt_exceptions.json` does not name; pending: named ones whose decision is still `pending`). A missing one fails the build; a pending one is reported, and fails only `content_marks.py --release` (Task 10).
  - `jlpt_exceptions.json`: `{"words": {"<form>|<reading>": {"reason": "kanji outside the set", "proposal": "kana", "decision": "pending", "usage_cue": true}}, "rows": {"<expression>|<reading>": {"reason": "no dictionary match", "proposal": "leave-out", "decision": "pending"}}}`. Words and rows are counted apart (29 words, 16 N5–N2 rows in the preview). `decision` is `pending` until the operator sets `kana`, `add-kanji` or `leave-out` for that one entry (decision 15); the build then checks the outcome (a `kana` word is in the list in kana; an `add-kanji` word's kanji is in the set). `usage_cue` is true when the kana spelling is also another list word (あめ: 飴 and 雨; 11 of the 29): such a word needs a review cue (Task 5 `review_cues.json`) before it ships in kana.
  - `word_list.json`: `{"_generated_by", "settings": {"early_share", "late_share", "level_sizes"}, "words": [{"slug", "seq", "form", "reading", "meaning", "accepted", "jlpt", "sub_rank", "source", "pin", "soft_pin", "place", "kept", "register_label", "register_note", "spelling_rule", "review_cue"}]}` sorted by place, then slug. The slug is the key; `seq` is not unique. `source` ∈ `jlpt`, `subtitles`, `layer:<objective>`, `soft-pin`, `override`, `apart:<kept slug>` (an item that stays apart from a merge). `kept` = today's slug or null. New-word slugs, meanings and accepted answers reuse `import/build_vocab_skeleton.py` (`headword`, `assign_slugs`, the meaning cleaning). The words of a `pair` share the first word's meaning text (四 し is "four", not "four (alt)").
  - `replacements.json`: `{"items": {"vocabulary:<other slug>": "vocabulary:<kept slug>"}, "passages": {}}` from the `merge` pairs only.
  - `word-list-report.json`: `{"tables": [{"id", "title", "note", "cols", "rows"}]}` with ids `layer`, `layer-check`, `jlpt-cov`, `jlpt-exc`, `jlpt-nomatch`, `merges`, `same-spelling`, `cues-missing`, `retired`, `non-joyo` (same shapes as the preview tables). Coverage percentages are rounded **down** (never up to a target).
  - `wordlist/register.py`: `load_register(jmdict_gz) -> dict[int, tuple[tuple[str, ...], str]]` (seq → register labels of the first sense, and its `s_inf` note; port `REG_TAGS` and the gzip parse of `gen.py`); `formal_speech(labels, note, pos) -> bool`; `register_label(labels, note) -> str` — the short learner label (port `reg_text`: the tags, or `formal` for a "more formal/polite than" note, else `""`). `register_note` = the JMdict note (port `reg_note`); it goes to the item details, not the card (私 わたし "slightly formal or feminine").
  - `same_spelling.json` (hand-kept, decision 16 approved): `{"<spelling>": {"rule": "pair" | "split" | "check", "order": ["<reading>", …]}}`, seeded from `gen.py` `SAME_SPELLING` (the review's 41 same-level spellings and 12 others). An order entry is a reading, or the first word of a meaning when the readings are the same (`"コート": {"rule": "split", "order": ["coat", "court"]}`). `wordlist/same_spelling.py`: `spelling_groups(words) -> dict[str, list[str]]` (spelling → slugs, in teaching order: the file's order; else standalone before bound (suffix, counter, prefix), then JLPT level, then today's level — subtitle ranks never decide); `default_rule(group) -> str` (`pair` for one meaning, else `split`); `check_spelling_pins(groups, rules, pins) -> tuple[dict[str, int], list[str]]` — runs **before** level assignment: a pin on a later word pins the first word at the same level (pulls), and a later word pinned below the first word's exact pin is a conflict; `order_ok(rule, first_level, level, pinned) -> bool` — `pair`: never before the first; `split`: after the first, or at the same level only by a pin; `check`: no rule. `same_spelling_rows(words, …)` — the report: spelling, reading, meaning, register, JLPT, subtitle rank, level, why, rule, order, check (port the `same-spelling` table of `gen.py`).
  - `review_cues.json` (hand-kept): `{"<slug>": "<short phrase, target in 【】>"}`, seeded with the review's examples: `nani` `【何】を`, `nan` `【何】ですか`, `hon` `【本】を読む`, `hon-counter` `ペンを二【本】`. The `cues-missing` table lists every `pair` or `split` word and every `usage_cue` exception without a cue, by level (the content work list; Part B Task 10 shows the cue).
  - CLI: `python curriculum/_build/wordlist/build.py` exits 1 on: a missing exception, an N1 count below `n1_target`, a same-spelling pin conflict, a failing beginner sentence, an override that removes a layer or N5–N2 word. Without source data it exits 2 and prints `run curriculum/_build/import/fetch_sources.sh --wordlist`.

- [ ] **Step 1: Write the failing tests:** `merge_queues` at 3:1 gives `[j1, j2, j3, s1, j4, …]`; a seq in both queues appears once, at its earlier position; `check_exceptions` names a missing N5 word, passes when the exception exists, and returns a `pending` one in its second list; an exception with decision `kana` whose word is not in the list in kana fails; `n1_target(2657) == 2126` and a list with 2,125 N1 words fails; an override `remove` of an N5 word raises `BuildError` naming it; an override `add` pushes out the lowest-ranked rule word that is not N5–N2; total items (the items that stay apart included) equal the sum of level sizes ± the 150–170 slack; `hon` and `hon-counter` are both in `word_list.json`; two runs on the same inputs give identical JSON; missing data → exit code 2 and the fetch command in stderr. `formal_speech`: 私 わたくし (note "more formal than") and 申す (humble verb) are true, 奥さん (honorific noun) is false; `register_label` of 私 わたくし is `formal`. Same spelling: the order of 上 is うえ before じょう, of 家 いえ first, of 車 くるま first, of 人 ひと before じん and にん, of コート "coat" before "court" (by meaning: one reading); `default_rule` gives `pair` for 何 and `split` for 所 ところ / しょ (a counter is never the same meaning); `check_spelling_pins` pulls 一日 ついたち to いちにち's level when only いちにち is pinned earlier, and returns a conflict naming both pins when ついたち is pinned at 5 and いちにち at 2 under its rule; 四 し and 四 よん share the meaning "four".
- [ ] **Step 2: Run** → FAIL.
- [ ] **Step 3: Implement** by porting the queue, share and `late` solve, pin cut and `ok()` of `gen.py`. Overrides and the layer add words; the same number of lowest-ranked rule words leave (never N5–N2).
- [ ] **Step 4: Run** the tests → PASS. Run the build; check the report against spec §5.1: N5 702/704, N4 650/651, N3 2,047/2,056, N2 1,664/1,681, N1 ≥ 2,126 of 2,657 rows (small moves are expected from the POS-aware counts; write the real numbers into the spec §5.12 if they move); 0 same-spelling conflicts; 29 exception words and 16 N5–N2 rows, all `pending`.
- [ ] **Step 5: Commit** `feat(curriculum): build the word list from JLPT and subtitle frequency`.

### Task 6: Kanji set from the word list

**Files:**
- Modify: `curriculum/_build/import/build_skeleton.py` (`select_corpus`, `CORPUS_SIZE = 2050`, main)
- Test: `curriculum/_build/import/test_build_skeleton.py` (create)

**Interfaces:**
- Consumes: `word_list.json` display forms (Task 5).
- Produces: `select_corpus(kanjidic, required: set[str], size: int = 2050) -> list[str]` — every required kanji, then Jōyō by KANJIDIC frequency to `size`; a non-Jōyō kanji only when required. `skeleton.json` as today; `required` now comes from `word_list.json` plus the kept N5/N4 kanji datasets.

- [ ] **Step 1: Write the failing test:** with a fake KANJIDIC, a required non-Jōyō kanji is in the result; an unrequired non-Jōyō kanji with a high frequency is not; the result length is `size`.
- [ ] **Step 2: Run** → FAIL. **Step 3: Implement.** **Step 4: Run** → PASS; run the script; check about 56 non-Jōyō kanji.
- [ ] **Step 5: Commit** `feat(curriculum): kanji set follows the word list`.

### Task 7: Fewer radicals

**Files:**
- Modify: `curriculum/_build/import/build_decomposition.py`, `curriculum/_build/visually_similar.py` (remove the 日/曰 pair)
- Test: `curriculum/_build/import/test_build_decomposition.py` (create)

**Interfaces:**
- Produces: `split_rare_parts(decomposition: dict[str, list[str]], taught_kanji: set[str], children: Callable[[str], list[str]], named: Callable[[str], bool]) -> dict[str, list[str]]` (repeat to a fixed point); `unused_radicals(decomposition, radicals) -> set[str]`; `NEW_PART_NAMES: dict[str, str]` for the 10–13 new parts (the build fails and lists any new part without a name).

- [ ] **Step 1: Write the failing tests:** 語 → `[言, 五, 口]`; 体 stays `[亻, 本]` (本 is taught); 擁 → `[扌, 亠, 乡, 隹]` (雍 used once, 4 parts allowed); a part with an unnamed child is not split; 巳, ヨ and 曰 are in `unused_radicals`; `KANJI_OVERRIDES` still win.
- [ ] **Step 2: Run** → FAIL. **Step 3: Implement** per spec §5.5; unused radicals are left out of `decomposition.json` (they retire through the registry), not parked at level 60. Add proposed `NEW_PART_NAMES` and list them in the report for the operator.
- [ ] **Step 4: Run** → PASS; run the rebuild chain; check about 664 radicals.
- [ ] **Step 5: Commit** `feat(curriculum): split rare radical parts, retire unused radicals`.

### Task 8: Ladder — kanji deadlines, soft pins, word fill

**Files:**
- Modify: `curriculum/_build/ladder.py`
- Test: `curriculum/_build/test_ladder.py`

**Interfaces:**
- Consumes: `word_list.json` (`pin`, `soft_pin`, `place`, `jlpt`, display `form`), `skeleton.json`, `decomposition.json`.
- Produces:
  - `LEVEL_SIZES = {1: 45, 2: 70, 3: 90, 4: 115, 5: 125, 6: 135, 7: 145}`, `LEVEL_MIN = 150`, `LEVEL_MAX = 170`, `SOFT_PIN_LAST_LEVEL = 20`, `PIN_KANJI_BUDGET = 0.9`. Remove `AUTHORED_WORD_LEVELS` and `DERIVED_WORD_LEVELS`.
  - `kanji_deadlines(words) -> dict[str, int]` — per kanji, the earliest pin level of a word that needs it (soft pins give 20).
  - `order_kanji(kanji, words, overrides, deadlines) -> list[str]` — greedy pick (rule 1a: N5/N4 and hard-pinned words drive phase 1) except that a kanji is placed when the slots left before its deadline cannot hold all kanji with that deadline (earliest deadline first). Raises `LadderError(level, kanji)` when deadlines do not fit.
  - `FORMAL_SPEECH_LEVEL = 20`, `FORMAL_PER_LEVEL = 5`.
  - `place_words(words, kanji_level, sizes, spelling_order, grammar_level) -> dict[str, int]` (slug → level) — spec §5.4 rule 3 steps 1–9: every item in `word_list.json` takes one place in the sizes, the items that stay apart too (step 0); step 7 formal speech: the i-th formal-speech word (by register label, then rank) waits for level `20 + i // 5`; step 8 same spelling: a word waits for its first reading (`order_ok`, Task 5); step 9 a word in `wait_for_grammar` (よう) waits for its point's level (ように, 14).
  - `main()` exits 1 on a breach, a hard pin it cannot honour, or a level size outside its range; it lists dropped soft pins and words placed before their place. After placing, it **reruns the same-spelling check and the beginner sentence check** (Task 4 `check_sentences`) against the final levels and exits 1 on a broken order or a failing sentence: the fill can move words that the word list only placed.

- [ ] **Step 1: Write the failing tests:** a kanji needed by pins at 4 and 9 lands by level 4; deadlines that exceed a level's slots raise `LadderError` naming the level; a soft-pinned word lands ≤ 20; in levels 1–10 the fill takes an N5 word before an N4 word and both before a non-JLPT word; levels 1–3 hold exactly 45/70/90 in a fixture large enough, counting an item that stays apart as one; a level with 149 possible words fails; a kana-only word never comes before its place; a word never comes before its kanji; in a fixture with 7 formal-speech words, the 6th and 7th land at level 21 or later; a `split` word whose first reading lands at 8 lands at 9 or later; よう lands at or after ように's level; a fixture where the fill pushes a sentence word past its objective level makes `main()` exit 1 naming the sentence.
- [ ] **Step 2: Run** `.venv/bin/python -m unittest test_ladder -v` → FAIL.
- [ ] **Step 3: Implement** by porting the deadline pick and the fill loop of `gen.py` (`RAMP`, the `base`/`cand` fill). Keep rules 2, 4, 5, 7 unchanged.
- [ ] **Step 4: Run** → PASS; run `ladder.py`; check: soft pins dropped 0, today's L1–20 words past 20: 0 (the formal-speech words wait by design: 9 in the preview), level 1 = 45 items, 0 broken same-spelling orders, 79 of 79 sentences pass.
- [ ] **Step 5: Commit** `feat(curriculum): ladder with kanji deadlines and level sizes`.

### Task 9: `generate.py` reads the word list; retirements

**Files:**
- Modify: `curriculum/_build/generate.py` (`_vocab_sources`, `VOCAB_SKELETON_PATH` → `WORD_LIST_PATH`), `curriculum/_build/import/build_vocab_skeleton.py` (keep helpers, remove `main`'s output), `curriculum/schema/curriculum.schema.json` (optional string fields `review_cue`, `register_label`, `register_note` on vocabulary items)
- Delete: `curriculum/_build/vocab_skeleton.json`
- Test: `curriculum/_build/test_generate_ladder.py`

**Interfaces:**
- Produces: `_vocab_sources() -> list[tuple[str, list[dict]]]` — `("n5", kept N5 hand entries)`, `("n4", kept N4 hand entries)`, `("list", new words from word_list.json)`. A hand entry whose slug is not a `kept` slug in `word_list.json` is skipped (it retires). A kept entry takes `form` from the word list (displayed spelling) and keeps its content. Every vocabulary entry gains `review_cue`, `register_label`, `register_note` from `word_list.json` (Part B Task 2 compiles them), and the words of a `pair` take the shared meaning text.

- [ ] **Step 1: Write the failing tests:** a hand word that the word list does not keep is not in `vocabulary/items.json`; the `other` word of a merge pair is not in it; `hon` and `hon-counter` are both in it, with their own levels; a kept word keeps its slug and mnemonic; a new word has the word-list slug and no mnemonic; `nani` has `review_cue` `【何】を`; `shi-num` has the meaning "four".
- [ ] **Step 2: Run** → FAIL. **Step 3: Implement.**
- [ ] **Step 4: Run** all `_build` tests, then the full chain: `wordlist/build.py`, `import/build_skeleton.py`, `import/build_decomposition.py`, `ladder.py`, `generate.py`, `generate_deps.py`, `npm run validate-schema`, `npm run compile-curriculum -- --update-registry`. Expected: retired about 4,870 words, 179 radicals, 52 kanji in `id-registry.json` `retired`. Then check that the vocabulary count per level is the same in `word_list.json` (after the ladder), `ladder.json`, `vocabulary/items.json` and the compiled db (`SELECT level, COUNT(*) FROM items WHERE item_type = 'vocabulary' GROUP BY level`); add this as an assert in `generate.py`'s summary.
- [ ] **Step 5: Commit** (code and regenerated files separately) `feat(curriculum): generate words from the new word list`.

### Task 10: Keep / regenerate marks and the release gate

**Files:**
- Create: `curriculum/_build/reports/content_marks.py`, output `curriculum/_build/reports/content-marks.json`
- Modify: `curriculum/_build/generate_content/validate_mnemonics.py` (`validate_kanji`)
- Test: `curriculum/_build/reports/test_content_marks.py`

**Interfaces:**
- Produces:
  - `content-marks.json`: `{"<type>:<slug>": {"mark": "new" | "regenerate-parts" | "regenerate-wrong-part" | "regenerate-later-word" | "regenerate-later-pointer" | "regenerate-retired-link" | "keep", "reasons": [str]}}` for every item and passage with content (`passage:<slug>` for passages).
  - `radical_tags_outside_parts(mnemonic: str, part_meanings: set[str]) -> list[str]`; `validate_kanji` rejects a draft when it returns anything (the permanent check).
  - CLI `content_marks.py [--release]`. With `--release` it exits 1 when any of these is not zero (gate B): later-word or retired-link marks; grammar sentences in levels 1–20 with a word above their point's level; passages below one of their words or grammar points; kept words whose displayed spelling has a kanji that their old spelling did not have; failing beginner sentences; missing JLPT exceptions, and exceptions whose decision is still `pending`; same-spelling pin conflicts or broken orders; a `split` word of levels 1–10, or a `usage_cue` exception, without a review cue.

- [ ] **Step 1: Write the failing tests:** a kanji whose parts changed → `regenerate-parts`; a mnemonic tag `<radical>five</radical>` on 語 with parts 言 吾 → `regenerate-wrong-part`; an example sentence using a level-12 word on a level-5 item → `regenerate-later-word`; a passage linking a retired slug → `regenerate-retired-link`; `--release` exits 1 with one later-word mark and 0 with none; `--release` exits 1 with one `pending` exception and names it; `validate_kanji` rejects a tag outside the parts.
- [ ] **Step 2: Run** → FAIL. **Step 3: Implement.** **Step 4: Run** → PASS; run on the real build; compare with spec §5.7 (passages 60/11/30, grammar 1,554/61/168, word examples 3,452/175/1,462).
- [ ] **Step 5: Commit** `feat(curriculum): keep/regenerate marks and release gate B`.

### Task 11: Coverage reports

**Files:**
- Create: `curriculum/_build/reports/coverage.py`
- Test: `curriculum/_build/reports/test_coverage.py`

**Interfaces:**
- Produces: `exposure(tokens: list[list[int]], level_of: dict[int, int], level: int) -> tuple[float, float]` (tokens map to seqs as in the sentence check of Task 4: 私 counts as わたし) → (content-word exposure, share of sentences with every content word taught); tables `exposure`, `exposure-missing`, `anime`, `anime-missing` appended to `word-list-report.json`. Anime (decision 14, approved): `load_anime_ranks(path) -> list[str]` reads `curriculum/_build/data/jiten_anime_freq.csv` (header `Word,Form,Rank`: spelling, kana reading, rank; no counts; a repeated `(Word, Form)` keeps its first rank) and maps each row to a list slug or a JMdict entry, content words only (of the spelling's entries and the kana entries of the reading, the one with the most subtitle use: Jiten can name the wrong entry for a kana token, 藻 for the particle も); `anime_share(ranked, level_of, level, top) -> float` = share of the top 1,000 / 5,000 / 10,000 content words taught by level L (a share of top words, not of word use). The file is local only: the operator downloads it from jiten.moe (Other → Anime → CSV; the API refuses scripts with HTTP 418, so `fetch_sources.sh` cannot fetch it). Without the file the table says "not run: jiten_anime_freq.csv is missing". `NOTICE` needs no line: nothing from the list ships.

- [ ] **Step 1: Write the failing tests:** two sentences, one with all words taught at level 5 → `(…, 0.5)`; particles and names are not counted; the table title says "Content-word exposure" and its note says it is not comprehension. A fixture CSV with `Word,Form,Rank` rows (a repeated row, a particle, a kana token whose Word names a rare kanji entry) → `load_anime_ranks` keeps the first rank, drops the particle, maps the kana token to the common entry; `anime_share` over 4 ranked words with 2 taught by L → 0.5.
- [ ] **Step 2: Run** → FAIL. **Step 3: Implement** (port `count_tatoeba.py`, the `conv` table and the `anime` block of `gen.py`; Tatoeba from `_build/data/jpn_sentences.tsv.bz2`). **Step 4: Run** → PASS; check exposure L10 about 64%, L60 about 93%; with the anime file, the top 1,000 anime words at L20 about 67% (now 41%).
- [ ] **Step 5: Commit** `feat(curriculum): content-word exposure and anime coverage reports`.

### Task 12: Studio — word-list page, mark and source columns

**Files:**
- Create: `web/server/curriculum/wordListReport.ts`, `web/src/pages/WordList.tsx`
- Modify: `web/server/curriculum/api.ts` (routes), `web/server/curriculum/loader.ts` (attach `mark`, `source` to item models), `web/src/pages/ContentList.tsx`, `web/src/pages/Levels.tsx`, `web/src/App.tsx` (route + nav), `web/src/types/api.ts`
- Test: `web/server/curriculum/wordListReport.test.ts`

**Interfaces:**
- Produces: `GET /api/curriculum/word-list` → the report tables plus `content-marks.json` counts; `PUT /api/curriculum/word-list/beginner-layer` → validates `{objectives: [{id, add: string[], remove: string[]}]}` and writes `curriculum/_build/beginner_layer.json` (the operator then reruns the build); item models gain `mark: string | null` and `source: string | null`.

- [ ] **Step 1: Write the failing tests:** the loader reads a fixture report and marks file; an item gets its mark; the PUT rejects a non-string word and writes a valid change.
- [ ] **Step 2: Run** `npm run test:studio` → FAIL. **Step 3: Implement.** The page renders each table generically (title, note, columns, rows), with the beginner layer first (sentence pass/fail and "to check" per objective, add/remove inputs), then exceptions and unmatched rows (each with its `pending` or decided state), same-spelling words (rule, order, check) and missing cues, merges, retired items, coverage. Mark and source are a column and a filter on Content and Levels. Word rows show the reading and the short register label (`register_label`); the full note (`register_note`) shows on hover and in the item's details. A moved word shows "from L6" (its old level).
- [ ] **Step 4: Run** → PASS; `npm run studio`, open http://localhost:4701 and check each table loads.
- [ ] **Step 5: Commit** `feat(studio): word-list review page, mark and source filters`.

### Task 13: Final preview for the operator

- [ ] **Step 1:** Run the full chain of Task 9 Step 4, then `content_marks.py` and `coverage.py`. Run the local WaniKani check `.workbench/wanikani-compare/gen.py` against the new list (do not change `compare.html`; its reasons stay local).
- [ ] **Step 2:** Update the numbers in spec §5.12 and §12 where the real build differs from the preview.
- [ ] **Step 3:** Commit the generated files `chore(curriculum): rebuild with the new word list`.
- [ ] **Step 4:** Stop. Report to the operator: Studio word-list page, the open decisions (15: each of the 29 exception words and 16 N5–N2 rows, still `pending`; the 4 `check` spellings of decision 16), and the counts. **Content regeneration does not start until the operator approves this preview in Studio.**

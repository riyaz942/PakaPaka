# Curriculum Content Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Status:** proposal of 25 December 2026. Nothing has started. It waits for the operator: the decisions D1–D5 below, and the cards of levels 1–3.

**Goal:** Give the final skeleton (9,133 words, 2,050 kanji, 701 radicals, 161 grammar points) correct, natural and readable content: first levels 1–3 as a pilot, then 4–10, 11–20, and the rest in batches.

**Architecture:** The content lanes exist (`docs/workflows/README.md`): a new Claude session writes a small batch, a machine gate checks each item, and the session commits. Three things are missing, and Tasks 1–3 add them: the lanes do not see an item whose text exists but no longer fits, the example gate allows words of the next level, and no record tells who reviewed a text. After that, the work is lane runs, an independent review, and the operator's read.

**Tech Stack:** Python 3 (`curriculum/_build/.venv`), the lanes in `curriculum/_build/generate_content/`, `scripts/run-content-lane.sh`, Curriculum Studio (`npm run studio`), jest and TypeScript for the compile and the answer test.

**Spec:** `docs/superpowers/specs/2026-12-12-curriculum-word-list-restructure-design.md` (§5.7 marks, §5.11 release gate, §27–§37). Decisions: `docs/superpowers/specs/2026-12-24-curriculum-decision-ledger.md`. Cards of levels 1–3: `docs/superpowers/specs/2026-12-25-beginner-card-proposals.md`.

## Global Constraints

- The words, levels, order, ids and slugs do not change. Ids come only from `curriculum/id-registry.json`. A slug never changes when a name changes (礻 stays `cult`).
- Levels 1–3 are approved by exact text (`beginner_manifest.json`). An agent never writes an approval. `approvals.release` stays `null` until the operator gives it.
- No session sets `review_status: reviewed`. Only the operator does, in Studio. AI review is never called a human review.
- No mass regeneration. A reviewed text that still fits stays, also after a change of a prompt. Do not raise `PROMPT_VERSION` to redo old text.
- A sentence uses only words and grammar at or below the level of its item. For grammar of levels 1–20 this is a release gate.
- One stored answer holds one answer, with no dots at its edge, no “/” and no bracket that hides a word.
- Do not weaken a validator, a test or an approved word list to make a text pass.
- `mobile/` and the bundled `curriculum.db` do not change in this plan. Compile to `/tmp`.
- Commits stay local on `curriculum/cleanup`. No push, no release, no deployment.
- Tell the operator how long a long run takes before it starts.

## Review Focus

1. A kanji story is rewritten, but its mark stays, so the lane writes it again for ever. Expected: the mark goes when the story names each part of today. (Task 1)
2. The last word of a level gets an example with a word of the next level. Expected: the gate rejects it. (Task 2)
3. A text changes after its review and still counts as reviewed. Expected: a new text has no review. (Task 3)
4. A run stops in the middle. Expected: the next run takes only the open items and changes no finished one. (Task 1)
5. A word story is written before the story of its kanji. Expected: the lane stops and names the kanji. (Task 6, Step 4)

## Baseline (25 December 2026, metadata version 78)

Reproduce it (about 3 minutes for the build, 30 seconds for the counts), from `curriculum/_build`:

```bash
./chain.sh                                  # the whole build and the reports
./tests.sh                                  # 620 Python tests, all pass
.venv/bin/python reports/content_marks.py   # the counts below
cd ../.. && npm test && npm run test:studio && npm run validate-schema && npm run check-contrast
mkdir -p /tmp/cdb && COMPILE_OUTPUT_PATH=/tmp/cdb/curriculum.db npm run compile-curriculum   # raises the version by 1
```

Work that is open, by level band. “None” has no text. “Does not fit” has a text that must change.

| | 1–3 | 4–10 | 11–20 | 21–60 |
|---|---:|---:|---:|---:|
| Radicals: all / none / story does not fit | 83 / 2 / 1 | 156 / 4 / 3 | 143 / 11 / 5 | 319 / 288 / 2 |
| Kanji: all / none / story does not fit | 70 / 0 / 6 | 210 / 1 / 40 | 300 / 22 / 94 | 1,470 / 1,374 / 29 |
| Words: all / no story and no examples | 205 / 40 | 970 / 522 | 1,500 / 1,108 | 6,458 / 6,315 |
| Words: examples do not fit | 153 | 365 | 152 | 21 |
| Words: counting table missing / reading note points to a later word | 3 / 1 | 12 / 5 | 2 / 8 | 0 / 0 |
| Grammar points: all / marked | 20 / 10 | 44 / 1 | 63 / 31 | 34 / 15 |
| Cues: exist (no human read them) / to write | 19 / 0 | 7 / 76 | 3 / 72 | 3 / 120 |
| Passages: exist / to write (3 for each level 2–20) | 6 / 0 | 19 / 3 | 33 / 7 | — |

- One word story does not fit: ええ (level 4–10).
- 41 sentences or passages link a word that left (`reports/reference-draft.json`): 19 grammar, 20 word examples, 2 passages.
- 9 places in 6 passages are above their level. 15 passages use a word that they do not declare.
- `reports/content_marks.py --release --db /tmp/cdb/curriculum.db`: 15 of 26 checks fail. All 15 are content or approvals. (Without `--db` it is 16, because the bundled database is the old one.)
- `generate.py` exits 1, because the sentence pools of 40 grammar points fail. So the CI job “generator reproduces committed JSON” is red until Task 7 is done.

Measured on earlier runs in `.content-runs/` (time and price of the session, for each item):

| Lane | Items measured | Price | Time |
|---|---:|---:|---:|
| radical story | 30 | $0.11 | 0.9 min |
| kanji story | 250 | $0.09 | 1.0 min |
| grammar story | 66 | $0.17 | 2.0 min |
| grammar sentence pool | 92 | $0.21 | 2.8 min |
| grammar accepted answers | 129 | $0.22 | 0.9 min |
| reading passage | 62 | $0.58 | 2.0 min |
| word story, word examples | 0 | the pilot measures it | the pilot measures it |

## What exists, and what an agent must read first

| Need | Where |
|---|---|
| Voice, humor, taboo | `generate_content/prompts/persona.md`, `prompts/cast-bible.md` |
| Rules for each kind of text | `prompts/{radical,kanji,vocab,grammar}-mnemonic.md`, `vocab-examples.md`, `grammar-pool.md`, `reading-passage.md` |
| Machine gates | `validate_mnemonics.py`, `validate_examples.py`, `check_grammar_pool.py`, `validate_readings.py`, `level_check.py`, `grammar_detect.py` |
| Review tools | `naturalness_check.py` (passages), `build_answers.py` (grammar sentences and answers), `audit_semantic.py` (English against Japanese), `audit_shipped.py` |
| Good examples to copy | the reviewed items of levels 1–10 in Studio; `docs/content/reading-passage-minna-no-nihongo-alignment.md` |
| Starter words and beginner sentences | `beginner_layer.json` |
| Cues | `review_cues.json`, checked by `wordlist/cues.py` |

Rules that the operator gave before, and that the gates do not check:

- Radical: one fused image, from the shape to the meaning. No stock scene that is only added.
- Kanji that is the radical itself: one line that says so.
- Grammar story: a character says the English sound-alike while they do the meaning; then a Japanese example.
- Example: write the dictionary form of a word that the tokenizer changes (信じる, 感じる, ご覧になる).
- Grammar pool: plain non-past for potential, passive and causative. No ください or いけない outside the point.
- Passage: about 0.57 words for each Japanese character. Aim at the middle of the band. The causative must not be in the past.

## Decisions for the operator

| # | Question | Recommendation |
|---|---|---|
| D1 | Who starts the lanes? | You start each lane with the command in the task (as before). The agent builds the tools, writes the hand tables, checks and reports. |
| D2 | How much do you read? §5.11 says that levels 1–10 are reviewed. | Read all of levels 1–3. In levels 4–10, read each item that the AI review found wrong and corrected, and 20 other items of each level. If more than 1 of the 20 is wrong, read the whole level. This changes §5.11, so it needs your yes. |
| D3 | Must all passages of levels 1–20 be new (decision 8)? | No. Keep the passages that fit, repair the ones that do not, and write the 10 that are missing. |
| D4 | The two retired passages: repair, or new passages? | Repair one sentence in each. The id and the progress of the learner stay, and `replacements.json` needs no passage entry. 祖父の鍵: 庭を見回しました → 庭を探しました. 今、出るところ: すぐ会えますよ → すぐ着きますよ. |
| D5 | A native reader? | Ask one native speaker to read the pilot (Task 6). Without this, no human has checked that the Japanese is natural. |

## Quality rubric (every review uses it)

| Code | An error is |
|---|---|
| N | a native speaker would not say it: a wrong particle, verb, counter, register, or a box that waits |
| E | the English does not say what the Japanese says |
| S | the sentence or story shows another sense than the card |
| M | the story does not lead to the meaning, or its parts do not combine (radical and kanji: the stroke shape must fit) |
| R | the reading hook gives a wrong sound, or it does not continue the meaning scene |
| L | a word or grammar point above the level that the machine did not see (kana words, names) |
| C | it contradicts another text: another name for the same radical, a cast member with another reading |

**Acceptance for a level band:** `worklist --check` shows 0 open items; the AI review has 0 open errors; the operator's sample has at most 1 error in 20.

---

## Part 1: the tools

### Task 1: One work list that sees text that no longer fits

**Files:**
- Create: `curriculum/_build/generate_content/worklist.py`
- Modify: `curriculum/_build/reports/content_marks.py` (`_kanji_marks`), `generate_content/lane_remaining.py`, `generate_content/generate_mnemonics.py` (`default_slugs`), `generate_content/generate_pool.py` (`cmd_select`, `--failing`)
- Modify: Step 1 of `docs/workflows/{radical-kanji-vocab-mnemonic,example-sentences,grammar-pool}-single-session-workflow-automation-prompt.md`
- Test: `curriculum/_build/generate_content/test_worklist.py`, `reports/test_content_marks.py`

**Interfaces:**
- Consumes: `reports.content_marks.load_data() -> Data`, `content_marks(data) -> dict` (live, not from the file)
- Produces: `worklist.open_slugs(lane: str, levels: list[int]) -> list[str]` in ladder order, with `lane` in `radical | kanji | vocab | examples | pool`; the command `python -m generate_content.worklist --levels A-B [--lane <lane>] [--check]`, where `--check` exits 1 when an item is open

An item is open in a lane when one of these is true:

| Lane | Open when |
|---|---|
| radical, kanji, vocab | the story is missing; or `review_status` is `flagged_for_rewrite`; or it has a mark of `STORY_MARKS` |
| examples | the word has no example; or a mark `regenerate-later-word`, `-retired-link` or `-starter-example`; or `flagged_for_rewrite` in `examples.json` |
| pool | `check_grammar_pool` fails, or the point has a mark `regenerate-later-word` or `-retired-link` |

- [ ] **Step 1: Write the failing tests**

```python
def test_a_new_story_that_names_each_part_loses_the_parts_mark(self):     # reports/test_content_marks.py
    d = data(parts={"language": [SPEECH, FIVE, MOUTH]})
    story = "<radical>speech</radical> <radical>five</radical> <radical>mouth</radical>"
    kanji = item("language", "語", 3, meaning_mnemonic=story)
    self.assertEqual(mark(d._replace(items={**d.items, "kanji": [kanji]}), "kanji:language"), "keep")

def test_open_items(self):                                                # generate_content/test_worklist.py
    self.assertIn("company", worklist.open_slugs("kanji", [4]))           # 社: flagged, its radical has a new name
    self.assertNotIn("cult", worklist.open_slugs("radical", [1, 2, 3]))   # 礻 is in level 4
    self.assertIn("kore", worklist.open_slugs("examples", [1]))
    self.assertEqual(len(worklist.open_slugs("pool", range(1, 61))), 57)

def test_the_lane_counts_the_same_items(self):
    for workflow, kind, lane in (("radical-kanji-vocab-mnemonic", "kanji", "kanji"), ("example-sentences", "vocab", "examples"), ("grammar-pool", None, "pool")):
        self.assertEqual(lane_remaining.COUNTERS[workflow](4, kind), len(worklist.open_slugs(lane, [4])))
```

  The last two tests read the real files, so their fixed numbers go out of date with the work. Replace `57` and the slugs with fixture data before the first lane run.

- [ ] **Step 2: Run them.** `cd curriculum/_build && .venv/bin/python -m unittest generate_content.test_worklist reports.test_content_marks.MarkTest` → FAIL: no module `worklist`, and `regenerate-parts != keep`.
- [ ] **Step 3: Implement.** In `_kanji_marks`, give `regenerate-parts` only when the story does not name every part of today (the same name match as `radical_tags_outside_parts`). Write `worklist.py`. The three selectors and `lane_remaining` call `open_slugs`. Each runbook's Step 1 prints `open_slugs(...)[:limit]`; remove the text “an item with a mnemonic is never selected again”.
- [ ] **Step 4: Run `./chain.sh` and `./tests.sh`.** Expected: all pass, and `worklist --levels 1-60` shows the counts of the baseline table.
- [ ] **Step 5: Commit** `feat(content): the lanes select text that no longer fits`.

### Task 2: The example gate obeys the level, and knows the starter cards

**Files:**
- Modify: `curriculum/_build/generate_content/example_context.py` (`vocab_context`), `validate_examples.py`, `prompts/vocab-examples.md`
- Test: `curriculum/_build/generate_content/test_examples_level.py`

**Interfaces:**
- Consumes: `wordlist.beginner.starter_example_check(text, position, starter) -> str`
- Produces: `vocab_context(slug)["later"]` holds only words of the same level; for a starter word, `ctx["starter"] = (position, [the ten words])`

- [ ] **Step 1: Write the failing tests**

```python
def test_no_word_of_the_next_level(self):
    last = max((w for w in context.load_vocab() if w["level"] == 5), key=lambda w: w["sort_order"])
    self.assertEqual({w["level"] for w in ec.vocab_context(last["slug"])["later"]}, set())
    first = min((w for w in context.load_vocab() if w["level"] == 5), key=lambda w: w["sort_order"])
    self.assertEqual({w["level"] for w in ec.vocab_context(first["slug"])["later"]}, {5})

def test_a_starter_card(self):
    draft = lambda *ja: {"example_sentences": [{"japanese": j, "english": "Yes, thank you.", "vocabulary_slugs": ["hai"]} for j in ja]}
    self.assertEqual(ve.validate_draft("vocab", "hai", draft("はい、ありがとう。")), [])            # one sentence is enough
    self.assertTrue(ve.validate_draft("vocab", "hai", draft("はい、水が欲しいです。")))
    self.assertTrue(ve.validate_draft("vocab", "hai", draft("はい、そうです。")))                  # そうです comes later
```

- [ ] **Step 2: Run them** → FAIL (words of level 6; “expected 2-4 example sentences”).
- [ ] **Step 3: Implement.** Cut the look-ahead at the end of the level. For a starter word: 1–3 sentences, at least 3 characters, and each sentence must be `ok` in `starter_example_check`. The prompt gets a starter paragraph: “Use only these words: …”.
- [ ] **Step 4: Run `./tests.sh`** → all pass.
- [ ] **Step 5: Commit** `fix(content): examples stay in their level, starter cards use only starter words`.

### Task 3: An independent review, and a record of who read a text

**Files:**
- Create: `curriculum/_build/generate_content/content_review.py`, `prompts/content-review.md`, `docs/workflows/content-review-subagent-workflow-automation-prompt.md`
- Modify: `web/server/curriculum/sidecar.ts` (lines 327–329 and 409–411: `reviewed` also writes `reviewed_by: "operator"`, each other status deletes it), `generate_content/worklist.py` (`--check` also counts items with no `ai_review`)
- Test: `curriculum/_build/generate_content/test_content_review.py`, `web/server/curriculum/grammarMnemonicStatus.test.ts`

**Interfaces:**
- Consumes: `worklist` (Task 1), the rubric of this plan (copy it into the prompt)
- Produces: `content_review webprompts --lane <lane> --levels A-B [--limit 20]`, `content_review ingest --file <reply>`, `content_review selftest`; the sidecar field `_meta.ai_review = "<model> <date>"`

The reviewer is a new session that did not write the text. The reply gives one row for each item: `ok`, or a code of the rubric with a quote and a correction. `ingest` writes `ai_review` for `ok`. For an error, it sets `flagged_for_rewrite` and keeps the finding for the next prompt of the lane. A lane that writes a new text writes a new `_meta`, so the old review goes away with the old text. `generate.py` does not copy `ai_review`, so the schema does not change.

- [ ] **Step 1: Write the failing tests:** an `ok` row writes `ai_review`; an error row gives `flagged_for_rewrite`, and the slug is in `open_slugs`; a reply that leaves an item out is rejected; after `generate_mnemonics.write_sidecar` for the same slug, `ai_review` is gone; the Studio test expects `reviewed_by: 'operator'` after `reviewed`, and no field after `draft`.
- [ ] **Step 2: Run them** → FAIL.
- [ ] **Step 3: Implement**, with the same prompt and reply form as `audit_semantic.py`.
- [ ] **Step 4: Calibrate.** `selftest` gives the reviewer 20 items: 10 correct ones, and 10 with a planted error, among them 箱が先月から待っています, 「明日も来ます」と話しました, お茶は辛いです (for a salty tea), 宿題を書きます, a false translation, a wrong counter, and a story that uses “cult” for 礻. Expected: at least 9 of 10 errors found, and at most 1 false alarm. If not, correct the prompt and run it again.
- [ ] **Step 5: Run `./tests.sh` and `npm run test:studio`, then commit** `feat(content): independent review with a record of the reader`.

---

## Part 2: the pilot, levels 1–3

### Task 4: The cards and the first ten cards

**Depends on:** the operator's yes to `2026-12-25-beginner-card-proposals.md` (all or a part of it).

**Files:** `word_list_overrides.json`, `kanji_cards.json`, `beginner_manifest.json`, `curriculum/kanji/mnemonics.json`, `scripts/meaning-answers.test.ts`, `curriculum/vocabulary/examples.json`

- [ ] **Step 1:** Do the six steps of “After the approval” in the proposal document. Expected: `./chain.sh`, `./tests.sh` and `npm test` pass, and `beginner items that differ from the reviewed words` is 0.
- [ ] **Step 2:** Show the operator these examples for the ten starter cards. They use only the ten words, in order. They are drafts of the AI:

| # | Card | Example | English |
|---|---|---|---|
| 1 | こんにちは | こんにちは。 | Hello. |
| 2 | はじめまして | こんにちは。はじめまして。 | Hello. Nice to meet you. |
| 3 | よろしく | はじめまして。よろしく。 | Nice to meet you. I look forward to getting along. |
| 4 | ありがとう | ありがとう。 | Thank you. |
| 5 | すみません | すみません。 | Excuse me. / I'm sorry. |
| 6 | はい | はい、ありがとう。 | Yes, thank you. |
| 7 | いいえ | いいえ。 | No. |
| 8 | そうです | はい、そうです。 | Yes, that's right. |
| 9 | さようなら | ありがとう。さようなら。 | Thank you. Goodbye. |
| 10 | これ | これ、ありがとう。 | Thank you for this. |

- [ ] **Step 3:** After the yes, put them in with `generate_examples ingest`, and write the missing story of そうです with the vocab lane. Expected: `starter examples with other words` is 0.
- [ ] **Step 4: Commit** `content: cards and starter examples of levels 1-3`.

### Task 5: The review cues of levels 1–3, and the five deferred pairs

**Files:** `curriculum/_build/same_spelling.json`, `review_cues.json`, `reports/content_marks.py` (`DEFERRED_PAIRS`)

The five pairs. One word of each pair is in levels 1–3, so its cue must be read by the operator before the build takes it:

| Pair | Levels | Draft cue for the first word | Draft cue for the second word |
|---|---|---|---|
| やめる / 辞める | 3 / 10 | コーヒーを【やめる】 | 会社を【辞める】 |
| かく / 書く | 19 / 2 | 頭を【かく】 | 本を【書く】 |
| いる / 要る | 2 / 8 | 人が【いる】 | お金が【要る】 |
| かえる / 帰る | 48 / 3 | 池に【かえる】がいる | 日本に【帰る】 |
| つく / 着く | 12 / 3 | 電気が【つく】 | 日本に【着く】 |

- [ ] **Step 1:** Add the five groups to `same_spelling.json`: かえる and the others as `together` groups in kana, the same form as よる and なる. The group つく exists; 着く joins it.
- [ ] **Step 2:** Run `./chain.sh quick`. Expected: it stops and asks for the cues of levels 1–3.
- [ ] **Step 3:** Write the cues. Run the chain again until `check_cue` accepts each one. A cue uses only words of its own level or lower; change a draft of the table when it does not.
- [ ] **Step 4:** Show the operator one table: the 19 cues that exist in levels 1–3 and the new ones, each with its card and its reading. Ask for a yes or a correction for each row.
- [ ] **Step 5:** For each yes, write `"by": "operator"` in `reviewed`. Expected: `deferred pairs with no prompt group` is 0, and `review cues that no human read` holds only words above level 3.
- [ ] **Step 6: Commit** `content: cues of levels 1-3, read by the operator`.

### Task 6: All other content of levels 1–3, and the pilot report

- [ ] **Step 1: Radicals** (3 open). `scripts/run-content-lane.sh --workflow radical-kanji-vocab-mnemonic --levels 1-3 --prompt "type = radical, slug-count = 5" --model opus --effort high`
- [ ] **Step 2: Kanji** (6 open, and 曜 after Task 4). The same command with `type = kanji`. Expected after both: `worklist --levels 1-3 --lane kanji --check` exits 0.
- [ ] **Step 3: Grammar** (10 points: desu, dewa-arimasen, ka-question, no-possessive, wa-topic, mashita, mashou, masu, no-nominalizer, ya-among). First correct the word link of `ka-question` that is above its level, in `n5_grammar.py` (`grammar_links_above_level`). Then:

```bash
scripts/run-content-lane.sh --workflow grammar-pool --levels 1-3 --model opus --effort high
scripts/run-content-lane.sh --workflow build-answers --levels 1-3 --model opus --effort high
```

  Expected: `check_grammar_pool --level 1`, `2` and `3` show 0 failing points. The grammar stories of these levels must also name only words of their level.
- [ ] **Step 4: Words.** Stories, then examples. The kanji must be ready first; `webprompts` stops with “no `meaning_mnemonic` yet” when they are not.

```bash
scripts/run-content-lane.sh --workflow radical-kanji-vocab-mnemonic --levels 1-3 --prompt "type = vocab, slug-count = 5" --model opus --effort high
scripts/run-content-lane.sh --workflow example-sentences --levels 1-3 --prompt "slug-count = 10" --model opus --effort high
```

- [ ] **Step 5: Three counting tables and one reading note** (the marks `needs-counting-table` and `regenerate-later-pointer`). Write each changed reading of `counters.json` in the `description` of the counter (いっぷん, さんぷん, …). The note of 出かける points to 出る (level 7): write it without that word.
- [ ] **Step 6: Radical art.** Two radicals of levels 1–3 have no picture. Use `docs/workflows/radical-art-web-chat-workflow-automation-prompt.md`. Look at the picture of each radical with a new name (勿 ⺦ 是 复 枼 彡 㓁 戉 矛 疋, any level); 礻 is checked and stays. Mark a picture that does not fit: `python3 curriculum/_build/regenerate.py mark radicals visual_mnemonic_url <slug>`.
- [ ] **Step 7: Independent review.** `content_review webprompts --lane <lane> --levels 1-3` for each lane, in new sessions. Repair, and review again, until no error is open.
- [ ] **Step 8: The operator reads all of levels 1–3** in Studio (Levels page), and a native speaker reads the Japanese (D5).
- [ ] **Step 9: Pilot report** in `docs/superpowers/specs/2026-12-<day>-content-pilot-report.md`: items written, first-pass rate of each gate, errors by rubric code, errors that the operator found and the AI review did not, price and time for each item, and the forecast for levels 4–20.

**Stop here.** Go on only when all of this is true, and the operator says yes:

- `worklist --levels 1-3 --check` exits 0, and each text has a review.
- The operator found at most 5% of the items wrong, and no error of the same kind more than 3 times. If not, correct the prompt first and repeat with 20 items.
- The forecast of the price for levels 4–20 is accepted.

---

## Part 3: levels 4–10

### Task 7: All other grammar points (47)

They come first, because `generate.py` and the CI job fail until the last of the 40 pools passes.

| Levels | Points whose pool fails | Points that pass, but use a later or a retired word |
|---|---|---|
| 4–10 | — | mada-teinai |
| 11–20 | kamoshirenai, tame-ni, nara, potential, souda-looks, causative, causative-passive, passive, youni, youninaru, tearu, teiru-result, youda, teiku-tekuru, temo, teoku, teshimau, tsumori, aida, koto-ni-naru, koto-ni-suru, nikui-yasui, tame | ba, tara, younaru, rashii, baai, node-vs-kara, igai, soredemo |
| 21–25 | uchi-ni, kawari-ni-formal, tsutsu-aru, ippou-de, nikanshite, tteba, kke2, hantai-ni, koso, sae, ue-de, saichuu-ni, oyobi, ni-taishite | nomi |

With the three failing points of levels 1–3 (ka-question, wa-topic, no-nominalizer) these are the 40 failures, 14 of them above level 20, and the 57 marked points.

- [ ] **Step 1:** Correct the word links of `koso` and `ni-taishite` that are above their level (`grammar_links_above_level`).
- [ ] **Step 2:** Run `grammar-pool`, then `build-answers`, with `--levels 4-25`, as in Task 6 Step 3. (Measured: $0.43 and 3.7 minutes for each point.)
- [ ] **Step 3:** Write the seven grammar stories whose Japanese example is above the level: nagara, passive, teiru-result, teoku, nikui-yasui, kagirazu, nikanshite (`--type grammar`).
- [ ] **Step 4:** `./chain.sh`. Expected: `generate.py` exits 0; `grammar points whose sentences fail the pool check` 0; `grammar sentences of levels 1-20 above their level` 0; no `grammar:` row in `references that wait in the draft`.
- [ ] **Step 5:** `npm test`. Expected: pass. The answer test rejects an accepted meaning with a “/”, a “?” or dots at its edge.
- [ ] **Step 6:** In `chain.sh`, remove the lines that let a failing `generate.py` through. Independent review of all 57 points. Commit.

### Task 8: Radicals, kanji and words of levels 4–10

Open: 7 radicals, 41 kanji (with 社 and 祖), 522 words with no text, the story of ええ, 365 words whose examples do not fit, 12 counting tables, 5 reading notes.

- [ ] **Step 1:** Radicals, their art, then kanji, then word stories, then examples: the commands of Task 6 with `--levels 4-10`. Do one level at a time, and review it before the next one starts.
- [ ] **Step 2:** The counting tables and the reading notes, by hand (Task 6 Step 5).
- [ ] **Step 3:** Independent review, and the operator's sample (D2).
- [ ] **Step 4:** Consistency check: `.venv/bin/python -m generate_content.audit_shipped --levels 1-10`. Expected: no ERROR.

### Task 9: The cues of levels 4–10

- [ ] **Step 1:** Write the 76 cues that are missing (the table “Words that still need a cue” in Studio → Word list), one level at a time. `check_cue` must accept each one.
- [ ] **Step 2:** The operator reads them together with the 7 that exist. Record each yes with `"by": "operator"`. The release check asks for a human reading of **every** cue.

### Task 10: Passages of levels 2–10

**Files:** `curriculum/_build/readings.py`, `generate_content/reading_seeds.py`, `curriculum/_build/levels.json`

- [ ] **Step 1: Level 10 has no passage.** Add three seeds for level 10 to `reading_seeds.py`. A passage gets the level of its hardest word or point, so give each seed one required point of level 10. If a finished passage still lands on another level, pin it in `levels.json` (`"passage:<slug>": 10`).
- [ ] **Step 2:** `scripts/run-content-lane.sh --workflow reading-passages --levels 10-10 --model opus --effort high`. The lane includes the naturalness review.
- [ ] **Step 3: Repair, by hand, in `readings.py`:** the summary and question 1 of `tabemasen-ka` (に, level 2) and question 2 of `kamera-no-mise` (に行く, level 5); the undeclared words はい in `konbini-kara-denwa` and 私 in `kamera-no-mise`.
- [ ] **Step 4:** `./chain.sh`, then `npm run compile-curriculum -- --update-registry` with `COMPILE_OUTPUT_PATH=/tmp/cdb/curriculum.db`. Commit the new ids. Expected: `levels with no test passage` 0; no passage problem below level 11.

**Milestone: levels 1–10**

| Check | Must be |
|---|---|
| `worklist --levels 1-10 --check` | exit 0 |
| radicals, kanji, words, points with all their text | 239, 280, 1,175, 64 |
| passages for each level 2–10 | 3 or more |
| cues of levels 1–10 that the operator read | all |
| AI review: items with a review of their text of now / open errors | 100% / 0 |
| operator's sample | at most 1 error in 20, for each level |
| `generate.py`, `./tests.sh`, `npm test`, `validate-schema`, temporary compile | all pass |

---

## Part 4: levels 11–20, and the rest

### Task 11: Levels 11–20

- [ ] **Step 1:** Radicals (16 open), their art (11), kanji (116 open, with 祈 祝 福), one level at a time. Then the examples that do not fit (152), 2 counting tables and 8 reading notes.
- [ ] **Step 2:** The stories and examples of the 1,108 words with no text. §5.11 allows a release without them (“coming soon” on the card), so they are the last step of this task, and they may continue after the release.
- [ ] **Step 3:** The 72 cues, read by the operator. These are needed for a release, because two words with the same spelling cannot be reviewed without them.
- [ ] **Step 4: Seven passages:** two for level 11, one each for 12, 13 and 14, two for 18 (new seeds, as in Task 10).
- [ ] **Step 5: The two retired passages** (D4), and the repairs: `kagi-ga-kakete-aru` (うちに), `kado-no-ie-no-yuumeijin` (嬉しい), `atarashii-sensei-tte` (うわさ), `hanabi-ga-mienai` (上で), and the undeclared words of 13 passages (the list is in the release check). Expected: each passage check is 0, and no `passage:` row waits in the draft.
- [ ] **Step 6:** The word examples that link a retired word (20). They have the mark `regenerate-retired-link`, so the example lane takes them. Expected: `references that wait in the draft` 0.
- [ ] **Step 7:** Independent review, then the operator's sample as in D2.

**Milestone: levels 11–20.** The table of levels 1–10, for 143 radicals, 300 kanji, 63 points, 3 passages for each level, and 1,500 words (or the 392 words that have text now, when Step 2 waits). `content_marks.py --release --db /tmp/cdb/curriculum.db` then shows only: the cues of levels 21–60, `beginner words that nobody approved` (the release approval), and sentences of levels 21–60.

### Task 12: Levels 21–60, the strategy

Open: 290 radicals, 1,403 kanji, 6,315 words with no text, 21 example sets, 120 cues to write and 3 to read.

- [ ] **Step 1: Before a release:** the 21 example sets that use a later or retired word, and the 123 cues. After this, `content_marks.py --release` fails only on the release approval.
- [ ] **Step 2: Four batches after the release:** 21–30, 31–40, 41–50, 51–60. In each batch: radicals and art, kanji, word examples, word stories, review, sample. Examples come before stories here, because a word of these levels is mostly the sum of its kanji.
- [ ] **Step 3: A batch starts only** when the batch before has its milestone, and a learner can reach it. The fastest pace of the simulation is at level 15 after one year, so there is time. Each batch goes out as a signed content release (`docs/curriculum-releases.md`), which only the operator makes.
- [ ] **Step 4:** Take the price and the error rate of levels 11–20 for the forecast. Ask the operator before each batch.

N3–N1 grammar and their passages are a separate project.

---

## Final check and the handoff to Part B

```bash
cd curriculum/_build && ./chain.sh && ./tests.sh
cd ../.. && npm test && npm run test:studio && npm run validate-schema && npm run check-contrast
COMPILE_OUTPUT_PATH=/tmp/cdb/curriculum.db npm run compile-curriculum
curriculum/_build/.venv/bin/python curriculum/_build/reports/content_marks.py --release --db /tmp/cdb/curriculum.db
git diff --stat main -- mobile/     # must show nothing from this plan
```

Part B is `docs/superpowers/plans/2026-12-14-word-list-app-migration.md`. It does not need to wait for all content. It gets from this plan:

| Part B needs | From | Ready after |
|---|---|---|
| The upgrade fixture (its Task 11, Step 0) | `curriculum/_build/baseline/s2-baseline.json` | now; it can start first |
| Schema 3 columns: cue, register, prompt group, shared answers, starter order | the generated `items.json` files | now |
| The merged words (60) | `curriculum/replacements.json`, `items` | now |
| Replaced passages | `curriculum/replacements.json`, `passages`: empty with D4 (repair); else `"passage:<old>": "passage:<new>"` | Task 11 |
| Cues for its review cards (its Task 10) | `review_cues.json`, with the five pairs | Task 5 for levels 1–3, Task 12 Step 1 for all |
| Starter lessons (its Task 6a) | the ten starter cards | Task 4 |
| The new bundled database | the temporary compile, copied by Part B with schema 3 | the milestone of levels 11–20 |
| The release approval | the operator | last |

Ideas for the app that Part B can decide (design §37.1): ignore a first “to”, “the” or “a” in an answer, and read ’ as '.

**When a task is done:** update its boxes here, the row in `docs/working-history.md`, and nothing else. The live counts are in `reports/content-marks.json`; do not copy them.

# Curriculum Content Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Status:** approved on 25 December 2026. Tasks 1–3 (the tools) and Task 4 Step 1 (the 16 cards) are done. No content is written yet. Next: the operator starts level 1 (Task 6A), then the **level 1 quality checkpoint**.

**Goal:** Give the final skeleton (9,133 words, 2,050 kanji, 701 radicals, 161 grammar points) correct, natural and readable content: first level 1, then a quality checkpoint, then levels 2–3 (the pilot), then 4–10, 11–20, and the rest in batches.

**Architecture:** The content lanes exist (`docs/workflows/README.md`): a new Claude session writes a small batch, a machine gate checks each item, and the session commits. Tasks 1–3 added what was missing: one work list that also sees a text that no longer fits, an example gate that obeys the level, and a record of who read which text. Now the work is lane runs, an independent review, and the operator's read.

**Tech Stack:** Python 3 (`curriculum/_build/.venv`), the lanes in `curriculum/_build/generate_content/`, `scripts/run-content-lane.sh`, Curriculum Studio (`npm run studio`), jest and TypeScript for the compile and the answer test.

**Spec:** `docs/superpowers/specs/2026-12-12-curriculum-word-list-restructure-design.md` (§5.7 marks, §5.11 release gate, §27–§37). Decisions: `docs/superpowers/specs/2026-12-24-curriculum-decision-ledger.md`. Cards of levels 1–3: `docs/superpowers/specs/2026-12-25-beginner-card-proposals.md`.

## Global Constraints

- The words, levels, order, ids and slugs do not change. Ids come only from `curriculum/id-registry.json`. A slug never changes when a name changes (礻 stays `cult`).
- Levels 1–3 are approved by exact text (`beginner_manifest.json`). An agent never writes an approval. `approvals.release` stays `null` until the operator gives it.
- No session sets `review_status: reviewed`. Only the operator does, in Studio. AI review is never called a human review. `review_records.json` holds both, apart.
- The operator reads every text of levels 1–10 (D2).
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
5. A word story is written before the story of its kanji. Expected: the lane stops and names the kanji. (Task 1)

## Baseline (25 December 2026, before Tasks 1–3, metadata version 78)

Reproduce it (about 3 minutes for the build, 30 seconds for the counts), from `curriculum/_build`:

```bash
./chain.sh                                  # the whole build and the reports
./tests.sh                                  # 685 Python tests, all pass
.venv/bin/python -m generate_content.worklist --levels 1-3 --quiet   # what is open now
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
- `reports/content_marks.py --release --db /tmp/cdb/curriculum.db`: 16 of 27 checks fail. All 16 are content or approvals. (Without `--db` it is 17, because the bundled database is the old one.)
- The sentence pools of 40 grammar points fail. `_build/known_pool_failures.json` names each failing sentence and rule. `generate.py` accepts exactly these and exits 0; a new failure still exits 1. The list only gets shorter.

**What is open after Tasks 1–3** (the live list; the command above prints it). The new grammar check of the examples and the cards of Task 4 added items:

| Open items | 1 | 1–3 | 4–10 | 11–20 | 21–60 |
|---|---:|---:|---:|---:|---:|
| Radical stories | 1 | 3 | 7 | 16 | 290 |
| Kanji stories | 3 | 9 | 42 | 119 | 1,411 |
| Grammar stories | 0 | 0 | 0 | 5 | 2 |
| Grammar sentence pools | 5 | 10 | 1 | 31 | 15 |
| Word stories | 3 | 45 | 526 | 1,109 | 6,315 |
| Word example sets | 45 | 199 | 893 | 1,274 | 6,336 |
| Counting tables and reading notes (by hand) | 0 | 4 | 17 | 10 | 0 |
| Passages to repair | 0 | 1 | 2 | 16 | — |
| Texts that fit, and that no one read (no AI, no human) | 6 | 40 | 180 | 318 | 110 |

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

## Decisions of the operator (25 December 2026)

| # | Decision |
|---|---|
| Cards | The 16 proposed cards are approved for the content phase. Words, order, levels, slugs and ids stay. The release approval is still open. |
| D1 | The operator starts each content run, with the commands of the tasks. The agent checks, writes the hand tables and reports. |
| D2 | **The operator reads every text of levels 1–10** (§5.11 stays as it is). After the pilot, the operator can decide again. |
| D3 | Keep the passages that fit, repair the ones that do not, and write the 10 that are missing. |
| D4 | Repair the two retired passages. Their ids stay. The words were checked against the new levels, see below. |
| D5 | A native speaker should read the pilot. Drafting can start before that. |

**D4, checked with the validators:**

| Passage | Change | Result |
|---|---|---|
| 祖父の鍵 (`sofu-no-kagi`) | 庭を見回しました → 庭を**見て回りました** (見る is level 2, 回る is level 8) | It fits level 16, not 15, because 場所 is level 16 now. 探しました would move it to level 17, so it is not used. The declared words also need a correction (何も, ない, その時, よう). |
| 今、出るところ (`ima-deru-tokoro`) | すぐ会えますよ → すぐ**着きますよ** (着く is level 3) | It fits level 17, because of 〜と and ところ. The declared words need では and そう, and the point `potential` goes. |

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

**Acceptance for a level band:** `worklist --levels A-B --check` exits 0 (no open item, no open error of the AI review, and a review for each text of now). For levels 1–10 also `--human` (the operator read each text). For levels 11 and up, the operator decides after the pilot how much to read.

---

## Part 1: the tools (done, 25 December 2026)

### Task 1: One work list that sees text that no longer fits

- [x] `generate_content/worklist.py`: `open_slugs(lane, levels)` for `radical | kanji | grammar | vocab | examples | pool | note | lesson | passage`. It reads the content files of now, not `items.json`, so a run that stopped before `generate.py` is counted correctly.
- [x] An item is open when it has no text, when its text does not fit the card, the parts, the words or the grammar of its level, when the operator flagged it, or when the AI review found an error. It is closed as soon as the content file holds a text that fits.
- [x] The three lanes, `lane_remaining.py` and Step 1 of each runbook use this list. A failed item is selected again; a finished item is not.
- [x] A rewrite prompt shows the text of today and what is wrong with it. `webprompts` stops and names the parts whose story is still open.
- [x] `content_marks.py`: a new story that names each part loses its mark. New marks: a story that uses a name that the card rejects, and an example with grammar above its level (also a release check).

### Task 2: The example gate obeys the level, and knows the starter cards

- [x] The prompt offers words and grammar of the same level or lower only. The gate rejects every other word and grammar point.
- [x] A set that is partly good keeps its good sentences at their place. The prompt asks only for the missing ones, and shows the ones that leave with the reason.
- [x] Starter cards: 1–3 sentences, only the starter words up to this card, 3 characters or more. All ten examples of Task 4 pass the gate, also “No.”.

### Task 3: An independent review, and a record of who read a text

- [x] `review_records.json` holds one record for each text, with a fingerprint of the text that was read. A record counts only while the text is the same. So a change through **any** path ends the review: a lane, Studio, an editor, a script.
- [x] Only the review control in Studio writes a human record. Only `content_review ingest` writes an AI record. `generate.py` ships “reviewed” only with a human record of the text of now.
- [x] The 3,436 texts that the operator reviewed before today have a record (`"on": "before 2026-12-25"`).
- [x] `content_review.py`, `prompts/content-review.md` and the lane `content-review` (a new session for each 20 texts). An error opens the item, and the next prompt shows the quote and the correction.
- [x] Each text has its own control in Studio: a flag of the example sentences does not touch the story, and a sentence pool can be flagged. The fingerprint of a lesson includes its caution notes.
- [x] Calibration: `content_review selftest`, 20 texts with 10 planted errors. Result with Opus on high effort: 10 of 10 found, 0 false alarms, $0.24.

**After the independent code review of 25 December** (1 critical and 7 important findings, all corrected, each with a test):

- The gate of every lane refuses the present text of an open item. Before, the pool lane took 17 of its 57 open points unchanged, and the runner could pay for them without end. The runner also stops when a session does not make the number of open items smaller.
- The example gate refuses a word above the level also when the reply leaves out its slug.
- A flagged text, or a text with an error of the review, cannot come back unchanged.
- A story continues the story of its part from the content file of now, not from `items.json`.

**Rulings that differ from the first plan:**

| Ruling | Why |
|---|---|
| One file with fingerprints, not `_meta.ai_review` in each content file | Passages, lessons and sentence pools have no place for `_meta`, and an edit by hand would keep the old mark |
| The review is a single-session lane, not a subagent runbook | The runner exists, and each session is new |
| `generate.py` accepts the 40 known pool failures by sentence and rule | The lanes run `generate.py` at the end of each session; a new failure must still stop them |
| A new story lands on the **first** meaning of its card; a stored one on any word of the card | 私 is “I / private”, and its old story leads only to “private”. The rule for stored stories would mark many good ones |
| A sentence that stays may use every word of its level; a new one only the words up to 50 places after its item | A good reviewed sentence should not leave because of its place inside the level |

---

## Part 2: the pilot, level 1, then the checkpoint, then levels 2–3

### Task 4: The cards and the first ten cards

- [x] **Step 1:** The 16 cards are in the build (`word_list_overrides.json`, `kanji_cards.json`), with the approval in `beginner_manifest.json`. The stories were checked against the new cards. These do not fit and are open now: the kanji 私 (only “private”), 君 (only “mister”) and 曜 (“weekday”, now a rejected answer); the words 私 and 君; the seven days of the week (they call 曜 “weekday”).
- [ ] **Step 2:** Put these examples in with `generate_examples ingest` (they pass the gate). They are drafts of the AI, and the operator reads them at the checkpoint:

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

### Task 6A: Level 1

Open: 1 radical, 3 kanji, 5 sentence pools, 3 word stories, 45 example sets, 1 radical picture, 5 cues to read. No passage is at level 1. Finish one step before the next one: a story continues the stories of its parts.

- [ ] **Step 1: Radical** ⺍. `scripts/run-content-lane.sh --workflow radical-kanji-vocab-mnemonic --levels 1 --type radical --prompt "slug-count = 5" --model opus --effort high`
- [ ] **Step 2: Kanji** 私 学 語. The same command with `--type kanji`.
- [ ] **Step 3: Grammar pools** です, か, は, の, ではありません. First correct the word link of `ka-question` that is above its level, in `n5_grammar.py` (`grammar_links_above_level`). Then:

```bash
scripts/run-content-lane.sh --workflow grammar-pool --levels 1 --model opus --effort high
scripts/run-content-lane.sh --workflow build-answers --levels 1 --model opus --effort high
```

- [ ] **Step 4: Word stories** そうです, ください, 私. The command of Step 1 with `--type vocab`.
- [ ] **Step 5: Examples.** First the ten starter examples (Task 4 Step 2), then the other 35 words:
  `scripts/run-content-lane.sh --workflow example-sentences --levels 1 --prompt "slug-count = 9" --model opus --effort high`
- [ ] **Step 6: The picture** of ⺍: `docs/workflows/radical-art-web-chat-workflow-automation-prompt.md`.
- [ ] **Step 7: Independent review**, then repair with the same lanes, until nothing is open:
  `scripts/run-content-lane.sh --workflow content-review --levels 1 --model opus --effort high`

### The level 1 quality checkpoint

**Stop after level 1.** Levels 2–3 start only when all of this is true:

| # | Check | How |
|---|---|---|
| 1 | Nothing is open, and the AI review read each text | `worklist --levels 1 --check` exits 0 |
| 2 | The operator read every text of level 1 in Studio, in the order of the lessons | `worklist --levels 1 --check --human` exits 0 |
| 3 | The first ten cards work as a first lesson | The operator reads the ten cards and their examples in order |
| 4 | The sentences are not all the same | Level 1 has only です, か, は, の and ではありません. Count the sentence frames. If more than one third of the 35 other words have the same frame, decide first: fewer sentences for each word, or other sentences |
| 5 | The error rate is low | The operator found at most 5% of the new texts wrong, and no error of the same kind more than 2 times. If not: correct the prompt, write the wrong texts again, and read them again |
| 6 | The AI review is reliable | Each error that the operator found and the AI review did not is in the report. If the same kind is missed 2 times, add it to `prompts/content-review.md` and to `review_calibration.json`, and run `selftest` again |
| 7 | The voice is right | The stories follow the persona, the cast and the mnemonic style; no scene comes back in two items of the level |
| 8 | The price and the time are known | Price and time for each item, from `.content-runs/`, with a forecast for levels 2–3 |

The agent writes the result in `docs/superpowers/specs/2026-12-<day>-level-1-checkpoint.md`. The operator writes the yes. A native speaker can read level 1 at this point (D5); this is recommended, not required.

### Task 6B: Levels 2–3, and the pilot report

- [ ] **Step 1: Radicals** (2 open), then **kanji** (6 open), then **word stories** (42 open): the commands of Task 6A with `--levels 2-3`.
- [ ] **Step 2: Grammar pools** (5 points): mashita, mashou, masu, no-nominalizer, ya-among.
- [ ] **Step 3: Examples** (154 words), with `slug-count = 10`.
- [ ] **Step 4: By hand:** the three counting tables (分, 時, 時間) and the reading note of 出かける, which points to 出る (level 7).
- [ ] **Step 5: Passages.** All known defects of the 6 passages of levels 2–3 are in 食べませんか (`tabemasen-ka`, level 2): the Japanese summary and question 1 use に (`ni-direction`, level 3). Correct both in `readings.py`. Then the AI review and the operator read all 6 passages, because no one has a record for them.
- [ ] **Step 6: Radical art.** ⺷ has no picture. Look also at the picture of each radical with a new name (勿 ⺦ 是 复 枼 彡 㓁 戉 矛 疋, any level); 礻 is checked and stays. Mark a picture that does not fit: `python3 curriculum/_build/regenerate.py mark radicals visual_mnemonic_url <slug>`.
- [ ] **Step 7: Independent review**, repair, and review again, until nothing is open.
- [ ] **Step 8: The operator reads all of levels 2–3** in Studio. A native speaker reads the Japanese of levels 1–3 (D5).
- [ ] **Step 9: Pilot report** in `docs/superpowers/specs/2026-12-<day>-content-pilot-report.md`: items written, first-pass rate of each gate, errors by rubric code, errors that the operator found and the AI review did not, price and time for each item, and the forecast for levels 4–20.

**Stop here.** Go on only when `worklist --levels 1-3 --check --human` exits 0, the checks 4–8 of the checkpoint are true for levels 2–3, the forecast is accepted, and the operator says yes. At this point the operator can also decide D2 again.

---

## Part 3: levels 4–10

### Task 7: All other grammar points (47)

They come first, because every later text can quote these points, and 37 of the 40 known pool failures are here.

| Levels | Points whose pool fails | Points that pass, but use a later or a retired word |
|---|---|---|
| 4–10 | — | mada-teinai |
| 11–20 | kamoshirenai, tame-ni, nara, potential, souda-looks, causative, causative-passive, passive, youni, youninaru, tearu, teiru-result, youda, teiku-tekuru, temo, teoku, teshimau, tsumori, aida, koto-ni-naru, koto-ni-suru, nikui-yasui, tame | ba, tara, younaru, rashii, baai, node-vs-kara, igai, soredemo |
| 21–25 | uchi-ni, kawari-ni-formal, tsutsu-aru, ippou-de, nikanshite, tteba, kke2, hantai-ni, koso, sae, ue-de, saichuu-ni, oyobi, ni-taishite | nomi |

With the three failing points of levels 1–3 (ka-question, wa-topic, no-nominalizer) these are the 40 failures, 14 of them above level 20, and the 57 marked points.

- [ ] **Step 1:** Correct the word links of `koso` and `ni-taishite` that are above their level (`grammar_links_above_level`).
- [ ] **Step 2:** Run `grammar-pool`, then `build-answers`, with `--levels 4-25`, as in Task 6A Step 3. (Measured: $0.43 and 3.7 minutes for each point.)
- [ ] **Step 3:** Write the seven grammar stories whose Japanese example is above the level: nagara, passive, teiru-result, teoku, nikui-yasui, kagirazu, nikanshite (`--type grammar`).
- [ ] **Step 4:** `./chain.sh`. Expected: `generate.py` prints no known failure; `grammar points whose sentences fail the pool check` 0; `grammar sentences of levels 1-20 above their level` 0; no `grammar:` row in `references that wait in the draft`.
- [ ] **Step 5:** `npm test`. Expected: pass. The answer test rejects an accepted meaning with a “/”, a “?” or dots at its edge.
- [ ] **Step 6:** `known_pool_failures.json` is empty now. Remove the file and `KNOWN_POOL_FAILURES` in `generate.py`. Independent review of all points. Commit.

### Task 8: Radicals, kanji and words of levels 4–10

Open: 7 radicals, 42 kanji (with 社 and 祖), 526 word stories, 893 example sets (522 words have none), 12 counting tables, 5 reading notes. The live list is `worklist --levels 4-10`.

- [ ] **Step 1:** Radicals, their art, then kanji, then word stories, then examples: the commands of Task 6A with `--levels 4-10`. Do one level at a time, and review it before the next one starts.
- [ ] **Step 2:** The counting tables and the reading notes, by hand (Task 6B Step 4).
- [ ] **Step 3:** Independent review, and the operator reads every text (D2).
- [ ] **Step 4:** Consistency check: `.venv/bin/python -m generate_content.audit_shipped --levels 1-10`. Expected: no ERROR.

### Task 9: The cues of levels 4–10

- [ ] **Step 1:** Write the 76 cues that are missing (the table “Words that still need a cue” in Studio → Word list), one level at a time. `check_cue` must accept each one.
- [ ] **Step 2:** The operator reads them together with the 7 that exist. Record each yes with `"by": "operator"`. The release check asks for a human reading of **every** cue.

### Task 10: Passages of levels 2–10

**Files:** `curriculum/_build/readings.py`, `generate_content/reading_seeds.py`, `curriculum/_build/levels.json`

- [ ] **Step 1: Level 10 has no passage.** Add three seeds for level 10 to `reading_seeds.py`. A passage gets the level of its hardest word or point, so give each seed one required point of level 10. If a finished passage still lands on another level, pin it in `levels.json` (`"passage:<slug>": 10`).
- [ ] **Step 2:** `scripts/run-content-lane.sh --workflow reading-passages --levels 10-10 --model opus --effort high`. The lane includes the naturalness review.
- [ ] **Step 3: Repair, by hand, in `readings.py`:** question 2 of `kamera-no-mise` (に行く, above level 5); the undeclared words はい in `konbini-kara-denwa` and 私 in `kamera-no-mise`. (`tabemasen-ka` is in the pilot, Task 6B.)
- [ ] **Step 4:** `./chain.sh`, then `npm run compile-curriculum -- --update-registry` with `COMPILE_OUTPUT_PATH=/tmp/cdb/curriculum.db`. Commit the new ids. Expected: `levels with no test passage` 0; no passage problem below level 11.

**Milestone: levels 1–10**

| Check | Must be |
|---|---|
| `worklist --levels 1-10 --check --human` (no open item, and the operator read each text) | exit 0 |
| radicals, kanji, words, points with all their text | 239, 280, 1,175, 64 |
| passages for each level 2–10 | 3 or more |
| cues of levels 1–10 that the operator read | all |
| AI review: items with a review of their text of now / open errors | 100% / 0 |
| `generate.py`, `./tests.sh`, `npm test`, `validate-schema`, temporary compile | all pass |

---

## Part 4: levels 11–20, and the rest

### Task 11: Levels 11–20

- [ ] **Step 1:** Radicals (16 open), their art (11), kanji (116 open, with 祈 祝 福), one level at a time. Then the examples that do not fit (152), 2 counting tables and 8 reading notes.
- [ ] **Step 2:** The stories and examples of the 1,108 words with no text. §5.11 allows a release without them (“coming soon” on the card), so they are the last step of this task, and they may continue after the release.
- [ ] **Step 3:** The 72 cues, read by the operator. These are needed for a release, because two words with the same spelling cannot be reviewed without them.
- [ ] **Step 4: Seven passages:** two for level 11, one each for 12, 13 and 14, two for 18 (new seeds, as in Task 10).
- [ ] **Step 5: The two retired passages** (D4, with the checked sentences), and the repairs: `kagi-ga-kakete-aru` (うちに), `kado-no-ie-no-yuumeijin` (嬉しい), `atarashii-sensei-tte` (うわさ), `hanabi-ga-mienai` (上で), and the undeclared words of 13 passages (the list is in the release check). Expected: each passage check is 0, and no `passage:` row waits in the draft.
- [ ] **Step 6:** The word examples that link a retired word (20). They have the mark `regenerate-retired-link`, so the example lane takes them. Expected: `references that wait in the draft` 0.
- [ ] **Step 7:** Independent review, then the operator reads what D2 says after the pilot.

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

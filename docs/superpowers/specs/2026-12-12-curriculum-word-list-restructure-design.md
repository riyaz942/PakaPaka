# Curriculum word-list restructure — design

Design date: **2026-12-12**. Revision 3: **2026-12-14**. Revision 4 (third review): **2026-12-14**.
Revision 5 (fourth review): **2026-12-14**. Revision 6 (fifth review): **2026-12-15**.
Revision 7 (sixth review): **2026-12-15**. Revision 8 (seventh review): **2026-12-15**.
Revision 9 (eighth review): **2026-12-15**. Revision 10 (ninth review): **2026-12-15**.
Revision 11 (focused review): **2026-12-16**. Revision 12 (migration safety): **2026-12-22**.
Revision 13 (simpler and earlier basics): **2026-12-23**. Revision 14 (radical shapes): **2026-12-23**.
Revision 15 (basic words first inside a level): **2026-12-23**.
Revision 16 (each radical has its own name): **2026-12-23**.
Revision 17 (the operator's review of the build): **2026-12-24**.
Revision 18 (the final skeleton, §31–§36): **2026-12-24**.
Revision 19 (answers against the app, 礻, who reviewed what, §37): **2026-12-25**.

**Who reviewed what.** The operator is the only human who read parts of this work. In this document “read by hand”, “reviewed by hand”, “read by
eye” and “independent reviewers” mean **AI review** (Claude), unless the text names the operator. No native speaker has read the list. The
approvals of the operator are listed in §37.3. Everything else is AI review.

**24 December 2026 · Review of the build (§27).** Shopping B is approved for the content phase, not for a release. The four open
spellings are decided. N5 and N4 are decided (§28–§30), and four gaps in the checks are closed (§29). **Where §27–§30 differ from an earlier
section, §27–§30 apply.**

**23 December 2026 · Radical shapes (§24).** Each part on a kanji card now looks like the shape in the
kanji. 91 kanji get corrected parts, with 5 new radicals. The build stops on a shape that nobody has
read. The words, the levels of words and kanji, and the manifests of levels 1–3 do not change.

**23 December 2026 · Three changes (§23).** The operator asked for them after an outside look at the
plan. (1) Basic N5 words come earlier, all by level 22. (2) Names, fragments and slurs from the film
subtitles leave the list. (3) A one-time copy replaces the migration rule of §22. Levels 1–3 and
their manifests do not change. **Where §23 differs from an earlier section, §23 applies.**

**22 December 2026 · Migration rule (§22, replaced by §23.3).** Revision 12 replaced the migration rule in §20.1 and the
amendment in §21.3. It changes no word, level, cue, dialogue or JLPT decision. The operator approved
decisions 60–63 (§22.8) as recommended on 22 December 2026. Implementation is not approved.

**19 December 2026 · Current decision (§21).** The operator chose **Shopping B** for the preview
(decision 57). Open `.workbench/level-preview/preview.html` to read the words in teaching order.
The unchanged `rampB` list is available for comparison. The migration fix remains a proposal.
The exact list, cues, content regeneration and release still await approval. The build (Part A) started on 23 December 2026.
Earlier references to an unselected candidate describe the review on that date.

**19 December 2026 · Radical correction (§5.5).** The preview now retains 气 in 気 and 汽.
It has 701 radicals and 143 retirements. These figures supersede the earlier radical counts.
The earlier timing and workload simulations used the previous prerequisites. The focused
Steady comparison in §5.5 was repeated with the corrected prerequisites.

Status: **approved for implementation planning** (operator, 2026-12-14). Revisions 6–12 are design and
preview refinements only. **Part A (the build) is approved to start** (operator, 23 December 2026), after
the operator accepted the word order of the preview. The approval does not cover content regeneration, a
push or a release. Every new rule in revisions 6–12 stays a proposal that the operator reviews in Studio, except
where a decision is recorded as made (57 in §21; 63 in §22.8; 64–66 in §23.5; 67–68 in §24.5; 69 in §25; 70–71 in §26). Content regeneration
starts only after the operator approves the final preview in Studio.

**Figures.** Where a section shows numbers, the revision 8 figures are the current ones (§17 holds
them all, and says which revision 7 figures were wrong), except where §18 (revision 9) replaces them:
JLPT credit (§18.2), the shopping comparison (§18.3), the manifest order and cues (§18.4) and the
migration rule (§18.1); and except where §19 (revision 10) replaces those: the migration rule (§19.2),
N1 credit and the 90% levels (§19.3), the level-2 test passages (§19.4), the cue and manifest
approvals (§19.5, §19.6). **§20 (revision 11) supersedes §19 where they differ.
§23 (revision 13) supersedes them all for the list, the kanji order and the migration rule.**
The selection baseline was 2,133 N1 credits; since revision 13 it is 2,158. The two proposal counts (now 2,195 and 2,192) do not drive selection.
The word lists did not change in revisions 9–12. Revision 13 changed them from level 4 on. A figure marked "revision 7", "revision 6"
or "historical" is kept only for the record: revision 7's JLPT matcher credited wrong senses
(§17.2), its catch-up runs stopped early and its catch-up lessons broke the heavy cap (§17.1); the
revision 6 engine had an error (§16.1).

This design changes how the curriculum picks its words. The word list then decides the kanji, the
radicals and the level order. It builds on the [level ladder design](2026-11-18-level-ladder-design.md).
The ladder rules stay, except where this document changes them. The WaniKani comparison that
started this work is local only: `.workbench/wanikani-compare/` (`gen.py`, `compare.html`,
`HANDOFF.md`).

Revision 2 adds what the operator asked for on 2026-12-14:

- a beginner layer (§5.2);
- kanji-aware hard pins (§5.4);
- a workload comparison (§6.2);
- strict JLPT matching (§5.1);
- conversation and anime checks (§5.10);
- a migration plan (§5.6);
- two release gates (§5.11);
- a new preview (§5.12).

It also removes the statements in revision 1 that disagreed with each other (§11).

Revision 3 adds the operator's amendments of 2026-12-14 (§12 lists each change):

- the beginner layer is checked with 3–5 sentences per objective, and the demonstratives spread over
  levels 1–4 (§5.2);
- a second level-size ramp ("ramp B"), compared at equal study days (§6.2);
- prerequisites from the displayed spelling, stricter grammar-form rules, and JLPT coverage with an
  explicit exception for every missing N5–N2 word (§5.1);
- a merge review that keeps different words apart, and moves progress when only the retiring word
  was studied (§5.6);
- more migration tests, and a schema check at install (§5.11);
- a catch-up share that is an internal setting, a priority order, and "mark all as Known" (§5.6);
- the Tatoeba check as content-word exposure, not comprehension (§5.10);
- the anime source facts (§5.10).

A second review on the same day (operator, 2026-12-14) made ramp B the default level sizes
(decision 13), and asked that a pin name one word (spelling, reading and meaning), that cards show
readings and register, and for a report of all words with the same spelling (§5.1, §5.2, §5.12).

Revision 4 adds the third review of the same day (operator, 2026-12-14; §13 lists each change). The
operator approved ramp B and the direction of the design, and asked for:

- a level 1 of practical greetings, with fewer numbers (§5.2);
- the review's same-spelling decisions, with everyday standalone readings before specialised ones
  (§5.1, decision 16);
- review prompts that tell same-spelling words apart (§5.1, Part B);
- every separately taught item counted in the level sizes, the charts and the simulations (§5.1,
  §5.4);
- a stricter beginner sentence check, the unrounded N1 target and a catch-up model with real lesson
  batches (§5.1, §5.2, §5.6);
- schema 3 in the release scripts, and old progress kept on restore and sync (§5.6, §5.11).

The Jiten anime list is downloaded, local only (decision 14). The 29 JLPT exceptions stay pending
until the operator reviews each one (decision 15).

Revision 5 adds the fourth review (an independent implementation review, 2026-12-14; §14 lists
each change). It changes the design, the plans and the preview only:

- a first lesson of greetings: 10 starter words that need no kanji, then the normal rules (§5.2);
- four separate decisions for each group of same-spelling words: placement, teaching order,
  shared answers and the meaning on the card; the 21 "pair" groups are reviewed by hand (§5.1);
- a sentence check that needs every part of a number and counter, with negative tests (§5.2);
- a pinned baseline, old references resolved before the first ladder run, one transaction owner
  for restore, a safe "Mark all as Known", and more migration tests (§5.6, §5.11);
- a fix in the simulations: revision 4 graded each new item twice on its first day, so every item
  reached Guru on the day of its lesson (§5.6, §6.2).

Revision 6 adds the fifth review (operator, 2026-12-15; §15 lists each change). It changes the
design, the plans and the local preview only; no production code or data:

- the operator's starter order, first-lesson cards, and a starter-example rule (§5.2);
- a first-month simulation (100 learners, 90 days) on one shared engine that runs the app's own
  functions, with alternatives A–E for level 1 (§5.2, §6.2);
- number + counter readings from a reviewed counter table, with positive and negative tests; the
  revision 5 check accepted wrong readings (§5.2);
- the same-spelling answers recounted with the app's own answer functions; the order of the
  answer checks; the 50 default spellings and the 4 open ones reviewed one by one (§5.1);
- review cues: two new checks (a counter after a number, furigana leaks), the 杯 cue fixed, cues
  for every ambiguous level-1 word, and the cue count recounted (231, was 242) (§5.1);
- the operator's editorial directions in the preview: compound readings out, 琴 きん out, 何 なに at
  level 2, 値 あたい "value / worth", predictable number + counter words out (§5.1, §5.2);
- an independent review of levels 1–10 (§5.2, decisions 23 and 24);
- all simulation numbers replaced: the revision 5 model was too optimistic (§6.2). Revision 5
  numbers stay only where they are marked "historical".

Revision 7 adds the sixth review (an independent review of revision 6, 2026-12-15; §16 lists each
change and holds every revision 7 figure). It changes the design, the plans and the local preview
only; no production code or data:

- the simulation engine: each card of an n-card item is right with chance p^(1/n) (revision 6 used
  √p for every item, so one-card items were too easy); paired random numbers; one order (B) and the
  planned catch-up rule in every run; one median rule; 300 learners in the first month (§16.1);
- JLPT coverage counts an entry only when the list teaches its meaning; the 14 cross-entry matches of
  revision 6 are decided one by one, with evidence (§5.1, §16.2);
- level 1 gives simple requests: ください moves to level 1 (これ、ください。 / 水、ください。), ない
  moves to level 2 with ある, 時分 to level 6 (§5.2);
- levels 1–3 reviewed word by word (AI review; the operator approved them later, decision 72); rough and slang words wait for level 15; fragments and
  mechanical inflections leave the list (§5.2, §16.4);
- practical milestones, each measured alone at three stages (introduced, recalled, Guru) (§5.2, §16.5);
- days without new lessons: measured, and design options compared (§16.6);
- 四, 七, 九 and 昨夜 (and 毎年) become one item with several accepted readings; the retiring item
  merges, so a learner who studied only it keeps visible progress (§5.6, Part B Task 4);
- the four missing level-2 review cues (今, 分, 来る, 間) (§5.1).

Revision 8 adds the seventh review (an independent review of revision 7, 2026-12-15; §17 lists each
change and holds every revision 8 figure). It changes the design, the plans and the local preview
only; no production code or data. Simulation corrections and curriculum changes are kept apart:

- simulation corrections (§17.1): catch-up runs observe a fixed 30 days; catch-up items share the
  lesson's heavy cap (the planned Part B rule); paired runs share random numbers by item identity;
  an unreached milestone is censored, never "day 91"; the cause of each day with no new lesson is
  recorded at planning time;
- JLPT coverage (§17.2): an auditable requirement → sense → item mapping; a row counts only when the
  item's card shows the matched sense; the review's ten wrong credits are gone; new denominators;
- shopping options A and B, as full rebuilds (§17.3); days without new lessons, by cause (§17.4);
- migration (§17.5): a synced done marker so that a deliberate reset is never undone; three merges
  (四, 七, 九), and 昨夜 and 毎年 only gain accepted readings;
- editorial (§17.6): the reviewed level 1–3 manifest and its guard, ください "polite request", ばか,
  時分, お父, the level 4–10 review, and every level 1–3 cue.

## 1. Why

The operator wants the app to teach the words that matter, and to remove content that does not
help.

At level 60 the learner can do these things (operator, 2026-12-12):

1. Know most, but not all, of the Jōyō kanji, and some useful non-Jōyō kanji.
2. Read Japanese, and sit the JLPT exams (all sections except listening).
3. Read manga and understand anime.

What is wrong today (measured 2026-12-09 to 12-12):

- **Levels 21–60 use a newspaper list.** `import/build_vocab_skeleton.py` picks 8,500 words by
  their JMdict `nfXX` tags (Mainichi Shimbun). So news words come in (企業, 国家, 安保), and daily
  words fall out. 引く, 心 and 早く have no `nf` tag. 勝つ (nf28), 調べる (nf42) and 正しい (nf24)
  are below the cut.
- **Levels 1–20 have gaps too.** The hand lists (`n5_vocab.py`, `n4_vocab.py`) do not have some
  common words. 538 WaniKani words already fit our levels 1–20 by their kanji, and 404 of them are
  common in JMdict.
- **Some hand-list items are grammar, not words:** `POTENTIAL_VERBS` (話せる …, 15 items),
  `CAUSATIVE_PASSIVE` (9), `GIVING_RECEIVING_NUANCE` (作ってあげる …, 10), and about 27 set
  phrases (どう思いますか, 薬を飲む, 書類提出 …).
- **Words are in the wrong places.** We have few words early and many late. WaniKani has about
  the same number at each level:

  | Levels | Ours | WaniKani |
  | ---: | ---: | ---: |
  | 1–10 | 431 | 1,120 |
  | 11–20 | 696 | 1,305 |
  | 21–30 | 1,768 | 1,236 |
  | 31–40 | 2,282 | 1,179 |
  | 41–50 | 2,345 | 1,047 |
  | 51–60 | 2,227 | 936 |

- **We teach only 55% of the JLPT word lists.** The lists are from tanos: 7,896 words with no
  duplicates (N5 710, N4 663, N3 2,078, N2 1,790, N1 2,655). We teach 76% of N5 and 65% of N4,
  and 229 of our N4 words are in levels 21–60.
- **Too many radicals.** We use 814 radicals (WaniKani: 491), and 313 of them have only one kanji
  (WaniKani: 53). The cause: we split each kanji at the top level of its KanjiVG tree, so a rare
  middle part becomes its own radical. Example: 語 = 言 + 吾 ("I"), where WaniKani uses 言 + 五 + 口.
- **Some kanji mnemonics name a part that the kanji does not have.** The mnemonic for 語 names
  "mouth", but 口 is not one of its parts in our data. A quick check found up to 92 kanji like
  this. Many of these use only another name for the same part, such as "person" for 亻. No check
  finds this problem today.

## 2. Goals

1. One build picks every word for all 60 levels. It uses two ranked lists, the **JLPT list** and a
   **subtitle list** (film and TV dialogue, §5.1), plus a **beginner layer** for levels 1–10
   (§5.2) and the operator's overrides.
2. About **9,000 words**: 45, 70 and 90 in levels 1–3 (an easy start), then **150–170 in each
   level from 4 to 60**, except levels 4–7, which hold 115, 125, 135 and 145 (ramp B, operator,
   2026-12-14; §6.2). The total does not change.
3. Each early word has a purpose. Levels 1–10 teach words by **practical objectives**: what the
   learner can do with them, for example "order food and drinks". Textbook words stay at their
   textbook level, and their kanji come in time.
4. WaniKani is a **check**. Every common WaniKani word is in our list, or has a written reason why
   it is not (practice compound, other spelling, kanji we do not teach, phrase, or ranks low in
   both of our lists).
5. The kanji set follows the word list. It holds the kanji that the words need, including some
   useful non-Jōyō kanji, then Jōyō kanji to fill the set.
6. Fewer radicals, from a simpler split (§5.5): at most 3 parts per kanji.
7. Every build gives four coverage reports: **strict JLPT**, **content-word exposure** (everyday
   sentences), **anime** and **WaniKani** (§5.10).
8. Each item that has content gets a mark, **keep** or **regenerate**, with the reason (§5.7).
9. The operator can review the full result in Curriculum Studio: what each level holds, filtered
   by radical, kanji and vocabulary (§5.8).
10. No learner loses progress on an item that stays. Learners get **catch-up lessons** for the
    items that come in below their level. A one-time notice explains the change (§5.6, §5.9).
11. Two release gates make sure the update is safe for current learners: **review-queue
    compatibility** and **link integrity** (§5.11).

## 3. Non-goals

- **No content writing in this project.** Mnemonics, example sentences, passages and review cues
  (§5.1) for new and marked items are the next project, in the operator's writing lane. This
  project seeds only the four cues that the third review wrote (何を, 何ですか, 本を読む,
  ペンを二本). This project ends with the
  skeleton, the marks, the app changes of §5.6 and §5.11, and the notice.
- **No grammar change.** N2/N1 grammar and casual speech (じゃん, だろ, 俺-speech) are a later,
  separate project. Grammar keeps its current order and level spread.
- No change to the SRS algorithm, the level gate or the goal ring. These app changes are in
  scope, because the migration needs them:
  - the due-review queries skip retired items (§5.11);
  - catch-up lessons get a share of the daily lessons, with a priority order (§5.6);
  - "Mark all as Known" on the Browse filter "Below your level, not started" (§5.6);
  - a one-time step that copies progress for merges (§5.6), and a level test that counts a
    regenerated passage as passed when its old passage was passed;
  - a schema check when the app installs a curriculum (§5.11);
  - old slugs that restore and sync still map on a new phone (§5.6, revision 4);
  - review cards that tell same-spelling words apart: a cue, a retry hint, a register label (§5.1,
    revision 4);
  - the one-time notice (§5.9).
- No copy of WaniKani's word list, levels or text. WaniKani data stays local and private.

## 4. Anti-goals (a failure even if it works)

- A learner loses progress, or a completed level, on an item that stays.
- Items that are no longer in the curriculum block or slow a learner's reviews or lessons.
- Catch-up lessons stop a learner's level-ups for weeks.
- A WaniKani word list, level or text ships, or is checked in.
- Reviewed content that still fits is regenerated. The standing "no mass regeneration" rule stays:
  only marked items regenerate.
- A grammar form (話せる) or a phrase (薬を飲む) is taught as a word.
- Levels 1–10 ship with missing content.

## 5. Design

### 5.1 The word list

**Sources** (build input only; none of their text ships):

| List | Source | Licence | Use |
| --- | --- | --- | --- |
| JLPT | tanos.co.uk lists by Jonathan Waller, through the `jamsinclair/open-anki-jlpt-decks` CSVs (`src/n5.csv` … `n1.csv`) | CC BY (data), MIT (repo) | JLPT level of each word |
| Subtitles | OPUS OpenSubtitles **v2024**, Japanese monolingual text (`v2024/mono/ja.txt.gz`: 34,265 subtitle files, 23.4 M tokens). v2024 is the newest release. | Not stated by OPUS; cite Lison & Tiedemann 2016. Only word counts are kept; no subtitle text is checked in. | Speech frequency of each word |
| Dictionary | JMdict + JmdictFurigana (already used) | CC BY-SA 4.0 | Spelling, readings, senses, furigana |

The downloads go into `curriculum/_build/data/` through `import/fetch_sources.sh`, as the other
sources do. The credit lines go into `NOTICE`.

**The subtitle text is mostly foreign films and TV with Japanese subtitles, not anime.** It is
real dialogue, but manga words get low ranks. 魔法 (#730), 剣 (#907) and 呪い (#2,225) get in.
勇者 (#6,736) and 魔王 (#11,464) do not. Words like these go in through the operator overrides,
and the anime check (§5.10) finds the gaps.

**Subtitle counts.** The build tokenizes the text with its current tokenizer (fugashi +
unidic-lite). It counts by **dictionary form, reading and part of speech** (覚え → 覚える), so that
each count matches one JMdict entry. The part of speech is new in revision 3: the preview counts
had none, so the adverb そう ("so") got no count, and the auxiliary そう ("seems") got all of them.
It also counts words that the tokenizer splits into parts (日本+語, 私+たち, 気+に+入る): a run of
2–4 tokens counts as one word when it is a JMdict headword.

**JLPT matching (strict).** Each tanos row is matched to JMdict entries as follows:

1. **Split** a row that holds two words: 回る、回す / まわる、まわす are two words. A row with two
   spellings and one reading is one word: 足; 脚 / あし.
2. **Clean** the spelling and the reading. Remove 〜, and remove notes in parentheses
   (けっこん (する), パート (タイム)). Try the spelling without a final する or と.
3. **Find the entries** with that spelling and reading. When more than one entry fits, **match the
   sense**: take the entry whose English glosses share the most words with the tanos meaning.
   Example: いる "to be" → 居る, いる "to need" → 要る. If the meanings do not decide, take the
   common entry. The build lists each such **sense tie** for a check (32 in the preview).
4. **Do not count grammar as words.** A row is "grammar", not a word, when the grammar-form rules
   below say so: particles, auxiliaries, て-forms (だけ, 〜てしまう), and affixes that a grammar
   point teaches (お, ご, みたい, にくい). 24 rows in the preview.
5. **Report unmatched rows.** A row that matches no entry never enters the list as a word. The
   build lists it with its reason, and the operator adds it, fixes it or ignores it. The preview
   has 20 such rows (N5 1, N4 1, N2 14, N1 4), for example ラジオカセ, お元気で and 田ぼ. The 16
   N5–N2 rows need an exception decision (below).

Two coverage numbers are reported per JLPT level. **Coverage** is words in the list divided by
**all** matched words (also the words whose kanji are outside the set). **Strict coverage** also
counts the unmatched rows as missing. **A JLPT entry counts as covered only when the list holds
that entry, or when a reviewed equivalence shows that a list item explicitly teaches the row's
sense** (revision 7). The same spelling and reading is not enough: 蕎麦 そば "soba" is not 側 そば
"near", 或る ある "a certain" is not 有る ある "to exist". Revision 6 counted any list word with the same
spelling and reading, which counted 14 JLPT entries that the list did not teach (§16.2). An
equivalence is hand-kept, with its evidence, and has a status: **approved** (it counts: トラック, whose
tanos row is "truck; (running) track"; 琴 きん, whose tanos row describes the koto) or **proposal** (it
needs a card-meaning change; it is a pending exception and never counts: いとこ, おばさん, よし). A JLPT
entry now enters the list on its own merit, also when another list word has its spelling and
reading; then the two words are a same-spelling pair that needs review cues. Revision 1 put about
300 unmatched rows into the list as words that JMdict does not have, and it counted them as
covered. Revision 2's merge target left out the words with kanji outside the set, and stopped at
97%. Revision 3 fixes both.

**Rounding (revision 4).** Reports round percentages **down**, so a number never reaches a target
that it misses. The N1 target is a count: `ceil(0.8 × all N1 rows)`, where the unmatched rows count
as missing: **2,126 of 2,657**. Revision 3 showed 2,111 of 2,653 as "80%", but that is 79.57%.
The build checks the count after the beginner layer, the overrides and the items that stay apart
are in the list.

**Explicit exceptions (revision 3; revision 4 keeps them pending).** The target is every N5–N2
word. The build **fails** when an N5–N2 word, or an unmatched N5–N2 row, is not in the list and the
hand-kept **exception list** does not name it. An exception holds the word, the reason, a proposal
and the decision:

- teach the word in kana;
- add the kanji to the set;
- leave the word out, with a reason (for example: a grammar point teaches it).

Every decision is **pending** until the operator decides that one entry (decision 15). A proposal
is not a decision. The build reports the pending entries; the release gate (§5.11 gate B) fails
while one is pending. When a decision is made, the build checks its result: a "kana" word is in
the list in kana, an "add the kanji" word's kanji is in the set.

The words and the rows are counted apart. **Revision 8 counts: §17.2** (68 words, 37 rows; the figures below are
revision 7's, historical). In the preview (revision 7), **31 N5–N2 words** need an
exception. 29 because a kanji is not in the set: 飴 and 醤油 (N5), 喧嘩 (N4), 9 in N3 (頬, 眩しい …) and
17 in N2 (頷く, 絨毯 …); the proposal for each is "teach in kana". 2 are card-meaning proposals: 従姉妹
いとこ (N3) is taught by いとこ when its card says "cousin" (today "cousin (male)"), and 小母さん おばさん
(N2) by おばさん when its card says "aunt; ma'am (a woman of middle age)". **16 N5–N2 rows** match no
dictionary entry; the proposal for each is "leave out". Every other N5–N2 word is in the list.

**11 of the 29 kana spellings are also another list word** (あめ: 飴 and 雨; 艘 そう). A word taught
in kana with such a spelling needs a **usage cue** on its review card (review prompts, below)
before it ships.

| JLPT | Words matched | In the list | Kanji outside the set | Unmatched rows | Grammar rows |
| --- | ---: | ---: | ---: | ---: | ---: |
| N5 | 704 | 702 | 2 | 1 | 5 |
| N4 | 651 | 650 | 1 | 1 | 7 |
| N3 | 2,056 | 2,046 | 9 | 0 | 2 |
| N2 | 1,681 | 1,663 | 17 | 14 | 7 |
| N1 | 2,653 | 2,168 (81.7%; target 2,126 of 2,657 rows) | 33 | 4 | 3 |

Revision 7 counts (meaning-aware). This table said N3 2,047, N2 1,664 and N1 2,215 in revision 6
(historical: written before the revision 6 build, and counted with the same-spelling rule); the revision
6 preview itself showed N1 2,128, of which 2,123 were real matches, so it was 3 below the target.
The N1 share is now searched in 1-point steps, so the list is 42 words above the target (2-point steps gave 84 above).

**Displayed spelling (revision 3).** A word's kanji prerequisites come from the spelling that the
app shows:

- A kept word keeps today's spelling, because its content was written for it. Example: 要る keeps
  its kanji, so it waits for 要.
- A new word uses the normal JMdict spelling. It is kana when JMdict marks the word "usually kana".
- A spelling with a kanji outside the set uses the JMdict spelling.

Revision 2 took the prerequisites from the JMdict spelling, but showed today's spelling. 20 words
then came before a kanji that they show (要る at level 6, 眼鏡 at level 10). The preview now has 0.

**Today's words are matched by meaning too (revision 3).** A word of today's list matches the
JMdict entry with its spelling and reading. When more than one entry fits, the build takes the
entry whose glosses share the most words with today's meaning, as the JLPT match does. Revision 2
took the entry that the new list ranked first. So it matched おす "male" to 押す "to push", わた
"cotton" to 海 "sea", and 霧 "fog" to きり "end". A する verb maps to its noun only when it has no
entry of its own (制する stays 制する).

**Grammar forms (revision 3).** A JMdict entry is grammar, not a word, when:

- its part of speech is particle, auxiliary or copula;
- it is a potential form of another verb: its first gloss is "to be able to …", and it is the
  verb's potential (話せる ← 話す, 読める, 見れる, 食べられる);
- the tokenizer splits it into a word plus a particle, an auxiliary or a helper verb after て
  (何も, 一人で, 来てる, と言って, 方がいい), unless a JLPT row lists it, it is a greeting
  (JMdict "interjection"), or the beginner layer or the overrides name it;
- a grammar point teaches it as an affix: a hand-kept list (お, ご, みたい, がる, にくい, づらい,
  がたい, かねる, がち, っぽい, 次第, おき, らしい).

In the first 20,000 subtitle words of the preview, these rules remove 1,637 phrases, 19 particles
and auxiliaries, 12 affixes and 11 potential forms.

**Order in the JLPT queue** (my call). The tanos CSVs are in kana order, not ranked. The queue
puts all N5 words first, then N4, N3, N2 and N1. Inside a JLPT level, it orders by subtitle
count. A word with no subtitle count goes after the others of its level, by JMdict frequency.

**Merge rule.** The build fills the list from the two queues in turn, by a **share**.
- In the first 20 levels' worth of **frequency places** (§5.4 rule 3), the share is 3 JLPT words
  to 1 subtitle word.
- After that, the build sets the share so that the list holds **every N5–N2 word and at least 80%
  of all N1 rows**, unrounded (operator, 2026-12-13; revision 4). In the preview this share is 70%
  JLPT.
- A word that is in both queues takes its earlier position.
- The share is a setting. The operator can change it and rebuild.

The ~960 subtitle words that the coverage target leaves out are mostly film words (ダンサー, 大砲,
マント). The ~960 N1 words that it adds include 中枢, 介護, 設ける and 柔軟.

**A word is in the list only when:**

- it is a JMdict entry with a JmdictFurigana alignment for its spelling (existing rule);
- every kanji in it is in the kanji set (§5.3);
- it is not a grammar form or a phrase (the grammar-form rules above), and it is not a proper noun
  or a name;
- when only the subtitles bring it, the review read it and kept it (AI review; revision 13, §23.2);
- its spelling is the normal one (existing JMdict rules: no search-only, rare or irregular
  spellings; the kana spelling when JMdict marks the word "usually kana").

**Words outside the rule.** Three sources add words that the two queues do not pick:

- the beginner layer (§5.2);
- the soft pins (§5.4);
- the operator overrides.

The **operator overrides** are one hand-kept list. It adds a word, removes a word or pins a word
to a level. Use it for numbers, counters, greetings, manga and anime words (勇者, 魔王), and other
words that both lists rank badly. When these sources add words, the same number of the
lowest-ranked rule words leave the list, but never an N5–N2 word. So the total stays the same.

**Existing words.** A word that is already in the curriculum keeps its slug, its id and its
content when the new list has the same word (same JMdict entry and reading). The hand lists
`n5_vocab.py` and `n4_vocab.py` no longer decide which words exist. They stay as a source of
content, and as the source of the beginner layer. The new list replaces `vocab_skeleton.json` (the
builder chooses the file names).

**Size.** About 9,000 words in total: 45, 70 and 90 words in levels 1–3 (level 1 is light, as the
ladder design asks), then exactly 115, 125, 135 and 145 words in levels 4–7 (ramp B, operator,
2026-12-14), then 150–170 words in each of levels 8–60. The sizes are one setting (§6.2).

**Every separately taught item counts** (revision 4). An item that stays apart from a merge (§5.6:
本 "counter", 四 し, 人 にん) is a word of its own: it takes a place in the level sizes, the charts
and the simulation, as every other word does. The build is keyed by item (slug), not by dictionary
entry, because two items can share one entry (本 "book" and 本 "counter" are both JMdict 1522150).
Revision 3 added 12 such items after the sizes were filled, so level 1 held 46 words, and the level
browser showed 9,006 words while the charts and the simulation counted 8,994. The preview now
asserts that the browser, the charts and the simulation hold the same count per level; the real
build also checks the compiled curriculum.

**Same-spelling words (second review; decided in revision 4).** The new list adds dictionary
entries that share a spelling with a kept word (中 なか / ちゅう / じゅう, 下 した / もと / か). The
build reports every spelling that two or more list words share, with reading, meaning, register,
JLPT level, subtitle rank, level, the reason for that level, the rule and the order check.

The operator approved the third review's decisions (decision 16). Revision 4 gave each spelling
one rule: **pair** (one meaning, taught as a contrast), **split** (another meaning, a later level)
or **check** (no rule yet).

**Four decisions per spelling (revision 5).** One rule mixed three separate questions: when the
words are taught, whether one word's answer is right for the other, and what each card says. The
fourth review also found that the default "pair" came from English glosses that overlap: 杯 はい
"cupfuls (counter)" and さかずき "sake cup", 市場 いちば "marketplace" and しじょう "the market
(economy)", 一日 ついたち "first day of the month" and いちにち "one day". These are different
words, but revision 4 gave each pair one meaning text. Now the hand-kept same-spelling file holds
four separate decisions for each spelling:

1. **Placement.** `together`: the words may share a level, and are taught as a contrast; a later
   word never comes before the first. `later`: a later word comes at a later level than the first,
   or at the same level only when a pin puts it there. `open`: not decided (位, 管, 己, うち); the
   build reports it, Studio shows it, and the release gate fails while one is open.
2. **Teaching order** (below).
3. **Shared answers**: which answer types each word accepts from the others: the meaning, the
   reading, both or none. The default is none.
4. **Meaning on the card**: each word's own learner-facing meaning. No card shows a dictionary
   label such as "four (alt)".

The three cases of shared answers:

| Spellings | Shared answers | Why |
| --- | --- | --- |
| 四 よん / し, 七 なな / しち, 九 きゅう / く, 昨夜 ゆうべ / さくや | meaning and reading | One word with two readings: "four" and either reading are correct on both cards. |
| 何 なに / なん, 十 じゅう / とお | meaning | One meaning; the reading depends on the context (なん before です and counters, とお when counting things), so the cue tells it. |
| 一日, 年, 町, 女, 道, 値, 市場, 杯, 証, and every other spelling | none | Different words with one spelling. (Revision 6: 体, 子, 姉, 店, 星 and 琴 have one word each in the preview, below.) |

**The 21 "pair" groups, reviewed one by one (AI review, revision 5).** The review's 8 pair spellings and the 13
that revision 4's default called "pair":

| Spelling | Words and the meaning on each card | Placement | Shared |
| --- | --- | --- | --- |
| 何 | なに "what" · なん "what" | together | meaning |
| 四 | よん "four" · し "four" | together | both |
| 七 | なな "seven" · しち "seven" | together | both |
| 九 | きゅう "nine" · く "nine" | together | both |
| 十 | じゅう "ten" · とお "ten (things)" | together | meaning |
| 昨夜 | ゆうべ "last night / yesterday evening" · さくや "last night" | together | both |
| 一日 | ついたち "first day of the month" · いちにち "one day; all day" | together | none |
| 年 | ねん "year (counter)" · とし "year; age" | together | none |
| 町 | まち "town" · ちょう "town (in place names: 〜町)" | together | none |
| 体 | からだ "body" · たい "body; form (in compounds: 体重)" | later | none |
| 女 | おんな "woman / female" · じょ "woman; girl (in compounds: 少女)" | later | none |
| 子 | こ "child / kid / teenager" · し "child; master (in compounds)" | later | none |
| 姉 | あね "(my) older sister" · ねえ "older sister (familiar: 姉さん)" | later | none |
| 店 | みせ "shop" · てん "shop (suffix: 喫茶店)" | later | none |
| 星 | ほし "star" · せい "star (in compounds: 火星)" | later | none |
| 道 | みち "road / street" · どう "way, art (suffix: 柔道)" | later | none |
| 値 | ね "price" · あたい "value; worth" | later | none |
| 市場 | いちば "marketplace (town market)" · しじょう "market (economy)" | later | none |
| 杯 | はい "cupfuls (counter)" · さかずき "sake cup" | later | none |
| 証 | しょう "certificate; proof (suffix: 学生証)" · あかし "proof / evidence / sign" | later | none |
| 琴 | こと "koto (13-stringed Japanese zither)" · きん "qin (Chinese zither)" | later | none |

The table shows the meaning text of the card, not the dictionary gloss (the preview's
same-spelling table shows both the card text and the accepted answers). Three findings need the
operator (decision 18):

- 体 たい, 子 し, 姉 ねえ, 店 てん and 星 せい are readings used in compounds, with no JLPT row. The
  kanji card already teaches the reading, and the compounds are words of their own. Proposal:
  leave them out of the list.
- The tanos row "琴 きん, 13-string Japanese zither" describes the koto (こと). Proposal: count the
  row for 琴 こと and leave きん out.
- 何 なに is at level 1, but を comes at level 2. A level-1 cue can only be 【何】？. Proposal: keep
  that cue, or move なに to level 2 with を.

**Revision 6 (operator directions, preview only; decision 18 stays pending until approval).** The
preview applies the three findings: 体 たい, 子 し, 姉 ねえ, 店 てん and 星 せい are out (the
compounds 体重 L9, 全体 L7, 女子 L8, お姉さん L5, 店員 L5 and 衛星 L32 teach the readings; 火星 is not
in the list); 琴 きん is out and the tanos row counts for 琴 こと (N2 coverage unchanged); 何 なん is at
level 1 and 何 なに at level 2 with the cue 【何】を食べますか. 値 あたい shows "value / worth", apart from
値 ね "price". The preview's "Editorial changes" table lists each change and the word that teaches
the reading.

**Teaching order: everyday standalone readings first** (revision 4). The first word of a spelling
is its everyday standalone word; the specialised word (a suffix, a counter, a reading used in
compounds) comes later: 上 うえ before じょう, 家 いえ before か and け, 車 くるま before しゃ, 人
ひと before じん and にん, 日 ひ before か and にち, コート "coat" before "court" (one reading, so the
order names the meaning). The review's table gives the rule and the order for 54 spellings (its
41 same-level spellings and others), kept in one hand-kept file. Every other spelling takes the
default (revision 5): placement `later`, no shared answers, and a cue for each word, in this
order: standalone before bound, then JLPT level, then today's level. Revision 4's default guessed
"pair" from the English glosses; revision 5 does not guess. Revision 6 reviews the 50 default
spellings and the 4 open ones one by one (the preview's table of that name): 25 proposals keep both
words with a cue each, 25 leave the later reading out (a prefix, suffix or compound reading that its
compounds teach, or a slang or archaic sense: 水 すい, 今 こん, 外 がい, 物 ぶつ, 薬 やく …), and the 4
open ones get a proposal (うち: one item "home; inside"; 位: keep い, くらい with the meaning "rank /
position" and a cue; 管: one item 管 くだ, かん through its compounds; 己: leave out the dialect おら).
A leave-out that removes an N5–N2 word adds an exception (decision 15). All are pending. Subtitle ranks never decide the order:
a kanji spelling's rank follows unidic's reading (私 is counted as わたくし).

**Pins and the order.** The build checks the rules **before** it gives levels:

- a pin on a later word pulls the first word to the same level (preview: 時 とき with じ at 5);
- a later word pinned below the first word's exact pin is a **conflict**: the build fails and names
  both pins (preview: 0; revision 3's report proposed 何 なに later than its exact pin at level 1);
- after the levels are filled, the build checks every order again (preview: 0 broken).

Preview (revision 7): 114 spellings hold 243 words; **243 words need a cue**, 25 have a draft that
passes, 218 have none yet; 0 pin conflicts, 0 broken orders. The count rose because JLPT entries now
enter on their own merit (そば, ある, なる, かかる, まく, あら, いやいや and おごる are pairs now), and fell by
6 because 四, 七 and 九 are one item each. Revision 6 said 231, 21 and "0 pin conflicts", but its own
preview showed one conflict (何 なん pinned at level 1 and listed after なに, pinned at level 2): the
teaching order of 何 is now なん, then なに. Historical (revision 5): 118 spellings hold 250 words. Placement: `together` 9, `later` 55 from the
review and the hand review, `later` 50 by default, `open` 4. Shared answers: 6 spellings (何, 四, 七,
九, 十, 昨夜). **242 words need a cue** (every word of a group whose answers are not all shared, at
every level); 18 have a draft that passes its check, and 224 have none yet. 0 pin conflicts, 0
broken orders. コート: "coat" at 5, "court" at 8.

**Review prompts for same-spelling words (revision 4; revision 5 changes the rules; Part B).** A
review card shows the word's spelling. Two items with one spelling (何 なに / なん; 本 "book" /
"counter") then show the same prompt, and both can be due in one session. Moving a word to another
level does not prevent this. The fix:

- **Prompt group** (revision 5). The build links every set of items that can show the same
  prompt: the words with one displayed spelling, and a word taught in kana whose kana is another
  word of the list (an exception word of §5.1, such as あめ "candy" in kana and 雨 あめ "rain"). A
  lookup by spelling misses the second kind, so the link is data in the curriculum
  (`prompt_group`), not a lookup at review time.
- **Shared answers.** An answer that is right for another item of the group is correct only for
  the answer types that the group shares (何: meaning; 十 じゅう / とお: meaning). Revision 7: 四, 七, 九
  and 昨夜 are no longer groups; each is one item that accepts both readings (§5.6).
- **Another item's answer that is not shared is a retry with no grade** (revision 5): "That is
  the other 一日. Look at the example." It works as a kun'yomi answer on a kanji card does today.
- **Order of the answer checks** (revision 6): an exact answer of this item (correct) → an exact
  answer of another item of the group (`other_word`: retry, no grade) → a typo of this item (the
  typo retry) → incorrect. The app's typo rule takes a sibling's exact answer as a typo in 10
  cases of the preview (私 わたし / わたくし, 中 ちゅう / じゅう, 外 がい / "outside", 度 ど / たび, 港 こう /
  "harbor", 抱く だく / いだく …); with the typo check first, the hint would point the learner the
  wrong way. Recount with the app's own functions (`answers.mjs`: `deriveMeaningCandidates`,
  `normalizeMeaning`, `evaluateMeaning`, `evaluateReviewAnswer`): 112 spellings; 33 have an exact
  answer that two words both accept (the fourth review counted 32; this count includes the meaning
  candidates that the app derives from a card meaning, such as "i" from "I / me"). Of all accepted
  answers typed on every sibling's card: 366 belong to the card's word only, 69 to both (correct),
  450 to a sibling only (`other_word`).
  It changes neither item's review history. Revision 4 counted the other word's answer as correct
  on a card without a cue; revision 5 removes that rule, because every such card has a cue.
- **Cue, at every level** (revision 5). Each item of a group whose answers are not all shared has
  a **review cue**: a short phrase with the target marked, shown under the prompt: 【何】を食べますか
  (なに, level 2; revision 6 replaced revision 5's 【何】？) and これは【何】ですか (なん), これは【本】です and ペンを二【本】, 【一日】、二日 and 【一日】八時間. Revision 4
  asked for cues only for split words of levels 1–10; a card without a cue can give progress for
  the wrong word at any level. The cues are a hand-kept file with readings, written like the
  beginner sentences (§5.2).
- **A cue is checked like a beginner sentence** (revision 5). Every word and grammar point in it
  must be taught by the item's level, and its 【target】 must resolve to the item (spelling,
  reading and meaning). Revision 6 adds two checks: **a counter after a number keeps the item's
  reading** (コーヒーを一【杯】 fails for 杯 はい: 一杯 is いっぱい, so the target sounds ぱい; the cue is
  now コーヒーを二【杯】, にはい), and **no leak** (no other word of the cue has the target's kanji and
  the target's reading, because its furigana would show the answer). Every ambiguous level-1 word
  has a cue in the preview: 一 【一】、二、三; 人 日本の【人】; 何 これは【何】ですか; 本 これは【本】です;
  水 これは【水】です; 私 【私】は学生です. Revision 7 adds the four level-2 cues that were missing: 今 【今】、何時ですか;
  分 五【分】です (ごふん); 来る 先生が【来る】; 間 その【間】 (a spatial cue, 本とペンの間, must wait: the grammar
  detector reads Nの間 as the 〜間 grammar point of level 17). All 25 drafts pass. Revision 4's example 本を読む fails for 本 at level 1, because 読む comes at
  level 3; これは【本】です passes.
- **Meaning on the card**: the item's own text (above). No card shows "(alt)".
- **Register on the card.** The card shows the short register label (formal, humble, honorific,
  casual …) as visible text, with no hover. The full dictionary note goes to the item's details
  (私 わたし: "slightly formal or feminine").
- The content gate needs a passing cue for every item that needs one, at every level (gate B).
  Writing them is content work (decision 18 asks about the cost).

**Register (second review; labels in revision 4).** Each word carries its register from JMdict:
the register tags of its first sense (humble, honorific, polite, formal, casual, familiar, male,
female, slang …), or a register note when there is no tag (私 わたくし: "usu. more formal than
わたし"). Cards show a **short label**: the tags, or "formal" for a "more formal than" note. The
other notes go to the details. **Formal speech** waits: a humble or honorific **verb** (申す,
いらっしゃる, 召し上がる), or a reading that JMdict calls "more formal than" another (私 わたくし,
友人), does not come before level 20 (`FORMAL_SPEECH_LEVEL`, my call: the end of the N5/N4 core
grammar; when a keigo grammar point exists, its level). It comes **in small groups** (revision 4):
at most 5 new formal-speech words a level (`FORMAL_PER_LEVEL`), humble, honorific and formal words
together by use, so the 19 words of revision 3 do not all land at level 20. Nouns are not held
back, because JMdict also tags everyday words honorific (奥さん, お客さん), and neither is a word
that an earlier grammar point uses (ください in てください, level 5; revision 7: ください is a level-1 word). Preview: 30
formal-speech words; 5, 5, 3, 4, 3 and 1 come in levels 20–25, the others later by their
frequency place. 9 of them are today's level 1–20 words (申す, 伺う, 召し上がる …): they leave
levels 1–20 by this rule.

### 5.2 Beginner layer (levels 1–10)

Levels 1–10 hold a hand-kept **beginner layer**. It is a list of practical objectives. Each
objective has a can-do statement, its last level, its words and **3–5 representative sentences**
(revision 3). Each word in it is **hard-pinned** to one level (§5.4 rule 1b). So the kanji and
radicals of the word come by that level too.

**Draft** (my call). I built the draft from the topic groups of today's hand lists. Their words
already have reviewed content. The operator owns the list and changes it in Studio before the
build is final.

| # | The learner can … | By level | Hand-list groups | Words in the preview |
| --- | --- | ---: | --- | ---: |
| 0 | say hello, say who they are, ask what something is, and say thanks and sorry by the end of level 1 (revision 6; revision 4 said "on the first day") | 1 | hand-picked | 45 |
| 1 | greet people, thank them, say sorry, and answer yes or no | 2 | `GREETINGS_EXPR` | 10 |
| 2 | point at things and places, and ask what and who | 3 | `PRONOUNS_DEMONSTRATIVES` | 24 |
| 3 | ask when, how, why, how many and how much | 4 | `QUESTION_WORDS` | 9 |
| 4 | say numbers, prices and ages | 4 | `NUMBERS` | 29 |
| 5 | say the time, the day and the date | 5 | `TIME_WORDS`, `DATE_COUNTERS` | 36 |
| 6 | introduce themselves and their family | 5 | `FAMILY`, `PEOPLE` | 38 |
| 7 | talk about daily actions | 6 | `VERBS` | 63 |
| 8 | order food and drinks | 6 | `FOOD_DRINK` | 7 |
| 9 | find places and get around town | 7 | `PLACES` | 23 |
| 10 | describe things: size, colour, likes | 8 | `ADJECTIVES_I`, `ADJECTIVES_NA`, `COLORS` | 47 |
| 11 | count things when they shop | 8 | `COUNTERS` | 15 |
| 12 | talk about the body and feeling ill | 9 | `BODY` | 14 |
| 13 | talk about the weather and nature | 9 | `NATURE_WEATHER` | 17 |
| 14 | name things at home, school and work | 10 | `HOME_OBJECTS`, `STUDY_WORK`, `SCHOOL_SUBJECTS` | 44 |
| 15 | say how often, and link ideas | 10 | `ADVERBS_CONNECTORS` | 35 |
| — | textbook pins (`levels.json`: early verbs, days of the month, まだ/もう) | 2–10 | — | 26 |

A word counts in the first objective that pins it. The food objective looks thin (7) because
コーヒー, パン, 水 and お茶 are now level-1 words of objective 0.

**Level 1 (revision 4).** Revision 3's level 1 had 46 words, and 25 of them were numbers,
quantities or times, ゼロ too (third review). Level 1 is now **hand-picked**: the 45
words of objective 0, so a learner can use a first exchange **by the end of level 1** (revision 6:
day 1 teaches only the greetings; the first-month results below give the day of each sentence):

- こんにちは。はじめまして。 / 私はスミスです。よろしく。
- あなたは学生ですか。はい、そうです。
- すみません、これは何ですか。それは日本語の本です。
- ありがとう。さようなら。
- これ、ください。 / コーヒー、ください。 / 水、ください。 (revision 7)

It holds the greetings (こんにちは, はじめまして, よろしく, ありがとう, すみません, さようなら,
おはよう, こんばんは, どうも, どうぞ), the words of level 1's grammar (です, か, は, の: これ それ
あれ, 何 なん, 私 わたし, あなた, はい, いいえ, そうです, 人 ひと), people and names (先生,
学生, 名前, 日本, 日本語), things to point at and ask for (本, ペン, かばん, テレビ, カメラ, ラジオ,
トイレ, コーヒー, パン, 水, お茶 …), **ください** (revision 7), and only three numbers (一 二 三). 何 なに
comes at level 2, with を (revision 6).

**Simple requests (revision 7).** A noun + ください (これ、ください。 / コーヒー、ください。) is a
request a learner can use on the first days. It needs no grammar point: ください is a level-1 word
("please (give me)"), taught apart from the てください grammar point (level 5), which joins it to a
verb. The preview checks the three request sentences like the other level-1 sentences (they pass),
and the first-month and milestone tables give their days. ない ("there is no; not") was the one
level-1 word that the frequency rule placed; it moves to level 2 with ある. 時分 ("time (of day)",
old-fashioned, subtitle rank 19,335) moves from level 2 to level 6 (the review's arrangement); I
would rather let the frequency rule place it (it is a today level 1–20 word, so its soft pin keeps it
by level 20). わたし is the standard polite
self-introduction; its dictionary note ("slightly formal or feminine") goes to the details. ゼロ
moves to level 4 with the numbers, 一月 ひとつき to the time objective (level 5), 人 じん to the
family objective (level 5), and よう ("way, manner") waits for its grammar point ように (level 14).

**The first session (revision 5).** Level 1 holds a first-day exchange, but today's lesson rules
do not let a new learner reach it on the first day. On an empty device only radicals are ready: a
kanji waits for its radicals at Guru, a kana word waits for 5 started kanji (D4), and grammar waits
for 10 started words (D5). So the first lesson is five radicals (一 丿 二 人 儿), and at Steady the
first word comes on day 3 (fourth review). The kanji sentences above (私はスミスです, これは日本語の
本です) need their kanji first, so they are a goal **by the end of level 1**, not of the first day.
The fix keeps every kanji and grammar prerequisite:

- **Starter words.** 10 level-1 kana words, in the operator's order (revision 6): こんにちは,
  はじめまして, よろしく, ありがとう, すみません, はい, いいえ, そうです, さようなら, これ. While the
  learner is at level 1, they do not wait for 5 started kanji. They have no kanji, so nothing else
  changes. The data sorts them first among level 1's words, in this order. **Order B keeps it**
  (revision 7): B sorts the parts of the sentence words first, but never ahead of a starter word;
  revision 6's B moved いいえ (not in a level-1 sentence) from 7th to 10th. A test checks the order.
- **The first lesson is the first starter words**, in order, as many as the lesson size (five by
  default), when no item is started (an empty device). The others then take normal word slots in
  the type mix, so the lesson balance stays as it is today. The preview runs 1-, 3- and 5-item
  lessons: the 10 words start in order every time.
- Grammar still waits for 10 started words. At Steady (21 a day) the 10 starter words all come on
  day 1, so です comes on day 1 too.
- **First-lesson cards** (revision 6, content proposals in the preview's "Starter words" table):
  word, beginner meaning, accepted meanings, one example with a translation, and a usage line
  (when to say it, the casual and polite forms). よろしく: "please be kind to me", said at the end
  of a self-introduction; はじめまして opens a first meeting, よろしく closes it; よろしくお願いします
  is the polite form. Its example is now はじめまして。よろしく。 (the old example used grammar and
  words a first-day learner does not have). そうです: "that's right", agreeing with what the other
  person said.
- **Starter-example rule** (revision 6; Part A test): the example on a starter card uses only
  starter words at or before its own place, and no grammar point. The first lesson takes the
  starter words in order, so the rule holds for every lesson size and for a learner with no kanji.
  The preview checks the 10 examples (all pass) and two negative cases.
- **Reading support** (revision 6; proposals, pending, decision 19): audio on the starter cards
  (the on-device voice of the Talk tab; lesson audio is a new feature, not in Part B); for a
  learner who says they are still learning kana, romaji under the kana on the 10 starter cards
  only, in the lesson only, at level 1 only. Reviews never show romaji; romaji typed in a reading
  answer is converted to kana, as today. The app does not teach kana (the welcome screen sends the
  learner to a kana app first); a learner with no kana at all is not supported.
- A device that has started any item sees no change, and the rule ends at level 2.

**First month (revision 7).** The current figures are in §16.1: 300 learners per case, the
p^(1/n) engine, paired differences. The revision 6 text and table below are **historical**: they
come from the √p engine, which made one-card items too easy (§16.1).

**First month (revision 6, historical).** The preview ran 100 learners per case for 90 days on one shared
engine (`simcore.mjs`), which calls the app's own functions, unchanged, from `mobile/src`:
`planLesson` (type mix, heavy cap, readiness, grammar slot), `computeDailyAllowance` (50–150
throttle, 100-due cap), `summarizeGrammarStarts`, the FSRS scheduler and `gradeItem`, the level
gate and the level test. Two review sessions a day (08:00, 18:00); 5-item lessons after the morning
reviews; the first review right after each lesson (recall 0.9); later reviews at the FSRS
retrievability; two cards per kanji, word and grammar item, worst of both; one retry per wrong
card. Alternatives for level 1 (Steady, realistic recall; median / 90th percentile / worst):

| Alternative | Level 2 on day | Longest run of days with no new item | Runs with a run of ≥7 | All 16 sentence words started | Runs that reach level 2 with one unstarted |
| --- | --- | --- | ---: | --- | ---: |
| Today's app and curriculum | 16 / 28 / 52 | 4 / 10 / 34 | 28 | not by day 90 | — |
| New list, today's rules | 16 / 27 / 40 | 3 / 6 / 17 | 10 | 19 / 33 / 54 | 73 |
| A: + starter words | 17 / 27 / 44 | 3 / 7 / 27 | 15 | 20 / 37 / 48 | 81 |
| **B: A + the radicals and kanji of the sentence words first (data order)** | 16 / 26 / 39 | 3 / 8 / 16 | 17 | 16 / 33 / 62 | 63 |
| C: A + carry-over priority after level 1 | same as A | | | | |
| D: A + level 1 waits for the 16 sentence words (gate) | 23 / 40 / 69 | 5 / 17 / 44 | 30 | 20 / 40 / 68 | 0 |
| E: B + C | same as B | | | | |

- **Recommendation: B** (pending, decision 24). It is a data order, not a new rule: level 1's
  radicals and kanji that the sentence words need come first. It does not slow level 2 and starts
  the sentence words about 4 days sooner.
- **C changes nothing**, to the exact number: level-1 words already sort before level-2 words, so a
  carry-over flag reorders nothing. Over the 100 runs of A, 78 sentence words were not started at
  level 2: 40 waited for a kanji, 38 started on the next lesson day (median 1 day after level 2,
  90th percentile 19). E is B.
- **D costs about a week** (level 2 on day 23, not 16) and doubles the long no-lesson runs. Not
  recommended.
- The sentences (B, Steady, median): こんにちは。はじめまして。 and ありがとう。さようなら。 on day 1;
  私はスミスです。よろしく。 on day 8; あなたは学生ですか。はい、そうです。 on day 14; これは何ですか… on
  day 15. Revision 4's "the first exchange on the first day" was wrong.
- **Recall and missed days** (A, Steady): perfect recall gives level 2 on day 8; 0.1 weaker
  recall on day 50; two missed days a week on day 17 (90th percentile 34, worst 57); a 5-day break
  in week 2 on day 22. Light and Relaxed are in the preview.
- **No-lesson days.** Before level 2 the median learner has 3 days with no new item; 15–17 of 100
  have a run of 7 or more. Proposal (pending): optional activities that add nothing to the SRS —
  listen and repeat the started words with audio, read the level's sentences with furigana, a kana
  drill, a look at the next kanji's radicals.

**Historical (revision 5, replaced).** Revision 5 simulated the first seven days with
`first_week.mjs`, its own port of the planner, which counted the lesson as a correct review and let
a failed item recover the same day. Its table (level 2 on day 10–11 at Steady) is too optimistic;
the revision 6 engine gives day 16–17. It is kept for the record:

| Rules | Pace | First lesson | First word on day | First grammar on day | Words by day 7 | Reviews a day, days 1–7 (busiest day) | Level 2 on day |
| --- | --- | --- | ---: | ---: | ---: | --- | ---: |
| Today | Steady | 一 丿 二 人 儿 (radicals) | 3 | 3 | 42 | 33 (57) | 10 |
| Starter words | Steady | こんにちは はじめまして よろしく ありがとう さようなら | 1 | 1 | 41 | 32 (50) | 11 |
| Today | Relaxed | 一 丿 二 人 儿 (radicals) | 3 | 4 | 41 | 30 (43) | 11 |
| Starter words | Relaxed | こんにちは はじめまして よろしく ありがとう さようなら | 1 | 2 | 40 | 30 (44) | 11 |
| Today | Light | 一 丿 二 人 儿 (radicals) | 4 | 6 | 18 | 18 (23) | 14 |
| Starter words | Light | こんにちは はじめまして よろしく ありがとう さようなら | 1 | 3 | 20 | 17 (24) | 14 |

Median of 5 runs. The day-by-day lessons at Steady (one run) with the starter words:

| Day | New items | Reviews | What the learner meets |
| ---: | ---: | ---: | --- |
| 1 | 21 | 21 | lesson 1: こんにちは はじめまして よろしく ありがとう さようなら; then radicals with これ, はい, いいえ, すみません, そうです; then です |
| 2 | 17 | 17 | 16 radicals and か |
| 3 | 5 | 32 | the first 4 kanji (一 人 三 大) and は |
| 4 | 21 | 50 | 9 kanji, 11 kana words (あなた, それ, パン, ペン …) and の |
| 5 | 14 | 29 | the last kana words, 茶, the words 一 人 三, ではありません |
| 6 | 5 | 46 | 本, 先生, 私, 学生, 名前 |
| 7 | 1 | 20 | お茶 |

- Days 2 and 3 stay light in both versions: kanji wait for their radicals to reach Guru, at the
  second review, about 2.3 days after the lesson.
- Days 6 to 10 have few new items in both versions: all of level 1 is started, and level 2 waits
  until 90% of level 1's kanji reach Guru. This is today's ladder rule, not a result of the
  starter words.
- The starter words cost at most one day to level 2 (Steady: day 11 against day 10; the same day
  at Relaxed and Light), and do not change the review load.
- Two other versions were tried and not taken: all 10 starter words before any other item (level 2
  comes one to three days later than today), and the 10 words on top of the day's allowance (the
  busiest review day of week 1 grows by about 15 at Steady).
- The starter order is a word field (`starter_order`, 1–10) in the compiled curriculum (§5.11).
  The planner rule and an empty-device test of the first items are in Part B. The list and its
  order are the operator's (revision 6); the cards and the reading support are pending (decision 19).

**Representative sentences (revision 3).** Each objective has 3–5 sentences that a learner at its
last level should read and say. 79 sentences in the draft (revision 4 adds the five of objective 0),
for example:

- greet (2): はい、そうです。いいえ、ちがいます。 / はじめまして。よろしくお願いします。
- point (3): それは私の本です。 / トイレはどこですか。
- numbers (4): 三百円です。 / 私は二十五歳です。
- places (7): まっすぐ行って、右に曲がってください。 / 銀行は駅の前にあります。
- body (9): 頭が痛いです。 / かぜをひきました。

The build tokenizes each sentence. A sentence **passes** when every content word in it is taught
by the objective's level, and every grammar point in it is at or below that level. The build fails
when a sentence does not pass. The sentence words are the layer's **core**: they pin first, before
the other group words. In revision 2, 40 of 69 sentences failed: はい and いいえ were at level 10, 円
at 11, 歳 at 13, 好き at 10, 右 at 12, 左 at 13, and 違う, 引く and りんご were not in the list.

**What the check reads (revision 4).** Revision 3's check skipped names and numerals, so 日本 in a
level-4 sentence was taught at level 8, and アメリカ at 13. Now:

- **Names of countries and places are words.** They must be taught by the level (日本 at 1,
  アメリカ at 5). Sample person names in the sentences (スミス, 山田) are listed with a reading and
  explained, not taught.
- **Every number with a counter has its reading** in the sentence data, unless the pair is a
  taught word (三つ). The check then needs the number words and the counter. The tokenizer cannot
  read counters reliably (it reads 匹 as ひき). Revision 5 writes the reading per part
  (三百円 さん びゃく えん) and checks every part (below).
- **A conjugated form that is an item counts as that item.** コーヒーをください needs the item
  ください, not 下さる; a run with a particle is a word only when it is an item (はじめまして).
- **Grammar** is the sentence's listed points plus the points that the grammar detector
  (`grammar_detect.py`) finds. A match inside a taught phrase is skipped (はじめまして is not the
  て-form). An ambiguous match (そうです: hearsay or "looks like"; すみません: ません) goes to a
  "to check" column for the operator; it does not fail the build.
- The food and places sentences that used an い-adjective before its grammar point (level 8)
  changed: これはおいしいです → ご飯を食べます, 肉と魚、どちらがいいですか → コーヒーとお茶、どちらですか,
  ここから遠いですか → 駅までバスで行きます.

Revision 4's preview showed all 79 sentences as passing, but the check had faults (next
paragraph).

**What revision 5 fixes in the check (fourth review).** Revision 4 gave every part of a number
and counter the whole token, so one taught part let the other parts pass: 三百円 passed with 百 and
円 at level 60, and moving 円, 人 にん, 歳, 時 じ or 冊 to level 60 still left their sentences
passing. It also read 買いました as the noun 買い, not the verb 買う. Now:

- **Every part is its own unit.** The reading of a number with a counter is written per part,
  separated by spaces: 三百円 さん びゃく えん, 七時 しち じ, 一匹 いっ ぴき. Each part must be a word
  taught by the level: a number by its reading (七 しち, not なな), a counter by its counter item
  (円, 時 じ). Sound changes are allowed: rendaku (びゃく), a small っ (いっ), よ for よん (四人 よ にん).
- **A whole word in the list** (七時, 四人 and 一匹 are dictionary entries) passes when it is taught
  by the level. When it comes later, every part must be taught. A missing part always fails.
- **A conjugated verb is its dictionary word.** A conjugated form counts as an item only when it
  ends its phrase (ください); 買いました is 買う.
- **No shared-span excuse.** Every unit must be taught by itself.
- **Negative tests.** The preview moves a word that a sentence needs to level 60, or removes it,
  or changes a reading, and checks that the sentence fails: 21 cases. They cover a late or
  missing number (三, 百, 四 よん, 七 しち) and counter (円, 歳, 人 にん, 時 じ, 冊, 匹, 月 がつ), the
  whole word 三日 at 60, a reading that no taught word has (百 もも), a reading with too few parts,
  a number + counter with no reading, the verb 買う at 60, and three controls that must still
  pass: nothing moved; 七 なな at 60 (the sentence says しち); the noun 買い at 60. The real build keeps these tests (Part A Task 4) and runs them again after the final
  placement.

**What revision 6 changes in the check (fifth review).** Revision 5 accepted wrong readings:
it allowed a sound change on any part, so 三百円 read さんひゃくえん or さんぴゃくえん, 四人 read しにん,
一匹 read いちひき and 九時 read きゅうじ all passed. Now:

- **A reviewed counter table** (`counters.py` in the preview; Part A Task 4) gives every allowed
  reading of a number + counter, with its kind: **regular** (二冊 にさつ), **change** (a sound change
  that the counting table teaches: 一匹 いっぴき, 四人 よにん, 七時 しちじ, 三百 さんびゃく), or **lexical**
  (a word of its own: 一人 ひとり, 三日 みっか, 二十歳 はたち, 一日 ついたち or いちにち). It covers 円 歳
  時 分 時間 月 人 日 匹 本 杯 冊 枚 回 個 階 年 週間 か月 台 番 度 つ 才, the numbers 1–10, round tens,
  hundreds and thousands, and 何; arabic and full-width digits too.
- The sentence data writes the **whole reading** (三百円 さんびゃくえん; spaces are ignored). The
  check compares it with the table: a wrong reading fails ("the reviewed reading is …"), and a pair
  with no reviewed rule fails ("no reviewed rule for this number and counter").
- The parts must be taught: the number words and the counter item. A **change** reading also needs
  its counter item's lesson to show the counting table (a content requirement, Part A Task 4). A
  **lexical** word must be taught as a word.
- **Tests:** the table's own self-test (61 correct readings accepted, 26 wrong ones rejected) and
  the sentence check's negative tests (the four wrong readings above, a late counter or number, a
  missing reading, spaces, and controls that must pass).

Result (revision 6): 79 of 79 sentences pass, and every negative case gives the expected result.
The sentence data already had correct readings: no sentence result changed. The fix is that the
check would now reject a wrong one. 一匹 (count objective, level 8) and 四人 (people, level 5) pass
through their parts: 一 + 匹 (level 8) and 四 + 人 にん (level 5).

**Number + counter words (revision 6, preview; decision 20 stays pending).** A word made of a
number and a counter leaves the list when the number words and the counter item predict its
reading (三人, 五時, 一枚, 何人, 二回 …). It stays when its reading is irregular (a sound change:
七時, 九時, 四人, 一匹, 一本, 一週間, 四年 …), when it is a word of its own (一人, 三日, 二十歳), a JLPT
word, a month name, or 何時, 何歳, 二階. A kept irregular word moves to its counter item's level
(七時, 九時 and 四人 at 5; 一匹, 一本, 一週間, 一ヶ月 and 四年 at 8; 一回, 一個 at 9). Two questions stay
open: the months (一月–十二月 are in neither list; only 月 がつ teaches them: add 四月, 七月, 九月, or
teach the months as a table), and the spelling of the kept words (７時 or 七時).

**Result (revision 5, after the full rebuild; historical):** 79 of 79 sentences pass, and all 21 negative
cases give the expected result. The passes are real but partly by construction: the sentence words
pin first (below), so the check mostly confirms the pins. The negative cases show that the check
catches a late or missing part. In the old placement (before the new pins), one sentence failed:
九時から五時まで働きます needed 働く, then at level 10; it now pins at level 5. The "to check"
column is empty.

**Exact levels for the first words (revision 3; revision 4 moves the numbers).** The level-1
demonstratives spread over levels 1–4, by the grammar of each level (level 1: です, か, は, の):

| Level | Words |
| ---: | --- |
| 1 | the 45 words of objective 0: これ それ あれ, 何 なん, 私 わたし, あなた, はい, いいえ, そうです, 本, 人 ひと, 一 二 三, ください, the greetings … |
| 2 | 何 なに, この その あの どの, ここ そこ あそこ どこ, どれ, 違う, ある, ない, いい, 四 (よん, also し), 五, 六, 七 (なな, also しち), 八, 九 (きゅう, also く), 十 じゅう |
| 3 | こちら そちら あちら どちら, いつ, いくら, いくつ, 一つ … 九つ, 十 とお, 時 じ (revision 7: answer 何時ですか) |
| 4 | こんな そんな あんな どんな, どう, どうして, なぜ, いかが, どなた, ゼロ |

**Which words go in, and at which level** (draft rules, my call):

- **Exact levels first, then the core.** A word with an exact level (table above) pins first, at
  that level. Then the sentence words pin, at the earlier of two levels: their level today, or
  their objective's level. (Revision 4: the exact levels came after the sentence words of all
  levels, so the kanji budget was full before 八 could pin at level 2.)
- **Group words.** A group word goes in when it is in today's levels 1–12, or when it is a JLPT N5
  word. It goes to the earlier of its level today and its objective's level.
- **One level per word.** A word in two objectives takes the earlier level (本 "book" at 1, not
  "counter" at 8).
- **Budget.** Pins may use at most **90% of the kanji slots** up to each level, and at most 110
  words in a level (45/70/90 in levels 1–3). The rest is for the rule. A word that does not fit
  stays out of the layer and comes in through the rule. In the preview, 121 group
  words did not fit; no exact-level word or sentence word missed.
- **Phrases.** The layer may hold set phrases (ありがとうございます, 一人で): the operator keeps it,
  so the phrase rule of §5.1 does not apply to it. Grammar forms still never go in.

**A pin names one word: spelling, reading and meaning** (second review, 2026-12-14).

- A sentence word means the beginner word of that spelling. The tokenizer reads 私 as わたくし,
  but the learner says わたし, so 私 in a level-1 sentence pins 私 わたし. Revision 3 pinned both
  entries at level 1.
- An exact level names a reading when the spelling has more than one: 私(わたし), 何(なに),
  何(なん), 本(ほん), 人(ひと). A bare spelling names only the beginner word of that spelling.
- A same-spelling item that stays its own word (§5.6) gets its own pin from its own group:
  本 "counter" pins at level 8 with the counters, not at level 1 with 本 "book"; 人 にん at
  level 5 with the family words.

Preview result: **479 hard-pinned words** in levels 1–10 (26 of them textbook pins), the
items that stay apart included. All 79 sentences pass (revision 5 check). The thin objectives are still the first
place to add words: food (7), ask (9) and count (15).

### 5.3 The kanji set

- The set holds every kanji that the word list needs. Then the build adds Jōyō kanji, by KANJIDIC
  frequency, until the total is about 2,000–2,100 (WaniKani: 2,102).
- A **non-Jōyō** kanji enters only when a word in the list needs it. The preview adds 56 (嘘 噂 噛
  覗 罠 …). The build report lists them for the operator to read. An N5–N2 word whose kanji is not
  in the set needs an exception (§5.1).
- A kanji that drops out of the set is retired (§5.6).
- Kanji per level stays 18, 24, 28, then 30 up to level 20. Levels 21–60 share the rest evenly.
  (My call: I tested 35 per level. With rule 3 of §5.4, the kanji count no longer limits the
  words per level, so 30 stays.)

### 5.4 Ladder changes (`_build/ladder.py`)

- **Rule 1a (kanji order):** still two phases. The JLPT N5 and N4 words, together with the
  hard-pinned words, drive the pick first. Then all other words drive it, in merged order.
  Revision 13 adds a latest level for each N5 word, as a deadline of rule 1b (§23.1).
- **Rule 1b (kanji-aware pins), new:**
  - A **hard pin** puts a word at exactly its level. The pin comes from the beginner layer, the
    textbook pins in `levels.json`, or an operator pin. Each kanji of the word gets a
    **deadline**: it must be placed at or before the pin level.
  - The kanji order places a kanji with a deadline only when the levels that are left before its
    deadline cannot hold it (earliest deadline first). The greedy pick of rule 1a fills all the
    other slots.
  - Radicals follow, because a radical files at the level of its first kanji (rule 2).
  - The build **fails** when the deadlines of a level do not fit its kanji slots. It never moves a
    hard-pinned word to a later level, and it never puts a word before its kanji.
- **Soft pins:** today's level 1–20 words that stay in the list stay in levels 1–20, with their
  kanji. This is a deadline (level 20 at the latest), not an exact level. A soft pin is dropped
  only when the kanji of levels 1–20 cannot hold it, and the build lists each one it drops.
  Preview: 566 words, none dropped (revision 13: 25 dropped to make room for N5 words, §23.1). Today's level 1–20 words that go past level 20: **9**, all of
  them formal speech that waits by rule (step 7 below; revision 3: 0, before the groups of 5). In
  revision 1 this number was 185.
- **Rule 3 (word level):** each word that is not hard-pinned has a **frequency place**. This is
  its level when the merged order is spread evenly over the slots that the hard pins leave free.
  Every separately taught item takes a slot, the items that stay apart from a merge too (§5.1,
  revision 4). The build fills the levels from level 1 up:
  1. A word can go into a level only when all its kanji are at that level or earlier, and the
     level is not before its pin.
  2. Hard-pinned words take their level first.
  3. The level then takes its **due** words (the place is reached, or the soft-pin deadline is
     reached), in merged order, up to **170**.
  4. When the level has fewer than **150** words, it fills up to 150 with the most common words
     that are not due yet but whose kanji are all taught. A kana-only word never comes before its
     place. Without this rule, the early levels fill with loanwords such as リース and シティ.
     In levels 1–10 the fill takes N5 words first, then N4 words (revision 3).
  5. Levels 1–3 take exactly their size (45, 70, 90) by the same steps, from N5 and N4 words only.
     When too few of these have their kanji taught, the most common other words fill the level
     (revision 3: without this, level 1 took やつ, ため and 何を).
  6. A kept word's kanji come from its displayed spelling (§5.1).
  7. A formal-speech word (§5.1, register) does not come before `FORMAL_SPEECH_LEVEL` (20), and at
     most 5 come in one level: the i-th (by register, then rank) waits for level 20 + i ÷ 5
     (revision 4). Preview: 30 words, 5, 5, 3, 4, 3 and 1 in levels 20–25, the rest later by
     their place.
  8. A same-spelling word waits for the first word of its spelling, by its rule (§5.1, revision 4).
  9. A word whose use a grammar point teaches waits for that point: よう waits for ように (level
     14, revision 4).

  After the fill, the build checks the beginner sentences and the same-spelling orders again,
  against the final levels: the fill can move a word that only the word list placed.

  The build fails when a level in 4–60 holds fewer or more words than its size allows (exactly
  115, 125, 135 and 145 in levels 4–7; 150–170 from level 8). It reports the words that come
  earlier than their place (most of them by step 4). The split between
  `AUTHORED_WORD_LEVELS` and `DERIVED_WORD_LEVELS` goes away.
- Rules for radicals, grammar, passages and order inside a level do not change. Passages re-file
  by rule 5 until they are regenerated.

### 5.5 Fewer radicals (`import/build_decomposition.py`)

After the top-level KanjiVG split, the build repeats this step until nothing changes:

- A part that **one or two kanji** use is replaced by its KanjiVG child parts, when all of these
  are true:
  - the children cover **every stroke** in every occurrence of that part in this kanji.
    Count the actual paths in the glyph before removing duplicates. Join numbered fragments
    of one component, including the two parts of 隼 in 準. Keep the parent if any path is
    missing, a fragment is unresolved or the split cannot be verified. The two strokes of
    𠂉 leave out the horizontal and hooked strokes of 气, so 気 stays 气 + 乂 and 汽 stays 氵 + 气.
  - the part is **not a kanji we teach** (体 stays 亻 + 本, as in WaniKani);
  - every child part has a name (one character with a meaning);
  - the kanji then has **at most 3 parts**, or **4 parts** when the replaced part is used by one
    kanji only (擁 = 扌 亠 乡 隹, as WaniKani does; 雍 goes away).

Other rules for the split (revision 14, §24, adds that each part must look like the shape in the kanji):

- `KANJI_OVERRIDES` still win. Keep actual repeats on the card, such as 林 = 木 + 木.
  Count each distinct radical only once for the split limit, lesson and prerequisite.
- Check the whole glyph before the first split too. For the three incomplete top-level
  groups, use 乞 = 𠂉 + 乙, 膝 = 月 + 桼 and 塞 = 宀 + 井 + 一 + 八 + 土. The last follows
  寒. Validate these exceptions by stroke count. A new glyph with no complete split or
  verified exception stays whole.
- Keep the parent when a child lacks a name. For instance, 降 keeps 夅 while 㐄 has no name.
- **A radical that no kanji uses is retired**, not parked at level 60. This retires 巳, ヨ and 曰.
  It also removes the 日/曰 pair from `visually_similar.py`.

The corrected preview uses **701 radicals**. Of the 817 existing records, 814 were in use.
It keeps 674 records, adds 27 and retires 143 including the three unused records. The count
is an outcome of the stroke check. 語 still becomes 言 + 五 + 口.

Run `radical_parts_test.py` in the local preview with the curriculum Python environment.
The independent reader reproduces 55 incomplete breakdowns on the archived input, including
47 incomplete nested splits, three incomplete whole glyphs and five lost fragments. The
corrected breakdowns pass the check. The 120 existing manual overrides are checked for
preservation. The nine manual entries that omit repeated components show an explicit
list of radical lessons. Their visual accuracy remains a separate editorial question.

A focused rerun with `node repro/parts_steady.mjs` used the same two Level 2 passages for
300 simulated learners per arrangement over 90 days. The median days were unchanged.
The baseline and Shopping B reached asking a price on days 52 and 25, buying on days
52 and 30, telling time on days 54 and 36, and Level 3 on day 50 in both versions.
Other historical simulations have not been repeated for the new prerequisites.

### 5.6 Migration for current learners

**Pinned baseline** (revision 5). Every comparison with today's curriculum reads one **baseline**:
a snapshot of the released curriculum (the last schema-2 release) with each item's id, slug, kind,
level, spelling, reading, meaning and dependencies, and each passage's id and question ids. The
build captures it once, from a named release commit, before it overwrites
`vocabulary/items.json` and `ladder.json`, and keeps it with that commit as a build input. The old
ids, the old levels, the merges, the replacement map, the migration tables and the old-progress
test fixture all read it. Revision 4's plan read the working files, so a second build would have
compared the new list with itself and lost the merges. A second full build must give the same word
list, ladder, registry and replacement map (a test).

**Old references** (revision 5). Today's content links to words that the build retires. The
preview counts 11 passages, 61 grammar examples and 175 examples of kept words with such a link,
and the JLPT reference names 16 retiring N5 slugs and 100 N4 slugs. `ladder.py` reads passage and
JLPT slugs as live keys, and `compile-curriculum.ts` rejects an unresolved span or link, so the
first ladder run would fail. The build therefore resolves every old reference **before** the first
ladder run, from the baseline (each of the 4,872 retiring words matches one baseline row by
spelling, meaning and level):

- a reference to a merged word goes to the kept word, when the span text still matches;
- the JLPT reference is built again from the new word list (strict matching, §5.1);
- a reference with no equivalent goes to a **draft report**. Its example or passage stays out of
  the strict build until the content project rewrites it; Studio shows the report (Part A Task
  13) without regenerating content.

Real build (23 December 2026): 11 passages, 65 grammar sentences and 138 examples of kept words had
an old link. The resolver moved 151 of the 223 links, from 16 old words, and 7 passages, 24 grammar sentences and
40 examples wait in the draft report (`_build/reports/reference-draft.json`). 旅行 and 旅行する are now
one item, so the noun alone (旅行に行く) links the word 旅行する. 電話する is now 電話, so 電話します links
電話 and する.

Release validation stays strict: gate B fails on any unresolved reference. The checked-in coverage
report holds no anime match details (§5.10).

**Retired items** (an item that the new build does not produce):

- The item retires through `id-registry.json` (`npm run compile-curriculum -- --update-registry`).
  Its id is never used again. This applies to words, kanji, radicals and passages.
- The learner's rows (SRS state, study status, history) **stay in `user.db`**. They are not
  deleted, so nothing is destroyed. If the item comes back in a later build, its id and its
  progress come back too.
- Retired items leave lessons, reviews, counts (the stage counts too: a copied merge row would
  otherwise count twice) and forecasts. §5.11 gate A makes this safe: today, old reviews for
  removed items can block real reviews.
- Backup export and sync already skip ids that the curriculum does not have, so a retired
  item's rows do not travel to other devices. This is accepted.

**Merged items** (two of today's words map to one dictionary entry). Revision 3 merges only the
same word, and keeps different words apart:

- **Merge** when the two differ only by する (電話 / 電話する) or by the kana or kanji spelling of
  one meaning (こと / 事, 入り口 / 入口, メガネ / 眼鏡, ご存知 / ご存じ). The kept word is today's
  earliest item. It keeps its id and its progress. It accepts the other spelling and meaning as
  answers. The other id retires.
- **Keep apart** when a merge would lose a distinction. Each stays its own item, with its id and
  progress, and its own place in the level sizes (§5.1), at its word's level or when its kanji
  come:
  - a different **reading**: 十 とお / じゅう, みな / みんな (revision 7: 四 し / よん, 七 しち / なな and 九 く / きゅう
    become one item with two accepted readings and merge, decision 21, §16.7);
  - different **kanji**: 速い / 早い, 上る / 登る, 始め / 初め, 張る / 貼る;
  - a different **meaning** (a different JMdict sense): 本 "book" / 本 "counter", 上げる "raise" /
    あげる "give", 掛ける "hang" / かける "make a call".
- Preview (revision 7): 70 pairs, 61 merge and 9 stay apart (revision 6: 58 and 12). In revision 2 every pair merged, and some pairs
  were wrong matches (§5.1).
- **Progress moves when only the retiring word was studied.** The curriculum ships a
  **replacement map** (old id → new id, with its kind: `merge` or `passage`). At the first start
  on the restructured curriculum, the app runs a one-time, repeat-safe step, like the level
  conversion (`convertJlptPreference`):
  - only the retiring word has an SRS row or a study status → the step copies them to the kept
    id;
  - both have rows → the kept word's rows stay as they are;
  - the retiring word's rows stay in `user.db`, as for every retired item.

  (Revision 13: §23.3 holds the current rule, with its known limit.) The copy is the same on every device, so a sync sees the same row content (no conflict). This
  happens mostly inside the active level (both words at one level, such as 勉強 / 勉強する at level
  9), because the kept word is the earlier one.
- **Only the kana form was studied** (revision 5). Six merges add kanji to the word that the
  learner studied (メガネ → 眼鏡, こと → 事 …). A review needs every kanji of the word started or
  Known (`requires`). The copied row stays, but the item stays out of reviews until its kanji are
  started by their own lessons, as for any word whose kanji are not started. The step never writes
  kanji progress. The kanji come as lessons at their level; when they are below the active level,
  they come first in the catch-up share, because a started word needs them. Then the item comes
  back to reviews with the copied progress. The same holds after a restore and after a sync (gate
  A test 5).
- **Passage credit** needs a nonempty list of old question ids in the replacement map. A
  replacement with no old questions gives no credit.
- **Old backups and sync files** (revision 4). A backup or a sync file keys its rows by slug. A new
  phone with only the schema-3 curriculum does not know a retired slug, so today it drops those
  rows before the step above can copy them. The replacement map therefore holds the old slug, and
  restore, sync and export read the old slugs of merged words as known items (under their old ids),
  and the old passage and question ids as known passages. Then the step copies the rows, a passed
  passage stays passed, and an export still holds the old rows for an old device.
- **One transaction owner for restore** (revision 5). Restore already runs in one transaction
  (`restoreBackup.ts`). The merge step has an inner operation that runs inside the caller's
  transaction, and a wrapper with its own transaction for the first start. A restore runs the
  inner operation inside its own transaction, so a failure in the step rolls back the whole
  restore (a test). The typed replacement lookup returns the old slug too.

**Moved items** (same id, new level):

- Progress stays. Completed levels stay completed (`completed_levels`). The active level stays the
  same number.
- A started item that moves above the learner's level stays in reviews.
- A review needs the word's kanji started (`requires`). So the build checks that **no kept word
  gets a kanji that its old spelling did not have** (gate B). Then no started word drops out of
  reviews. Preview: 0 such words for a learner at any level. A kanji whose radicals change is not
  affected: radicals gate lessons only (`builds_on`).
- An unstarted item that moves above the learner's level leaves the lesson pool until the learner
  gets to its level.
- The active level's kanji can change, and the level gate counts the new set. In the preview, a
  learner at level 10 has started 9 of the 30 kanji of level 10. At level 20, the number is 25 of
  30.

**Catch-up lessons** (new or moved items below the learner's active level, not started):

- They come as normal lessons. The lesson order is by level, so they come first in their type.
- **Problem:** today's lesson mix gives slots to each type by its count of unstarted items. So
  1,700 catch-up words would take almost all the slots, and the learner would get about one kanji
  lesson a day. Level-ups would stop.
- **Rule** (operator, 2026-12-14): catch-up items take **at most a share** of each day's lesson
  items. The share is an **internal setting**, `CATCH_UP_LESSON_SHARE = 0.5` in
  `config/constants.ts`. It is not a learner setting. The other half follows today's rules for the
  active level. The type mix is calculated only from the active level's items, so catch-up words
  never take the kanji slots. When the active level has nothing ready (its items wait for Guru),
  catch-up items may use the rest of the day's lessons, so no day is lost.
- **The share is per day, not per lesson** (revision 4). A per-lesson `floor(size × 0.5)` gives
  2 + 2 + 2 + 2 + 0 = 8 of 21 with the default 5-item lessons, and 0 for ever with 1-item lessons.
  So a lesson gets `floor((started today + size) × 0.5) − floor(started today × 0.5)` catch-up
  items. Over a day this adds up to half of the items started, for any lesson size: 2, 3, 2, 3, 0
  with 5-item lessons (10 of 21). "Started today" is the existing `daily_lesson_log` count, which
  sync already shares between devices, so the rule needs no new stored value.
- **Priority** (revision 3). Inside the day's lessons:
  1. Parts below the level that an active-level kanji or word needs (`lowerLevelPart`, D3) come
     first, as today. They count as active-level work, not as catch-up.
  2. Then, inside the catch-up share: the words of the active level's **test passages** that the
     learner has not started, because a passage can be taken only when all its words are learned
     (`canTakePassageAsTest`), and the radicals and kanji that these words need. The kanji that a
     started word needs come here too (a merged kana word, below; revision 5).
  3. Then the other catch-up items, by level, then by order inside the level.
- **Skip known words.** Browse gets a filter, "Below your level, not started", that lists the
  catch-up items (the app cannot tell an added item from a left-over one, so the label says what
  it shows). Each item page already has the "Known" control (`StudyStatusControl`). Revision 3 adds
  **"Mark all as Known"** on that filtered list: the learner can narrow the list (type, level,
  search) first. A confirm sheet (not a system alert) shows the count. One transaction writes
  `known` for every listed item that is not started. Each item can go back with its own control. A
  known item counts as passed and leaves the lesson pool.
- **Safe bulk write** (revision 5). Inside the transaction, the app reads each listed item's status
  again and writes `known` only when the item is still not started and not known. An item that a
  sync or a lesson started while the sheet was open is skipped (today's helper would overwrite
  it). The app then shows the real count ("298 marked Known; 2 were started meanwhile").
- **The same list in both places** (revision 5). The filter lists every item below the active
  level that is not started, so it also holds the parts that active-level items need (D3). At
  level 5 it lists 220 items, of which 183 are under the catch-up quota and 37 are D3 parts. The
  simulation of "all marked Known" now marks the 220, as the button does (revision 4 marked 183).

**Revision 7 numbers** are in §16.1 (20 learners per level).

**Revision 6 numbers (historical: the √p engine, §16.1)** (the shared engine of §5.2 with the Part B Task 6 catch-up share 0.5; Steady,
5-item lessons, median of 5 runs; every item the learner started on today's list begins as a mature
card, due over the next 30 days; prompts = review cards a day over days 1–30):

| Level L | Catch-up items | Catch-up a day, days 1–30 | Day the last one starts | Next level-up, day: with catch-up / all Known | Prompts a day, days 1–30: with catch-up / all Known |
| ---: | ---: | ---: | ---: | --- | --- |
| 5 | 220 | 6.2 | 34 | 26 / 15 | 123 / 87 |
| 10 | 746 | 12.2 | 79 | 26 / 16 | 183 / 121 |
| 15 | 1,292 | 11.1 | 110 | 22 / 15 | 230 / 163 |
| 20 | 1,676 | 11 | 156 | 7 / 3 | 273 / 181 |
| 30 | 2,506 | 10.9 | 207 | 13 / 7 | 414 / 318 |

- Catch-up delays the next level-up by 7–11 days at levels 5–15 (revision 5 said 0–5); "all Known"
  removes most of the delay.
- Most of the prompts are the learner's own existing cards, due over the first 30 days; the
  catch-up lessons add the rest. The simulation does not compare with a learner who stays on
  today's list.

**Historical (revision 5, replaced):** the table below came from revision 5's `sim.mjs` (one card
per item, the level test passed at once, a failed item recovered the same day).

What a learner gets (preview; a learner at level L who has started everything below L). Revision 3
divided the catch-up total by 10.5 a day. Revision 4 simulates it (`sim.mjs`; revision 5: median of
9 runs, the lesson-day fix of §6.2, and "all Known" marks the whole Browse list):
Steady, 21 lessons a day in 5-item lessons, the per-day share above, the learner's started items
due over the next 30 days, and catch-up words that wait for their kanji like any word.

| Level L | Catch-up items (Browse list) | Under the quota | Catch-up a day, days 1–30 | Day the last one starts | Next level-up, day: with catch-up / all marked Known | Started items that retire | of which merged | Started items that move to L or later |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 5 | 220 | 183 | 8.2 | 24 | 14 / 9 | 3 | 0 | 57 |
| 10 | 746 | 737 | 10 | 81 | 7 / 8 | 21 | 5 | 90 |
| 15 | 1,292 | 1,273 | 10 | 124 | 7 / 5 | 43 | 8 | 207 |
| 20 | 1,675 | 1,672 | 10 | 161 | 2 / 2 | 137 | 11 | 115 |
| 30 | 2,510 | 2,500 | 10 | 242 | 5 / 4 | 653 | 38 | 547 |
| 45 | 3,421 | — | — | — | — | 2,435 | 54 | 884 |

- Catch-up gets 10 items a day once it is ready (at level 5, some days have none ready: 8.2).
  "Mark all as Known" removes it at once.
- Level-ups do not stop. At level 5, catch-up delays the next level-up by 5 days (day 14 against
  day 9). At levels 10 and above the difference is within the noise of the simulation (one or two
  days either way): the level's kanji are active work, and at levels 20 and 30 most of them are
  started already.
- "Under the quota" leaves out the parts that an active-level item needs (D3): they are active
  work. The Browse list holds them too, so "all marked Known" marks the whole list, as the button
  does (revision 4 marked only the 183).

Above level 20, many started items retire, because levels 21–60 change the most (the newspaper
words go). A learner can be at any level, so each row above is **a scenario, not a maximum**. Count
the learners at each level again before the release; the counts stay out of the repository.

**Passages.** A passage that is regenerated gets a new slug and a new id (operator, 2026-12-14).
The old passage retires, as above, and the learner sees the new one as unread. A passage that is
not regenerated keeps its id and its progress. The replacement map links the old passage to the
new one, so **level-test progress** survives:

- answers to a kept passage stay;
- a passed passage that is regenerated counts as passed: the level test counts a passage as passed
  when the learner passed the passage that it replaces;
- a partly answered passage that is regenerated starts again (its questions are new);
- a completed level stays completed, even when all its passages change.

**New learners** (revision 3). A first install of the new app gets no notice, no catch-up and no
migration step: there is nothing to migrate. Only a device that had a schema-2 curriculum and a
finished onboarding gets the notice (§5.9).

### 5.7 Keep / regenerate marks

After the skeleton is built, a check gives one mark, with its reason, to every item that has
content:

| Mark | When |
| --- | --- |
| new | The item did not exist before. |
| regenerate — parts | A kanji's parts changed (§5.5). |
| regenerate — wrong part | A kanji mnemonic names a part that the kanji does not have (the 語 case). |
| regenerate — later word | An example sentence, grammar example or passage uses a word or kanji from a later level than its own. |
| regenerate — later pointer | A reading mnemonic points to a word that now comes after it. |
| regenerate — retired link | It links to a retired item (§5.6). |
| keep | None of the above. |

- **During this project and the content project**, the checks for "later word" and "retired link"
  give a mark, not a failure. So the build stays green, and CI can run `generate.py` (my call).
  **At the release**, they are gates (§5.11 gate B): every count must be zero.
- The "wrong part" check also becomes a permanent check for new kanji mnemonics: every `<radical>`
  tag must name one of the kanji's own parts.
- The marks are the work list for the content project. The builder chooses where to store them,
  but Studio must be able to show and filter them.

Preview numbers (the work list's size):

| Content | Total | Links a retired word | Uses a later word, or moves up |
| --- | ---: | ---: | ---: |
| Passages | 60 | 11 | 29 move to a later level |
| Grammar example sentences | 1,554 | 61 | 165 |
| Word example sentences (words that stay) | 3,452 | 175 | 1,439 |

Numbers of the real build (24 December 2026, `reports/content_marks.py`). A link to a merged word now
goes to the word that keeps it, so fewer items link a word that left:

| Content | Total | Waits in the draft (links a word that left) | Uses a later word, or moves up |
| --- | ---: | ---: | ---: |
| Passages | 60 | 7 | 15 move to a later level; none is below its words |
| Grammar example sentences | 1,554 | 24 | 113 (92 of them in levels 1–20) |
| Word example sentences (words that stay) | 3,389 | 40 | 1,259 |

Kanji: 58 have other parts and 96 name a part that they do not have (103 kanji together). Cards with a
changed meaning: 5 words and 12 radicals. Reading notes that point to a later word: 14. Counters with
no counting table: 17. Starter words with other words in their examples: 9 of 10 (そうです is new).

Levels 1–10 hold 1,184 words. 305 of them are new, with no content. 596 move down from later
levels and have content that needs the "later word" check. All passages in levels 1–20 are
planned for regeneration (decision 8).

### 5.8 Review in Curriculum Studio

Curriculum Studio (`npm run studio`, http://localhost:4701) already has two pages that the review
uses:

- a **Levels** page: all items of one level, grouped by type;
- **Content** tables: one per type, with filters.

The build writes the normal `items.json` files, so Studio shows the new list with no extra page.

Add to Studio:

- the **mark** (§5.7), as a column and a filter, on the Content tables and the Levels page;
- the **source** of each word (JLPT level, subtitle rank, beginner layer and its objective, soft
  pin, or operator override), as a column and a filter;
- the **beginner layer**, by objective, with its sentences, their pass/fail and the matches to
  check, where the operator can change its words;
- the **N5–N2 exceptions** and the unmatched JLPT rows, counted apart, each with its proposal and
  its decision (pending until the operator decides it);
- the **merge table** (§5.6): merged pairs and the pairs that stay apart;
- the **same-spelling table** (§5.1) with each spelling's four decisions (placement, order,
  shared answers, the meaning on each card), the accepted answers, the open spellings, each cue
  with its check, and the items that still need a cue;
- the **draft report** of old references (§5.6), without regenerating content;
- the **starter words** (§5.2), in order;
- the **reading and register** of each word: the short label on its card and as a column, the full
  note in its details; a moved word shows "from L6" (its old level);
- the **retired** items of this change, as a list, so the operator can see what left;
- the **coverage reports** of §5.10.

### 5.9 One-time notice in the app

- A Home modal shows **once per device, to every current learner**, at the first Home visit after
  the restructured curriculum is installed. It uses the same method as the level-change notice
  (`dashboard.tsx`), with its own preference, `word_list_notice`, that goes from `pending` to
  `seen`. It is a **device-only** preference (not in the synced preference keys), because the
  trigger is per device. Revision 2 reused `level_change_notice`; that does not work, because a
  learner who saw the level change already has `seen`.
- Text (to be finalised in the build, in plain English): "We updated the word list. You may get
  lessons for new words below your level. Mark words 'Known' to skip them, one at a time or all
  at once in Browse. Some words in levels 11–20 do not have mnemonics yet. They show 'Meaning
  mnemonic coming soon'." (The app already shows this placeholder; there is no new mark.)
- The trigger: the app replaces an installed **schema 2** curriculum with its schema 3 seed
  (§5.11), and the learner finished onboarding. A new install gets no notice (§5.6). A curriculum
  release from `main` (schema 2) can never trigger it.

### 5.10 Coverage checks

Each check is a report that the build writes. A check never picks words. The operator reads the
report and, if a gap matters, adds words through the overrides.

| Check | Source | What it reports |
| --- | --- | --- |
| Strict JLPT | tanos rows (§5.1) | Per JLPT level: rows, grammar, unmatched, words, in list, strict coverage, sense ties; the unmatched list. |
| Content-word exposure | Tatoeba Japanese sentences (`curriculum/_build/data/jpn_sentences.tsv.bz2`, already fetched; CC BY 2.0 FR) | Per level L: share of content-word tokens whose word is taught by L, and share of sentences in which every content word is taught; the most frequent missing words. |
| Anime | The Jiten anime list (local only, decision 14; see below) | Per level L: share of the top 1,000 / 5,000 / 10,000 anime content words that is taught by L; the most frequent missing common words. |
| WaniKani | `.workbench/wanikani-compare/` (local) | Every common WaniKani word that is missing, with its reason. |

**Exposure is not comprehension** (revision 3). The check counts content-word tokens (no
particles, auxiliaries, names or numbers) whose word the app teaches by level L. It ignores
grammar, conjugation, particles and word sense, and it treats every taught word as known. So it
measures what the word list exposes the learner to. It does not say what the learner understands.

Content-word exposure, measured in the preview on 248,773 sentences (now → preview):

| By level | Content-word exposure | Sentences with every content word taught |
| ---: | ---: | ---: |
| 10 | 48% → 64% | 6% → 16% |
| 20 | 61% → 76% | 16% → 32% |
| 30 | 71% → 85% | 23% → 48% |
| 60 | 81% → 93% | 38% → 72% |

A kanji spelling counts as the beginner word of that spelling, as in the sentence check (§5.2):
unidic reads 私 as わたくし, but a learner reads it as わたし (second review).

The most frequent missing words are mostly grammar (そう, はず, より, らしい). The others are
candidates for the overrides (サッカー, コート, 早起き, 年上, 休日).

**Anime source** (decision 14, operator 2026-12-14). The check uses the **Jiten anime list**: word
ranks from the Japanese subtitles of 3,927 anime (jiten.moe), licence CC BY-SA 4.0. Like the
WaniKani data, the list stays **local and private**: it is never checked in and never ships, and
only the report numbers are used.

- Downloaded on 2026-12-14 to `.workbench/anime-freq/jiten_anime_freq.csv` (7.1 MB, 214,113
  lines), through the site's own "CSV" button. The site's download API refuses scripts (HTTP 418),
  so the build cannot fetch it: the operator downloads it by hand into
  `curriculum/_build/data/jiten_anime_freq.csv` (gitignored).
- Header `Word,Form,Rank`: the spelling, the kana reading and a rank. There are **ranks only, no
  counts**, so the check reports a share of the top words, not a share of word use. Some
  (spelling, reading) pairs appear twice with two ranks (魔王 まおう 4,501 and 51,934); the check
  keeps the first. Examples: 私 わたし 27, 何 なに 32, 人 ひと 81, 何 なん 256, 日本 1,258, 人 にん
  1,275, 勇者 4,125, 魔王 4,501.
- The check maps each row to a list word or a JMdict entry by spelling and reading, content words
  only. Jiten can name the wrong entry for a kana token (藻 for the particle も, 射る for いる), so
  of the spelling's entries and the kana entries of the reading, it takes the one with the most
  subtitle use.

Share of the top anime content words taught by level L (preview, ramp B; now → preview):

| By level | Top 1,000 | Top 5,000 | Top 10,000 |
| ---: | ---: | ---: | ---: |
| 10 | 21.0% → 45.6% | 6.6% → 16.9% | 3.5% → 9.2% |
| 20 | 40.9% → 67.1% | 15.7% → 34.9% | 8.8% → 20.5% |
| 30 | 56.3% → 84.1% | 29.3% → 51.2% | 18.5% → 31.2% |
| 60 | 68.8% → 94.9% | 51.9% → 79.3% | 40.3% → 56.9% |

The new list teaches far more of the anime words at every level. The most frequent missing common
words are mostly interjections and casual forms (そっか, よし, ふん, チェッ, あいつら, こいつら),
which casual-speech grammar teaches later (§3), grammar (だろう, でしょう), a few wrong matches
(藻 for も), and a few candidates for the overrides. The table of missing words is a
work list for the operator, not an input.

The facts that chose the source (2026-12-14, web pages only):

| | jpdb, MarvNC list | jpdb, Kuuuube list (v2.2) | Jiten, Anime list |
| --- | --- | --- | --- |
| Source | most of the jpdb.io corpus, exported through a deck userscript | "scraped from JPDB's enormous corpus of Japanese media" | Japanese subtitles of 3,927 anime (jiten.moe; the site has 20,055 titles) |
| Usage terms | no licence stated; jpdb.io's terms call automated access ("scraping") abuse | no licence stated; built by scraping jpdb | lists are **CC BY-SA 4.0** |
| Anime apart from other media? | no: one mixed list | no: one mixed list | **yes**: anime only |

The WaniKani check stays local: `.workbench/wanikani-compare/gen.py` runs again against the new
list. Its page lists every common WaniKani word that is still missing, with its reason. The
reasons stay local, because they come from WaniKani data. The operator may add a word to the
overrides by their own judgement. The overrides never take WaniKani words in bulk.

### 5.11 Release

- **Schema 3** (operator, 2026-12-14). The release raises `CURRICULUM_SCHEMA_VERSION` and
  `REQUIRED_CURRICULUM_SCHEMA_VERSION` to 3. The DDL changes too (revision 3):
  - `curriculum_metadata.schema_version` (new column): the schema of this file;
  - `item_replacements (old_id, new_id, kind, old_slug, old_question_ids)` (new table): the
    replacement map of §5.6, with the old slug so that old backups and sync files still map
    (revision 4);
  - `items.review_cue`, `items.register_label`, `items.register_note` (new columns, words only): the
    review prompts of §5.1 (revision 4);
  - `items.prompt_group`, `items.shared_answers` (new columns, words only; revision 5): the group
    of items that can show the same prompt, and the answer types that the group shares; the cue
    keeps its readings for furigana (the builder chooses the form);
  - `items.starter_order` (new column, words only; revision 5): 1–10 for the starter words of
    §5.2, else empty.
  - Reason: an old app does not have the gate A fix, and the new word list would break its review
    queue. An app reads only `s<its schema>/manifest.json` (`docs/curriculum-releases.md`), so
    old apps stay on schema 2 with today's curriculum. They can still get content fixes from
    `main`.
  - The ladder used the same path from schema 1 to 2.
  - The app update bundles the restructured curriculum as its seed and has the gate A fix, the
    catch-up rule and the notice. The web app deploys at the same time.
  - Then the operator signs and publishes the first `s3` release.
  - **Release scripts** (revision 4). `scripts/curriculum-release.ts` checks the shape of the file
    that it signs, and knows only schemas 1 and 2 today. It gets a schema-3 shape (the new columns,
    the table and `schema_version = 3`), and the schema-2 shape rejects a schema-3 file, so a content
    fix for old apps (`--schema 2 --seed <a db compiled on main>`) can never ship the new word
    list. Tests cover both scripts' pure parts; the operator runs `release-curriculum.ts --dry-run`
    once for `s3`, because it needs the signing key.
- **Schema check at install** (revision 3). Today the app replaces the installed curriculum with
  its seed only when the seed's version number is higher (`bundledSeedIsNewer` in `database.ts`).
  But `main` and this branch raise the same counter (`curriculum/metadata.json`). So a device can
  hold a schema-2 curriculum (from an `s2` release) whose version is equal to or higher than the
  new app's schema-3 seed. The new app would then keep the old word list, show no notice, and
  never install an `s3` release with a lower version. The fix:
  - the app reads the installed file's `schema_version` (a file without the column is schema 2);
  - it replaces the installed curriculum with its seed when that schema differs from
    `REQUIRED_CURRICULUM_SCHEMA_VERSION`, whatever the version number;
  - an OTA download is accepted only when its `schema_version` equals the required schema (today
    only the manifest path holds the schema).
- **Content gate:**
  - levels 1–10 have all their content (mnemonics, examples, passages), reviewed;
  - every level 2–20 has its test passages;
  - **every grammar sentence in levels 1–20 uses only words at or below its point's level**
    (operator, 2026-12-13);
  - levels 11–20 may have words without mnemonics or examples, with the "Meaning mnemonic coming
    soon" placeholder and the notice.
- **Gate A: review-queue compatibility** (mandatory). The problem today:
  - `getDueSrsStates` reads the 100 oldest due rows from `user.db` and does not check the
    curriculum. `useReviewQueue` then skips each row that has no curriculum item.
  - A retired item is never reviewed again, so it stays "due" for ever, and it is always among the
    oldest rows. A learner with 100 or more of these gets an **empty review session**, while Home
    shows reviews ready.
  - `lessonPlan.ts` counts the same rows as review backlog, so it also **cuts the learner's daily
    lessons** (the cut starts at 50 due).

  The fix: every due-review query (`getDueSrsStates`, `getDueItemIds`, the forecast and the
  backlog count) and the stage counts (`getSrsStageCounts`; revision 5) read only the rows of
  items that the installed curriculum has. The query joins
  the attached curriculum `items` table. The rows stay in `user.db` (§5.6). The gate passes when
  these tests pass:
  1. **Retired rows:** 150 due rows of retired ids and 10 live due rows: the session serves the
     10, Home shows 10, the stage counts hold only live items, and the lesson allowance and the
     planned lesson items are not cut (revision 5: the test reads the returned allowance and
     plan, because the planner returns no due count).
  2. **Upgrade test:** a `user.db` fixture of a learner at level 15 on today's curriculum, opened
     with the new `curriculum.db`:
     - no error;
     - every kept id keeps its SRS row;
     - completed levels and the active level stay;
     - catch-up lessons appear, and they take at most the catch-up share of the day's lessons;
     - the review queue builds;
     - the level gate counts the new kanji of the active level.
  3. **Partial level-test progress** (revision 3), on the same fixture:
     - correct answers to a kept passage of the active level stay, and still count;
     - a passed passage that is regenerated counts as passed (replacement map);
     - a partly answered passage that is regenerated starts again, with no error;
     - a completed level stays completed when all its passages change.
  4. **Changed prerequisites** (revision 3):
     - a started kanji whose radicals change stays in reviews; its new radical comes as a lesson
       before any unstarted kanji that needs it;
     - every started word stays servable (no kept word gains a kanji; gate B);
     - an unstarted word whose kanji move above the active level leaves the lesson pool, with no
       error, until its kanji are taught.
  5. **Merges** (revision 3): only the retiring word started → its SRS row and study status are
     copied to the kept id; both started → the kept rows stay; neither → nothing changes; a second
     run changes nothing; two devices that run the step produce the same row content. **Only the
     kana form studied** (revision 5; メガネ → 眼鏡): the copied item is not served while 眼 and
     鏡 are not started, no kanji row is written, and after their lessons the item is served with
     the copied state; the same after a restore and after a sync.
  6. **New learner** (revision 3): a first install with the schema-3 seed gets no notice, no
     catch-up and no migration step, and level 1 lessons start as normal.
  7. **Schema-2 installs with an equal or higher version** (revision 3): a device that holds a
     schema-2 curriculum (bundled or OTA) whose version is equal to or higher than the schema-3
     seed's version opens the new app → the app installs the seed, shows the notice once, runs the
     migration step, and later accepts an `s3` release with a higher version. It never requests
     an `s2` manifest. A downloaded file with the wrong `schema_version` is rejected.
  8. **Catch-up rule** (revision 3; revision 4 counts the day): with 1,700 catch-up words and an
     active level with ready kanji, catch-up items take at most `CATCH_UP_LESSON_SHARE` of the
     day's lessons: a day of 21 one-item lessons, of 5-item lessons, or one 21-item lesson gives
     10 catch-up items; the kanji slots stay; the active level's test-passage words come first in the catch-up share; with nothing
     ready in the active level, catch-up fills the lesson. Revision 5 adds three cases on the real
     planner: active work available, active work used up, and a partial day (a lesson closed after
     2 items). "Mark all as Known" on 300 items writes 300 `known` rows in one transaction, and
     they leave the lesson pool. **Changed while the sheet is open** (revision 5): when a sync or a
     lesson starts 2 of the 300 before the write, the write skips them and returns 298.
  9. A backup export and restore, and a sync, of the upgrade fixture work with no error.
     **Old progress on a new phone** (revision 4): a backup made on a schema-2 device, restored on
     a fresh schema-3 install, keeps the rows of a merged-away word (they land under the old id,
     and the merge step copies them to the kept word) and the answers of a regenerated passage
     (it still counts as passed). The same holds for a sync file from a schema-2 device. An export
     after that still holds the old-slug rows, so the old device still reads them. Today these rows
     are dropped as unknown ids. **Rollback** (revision 5): when the merge step fails inside a
     restore, the restore rolls back as a whole and `user.db` is as before. A passage replacement
     with an empty old question list gives no credit.
  10. **Same-spelling review prompts** (revision 4; revision 5 rules; revision 7 cues): for 何 なに and なん with
     their cues (【何】を食べますか, これは【何】ですか), "what" is correct on both cards, and the other reading
     is a retry with no grade. 四 is one item (revision 7): "four", よん and し are correct on its cards. For 一日
     (cues 【一日】、二日 and 【一日】八時間), the other word's meaning or reading is a retry with no
     grade, on both cards. For 本, the cues これは【本】です and ペンを二【本】 in one mixed session,
     after both items are studied: the other word's meaning is a retry with no grade. A retry never
     changes an SRS row. For あめ "candy" (a kana exception word) and 雨 あめ "rain", linked by
     `prompt_group`, "rain" on the candy card is a retry. No card shows "(alt)". The register label
     is visible text on the card.
  11. **First session** (revision 5; revision 6 order): on an empty device the first lesson is the
     first five starter words, in order (こんにちは, はじめまして, よろしく, ありがとう, すみません), and
     with 1- or 3-item lessons the first one or three; the other
     starter words are ready at level 1 with no started kanji; kanji still wait for their radicals,
     and grammar for 10 started words. A device that has started any item gets today's first
     lesson rules.
  12. **Second build** (revision 5): two full builds in a row, with a nonempty passage replacement
     from the content project, give the same word list, ladder, registry and replacement map. The
     old-progress fixture is made from the baseline before the build overwrites the old data. It
     uses a synthetic replaced passage until reviewed content supplies a real one; gate A runs
     again on the release candidate.
- **Gate B: link integrity** (mandatory). The build fails when any of these is not zero:
  - word spans, `vocabulary_slugs` and grammar links in passages, grammar examples and word
    examples that point to a missing or retired item (word spans fail today with "Unresolved";
    the build adds the same check for the other links);
  - grammar sentences in levels 1–20 that use a word above their point's level;
  - passages whose level is below one of their words or grammar points;
  - kept words whose displayed spelling has a kanji that their old spelling did not have
    (revision 3: such a word would leave the learner's reviews);
  - beginner-layer sentences that do not pass (§5.2), and N5–N2 words that are missing with no
    exception (§5.1);
  - exception decisions that are still pending (§5.1, decision 15);
  - same-spelling pin conflicts and broken orders (§5.1);
  - a level whose word count differs between the word list, the ladder, `vocabulary/items.json` and
    the compiled curriculum (§5.1, revision 4);
  - an item of a prompt group whose answers are not all shared, at any level, without a review
    cue, or with a cue that fails its check (§5.1, revision 5);
  - a same-spelling placement that is still `open` (§5.1);
  - an old reference that is not resolved (§5.6). The draft report is for editing; it does not
    let a release pass.

  The gate also needs the upgrade fixture of gate A to show that a kept passage keeps its read
  state, and that a retired passage leaves Browse with no error.
- Old mobile apps keep today's curriculum until the learner updates the app, so they never meet
  retired ids in their review queue.
- **Branch** (my call, as the ladder did): this project and the content project stay on branch
  `curriculum/cleanup` until the release. Merge `main` into it about once a week, and rebuild the
  generated files after each merge; never merge them by hand. Content fixes for current learners
  still release from `main` while this work continues.

### 5.12 Preview (throwaway, 2026-12-14)

The preview is in `.workbench/level-preview/` (local only, not in git). Run
`LEVEL_SIZES=flat gen.py`, `LEVEL_SIZES=ramp gen.py`, `gen.py` (ramp B, the default), then
`repro/run_sims.sh` (revision 7: the engine tests, `starter_sizes.mjs`, `milestones.mjs`,
`answers.mjs`, `sim.mjs` and `firstmonth.mjs`; do not run `gen.py` while they run, because it rewrites
the curriculum files that they read), then `gen.py` again (with `curriculum/_build/.venv/bin/python`). `appcore/build.sh` bundles
the app's pure functions from `mobile/src` (unchanged) for the simulations. The scripts build `preview.html`. They
use test code that follows this design:

- the strict JLPT matching and the merged list (§5.1);
- the beginner layer, its sentences (`objective_sentences.py`), and hard and soft pins (§5.2, §5.4);
- the displayed spelling, the grammar-form rules and the merge review (§5.1, §5.6);
- the ladder's own kanji pick, with deadlines (§5.4);
- the radical rule (§5.5).

The page shows:

- a new learner's first month (revision 7: 300 learners, paired differences): alternatives A–E,
  recall and missed days, the day each sentence word is met and each objective is started, the first
  lessons in order, and 1-, 3- and 5-item lessons;
- (revision 7) practical milestones and days without new lessons: each milestone at three stages,
  for three paces, against revision 6; the prerequisites of each milestone; the no-lesson options;
- (revision 7) the levels 1–3 before/after list, the levels 4–10 exclusions and questionable words,
  the JLPT equivalence table, the multi-reading items and the four migration cases;
- a review section (revisions 6 and 7): the starter cards and the example check, the same-spelling answer
  recount, the fuzzy cases, sample review cards, the 50 default and 4 open spellings one by one,
  the 四 / 七 / 九 / 昨夜 options, the 18 cue drafts, the level 1–2 cues, and the levels 1–10
  profile and review;
- totals and JLPT timing;
- items per level (now, preview, WaniKani);
- a level browser with radical / kanji / vocabulary filters and new / moved / same-level marks;
  each word card shows its reading, its card meaning (no "(alt)") and, when JMdict tags one, its
  register; a word with a draft review cue shows the cue;
- the retired items and the non-Jōyō kanji that come in;
- the design checks: the beginner layer and its sentences, strict JLPT coverage, the N5–N2
  exceptions and the unmatched rows, migration per learner level, the merges, content links,
  content-word exposure, the anime check, the workload simulation with catch-up, the level sizes
  at equal study days, the words with the same spelling (four decisions, accepted answers, cue
  and cue check), and the sentence check's negative tests.

Other scripts:

- `count_subs.py` counts the subtitle text.
- `count_tatoeba.py` tokenizes the Tatoeba sentences.
- `simcore.mjs` is the one simulation engine (revision 6): it runs the app's own functions.
  `firstmonth.mjs`, `starter_sizes.mjs` and `sim.mjs` (one year, catch-up) use it.
  `first_week.mjs` (revision 5's port of the planner) is retired.
- `counters.py` is the reviewed counter table, with its self-test (`python3 counters.py`).
- `answers.mjs` runs the same-spelling answers through the app's answer functions.
- `review_notes.py` holds the hand-written review content (starter cards, spelling review, cue
  review, levels 1–10 review, the multi-reading items, the migration cases, the no-lesson
  options); `r7_tables.py` turns it and the simulation results into tables (revision 7;
  `r6_tables.py` is historical and no longer runs).
- (revision 7) `coverage_rules.py` holds the coverage rule and the equivalences; its tests are
  `coverage_rules_test.py`. `simcore.test.mjs` tests the engine (`node --test simcore.test.mjs`).
  `milestones.py` holds the milestones and `milestones.mjs` simulates them. `repro/` holds the
  reproduction of the review's numbers and the helper scripts.

Key numbers (test numbers, not the real build):

- The corrected preview has 701 radicals, 2,050 kanji and 8,994 words. The 9 of today's words that stay apart from a
  merge (§5.6; revision 6: 12) are among the 8,994, and the level browser, the charts and the simulation all count
  them. Retired (revision 5, historical): about 4,874 words (most from levels 21–60), 179 radicals and 52 kanji.
- 90% of **all** the JLPT words of a list are taught by level: N5 20, N4 25, N3 40, N2 43; N1
  never (80% coverage). Today never reaches 90% of any list: it has 593 of 704 N5 words (84%) and
  733 of 1,681 N2 words (44%). Revision 2 printed "now 22" for N5, because it counted only the
  words that the app has.
- Words per level: 45, 70, 90, 115, 125, 135, 145, then 150 in most of levels 8–45, 170 in levels
  46–59 and 169 in level 60.
- Today's level 1–20 kanji: 130 stay at the same level, 221 move earlier, 222 move later but stay
  in levels 1–20, and 7 move past level 20.
- Formal speech: 30 words (revision 6: 28), at most 5 a level from level 20 (§5.1). Same spelling
  (revision 6, historical): 112 spellings, 239 words, 231 words need a cue, 21 drafts pass (§5.1).
  Beginner sentences (revision 6): 79 of 79 pass.
- Revision 6 totals (historical): 664 radicals, 2,050 kanji, 8,994 words; retired 4,888 words, 179
  radicals and 53 kanji; N1 coverage 2,128 rows by the same-spelling rule (2,123 real: below the
  target). Formal speech: 28 words.
- **Revision 7 totals:** 664 radicals, 2,050 kanji, 8,994 words; retired 4,885 words, 179 radicals
  and 53 kanji; coverage (meaning-aware) N5 702/704, N4 650/651, N3 2,046/2,056, N2 1,663/1,681, N1
  2,168 (target 2,126); same spelling: 114 spellings, 243 words, 243 need a cue, 25 drafts pass, 0
  pin conflicts, 0 broken orders; beginner sentences 82 of 82 pass, 32 of 32 negative cases as
  expected; formal speech 30 words. Every simulation figure is in §16.1.
- **Revision 8 totals:** 664 radicals, 2,050 kanji, 8,994 words; retired 4,869 words, 179 radicals and 53
  kanji; late share 0.70; JLPT credited / denominator N5 700/705, N4 644/651, N3 2,023/2,064, N2 1,650/1,702, N1
  2,160/2,666 (target 2,132.8); merges 61, 9 stay apart; beginner sentences 82 of 82, negative cases 32 of 32;
  every level 1–3 cue passes. Every revision 8 figure is in §17.

**Part A build (24 December 2026).** The numbers above are from the preview at each revision. This table is
the real build in `curriculum/`. The word list and the levels equal the approved preview (revision 16).

| Figure | Real build | Before (released app) |
| --- | ---: | ---: |
| Radicals | 704 (142 retire, 29 new) | 817 |
| Kanji | 2,050 (54 retire, 104 new) | 2,000 |
| Words | 8,994 (4,820 retire, 4,065 new) | 9,749 |
| Grammar points | 161 (none moves) | 161 |
| JLPT words and rows that a card teaches | N5 680/705, N4 628/651, N3 1,981/2,064, N2 1,611/1,702, N1 2,158/2,666 | not measured again |
| 90% of a JLPT list, by level | N5 15–16, N4 25, N3 45, N2 49, N1 never | never |
| Content-word exposure by level 10 / 20 / 60 | 63% / 76% / 93% | 48% / 61% / 81% |
| Top 1,000 anime words by level 20 / 60 | 66.7% / 94.0% | 40.9% / 68.8% |
| Beginner sentences that pass; negative cases as expected | 82 of 82; 32 of 32 | — |
| Same spelling | 110 spellings, 234 words; 30 cues, 204 words still need one | — |
| Formal words | 29, at most 5 a level, from level 20 | — |

- Words per level: 45, 70, 90, 115, 125, 135, 145, then 150 in levels 8–44, 169 in level 45 and 170 in levels 46–60.
- Today's kanji of levels 1–20: 109 stay at the same level, 268 move earlier, 172 move later but stay in levels
  1–20, and 31 move past level 20 (7 in revision 3). The cause is the 25 dropped soft pins of §23.1 and the words that leave.
- JLPT credit for N5–N2 is lower than in revision 8 (N5 700, N4 644, N3 2,023, N2 1,650), because a weak match now needs a
  person (§18.2). 185 words and 37 rows of N5–N2 wait for a decision.
- **Against §12.** The rules of revision 3 hold, with these new numbers: 82 sentences (74), 222 JLPT exceptions (29,
  by a looser rule), 61 merges, and 110 same-spelling groups (118). No learner simulation ran on the real build. §23.4 still applies.
- **WaniKani check (local).** 3,752 of its 6,823 words are in the list (3,639 before) and 1,975 of its 2,102 kanji (1,956 before).

The **content project** starts only after the operator has reviewed this preview, and then
approved its Studio version after the real build (Part A Task 13).

## 6. Effects on learners

### 6.1 Current learners

- Items that stay keep their id and progress. Completed levels stay completed.
- New and moved items below the active level come as catch-up lessons, at most the catch-up
  share (50%) of each day's lessons (§5.6).
- Retired items leave lessons, reviews and counts, with no effect on the rest (§5.11 gate A).

### 6.2 Level sizes: approved sizes against two ramps

The operator asked for a comparison with a smoother beginner ramp, in study days and review
workload (revision 2), and then for **ramp B** at equal study days (revision 3). Ramp B is 45, 70,
90, then exactly 115, 125, 135 and 145 in levels 4–7, then 150–170 from level 8. It keeps every
hard pin at its level and the 8,994-word total; the only soft pins past level 20 are the 9
formal-speech words that wait by rule (§5.4). Simulated learner (`sim.mjs`):

- The learner does every due review each morning, then the day's lessons.
- The recall chance is the FSRS retrievability (retention 0.9, a 10-minute first step, as in the
  app).
- The lesson rules are the app's (kanji wait for their radicals at Guru, words for their kanji;
  type mix 3 : 1.5 : 1).
- Level-up comes at 90% of the level's kanji at Guru, and the level test passes at once.
- Each number is the median of **its own** 5 values (5 runs with different random seeds). In one
  run, one failed radical review held the approved sizes at level 14 for 45 days (second review).
  Revision 3 picked one run by its level-20 day and showed all of that run's columns, so a column
  could differ from its own median (revision 4).
- Every separately taught item counts, the items that stay apart too (§5.1).
- **Lesson day fixed (revision 5).** A finished lesson gives a card that is due at once; its first
  Good answer moves it to Review with a stability of about 2.3 days, so it reaches Guru at the
  second review (`createInitialSrsState`, `fsrsScheduler.ts`). Revision 4 graded each new item
  twice on the day of its lesson, so every item reached Guru on that day and every level came too
  early: ramp B reached level 10 on day 69 (now 115) and level 60 on day 545 (now 649). All the
  numbers below are new.
- Flat and the smoother ramp are **out of range**: their final levels break the 150–170 rule
  (flat: level 60 holds 149 words; smoother: level 8 holds 140 and level 60 holds 184). They are a
  comparison only. The real build is the source of the final workload estimate.

**Revision 7 results** are in §16.1 (50 learners per row, the p^(1/n) engine, order B and the
planned catch-up in every new-list run).

**Revision 6 results (historical: the √p engine, §16.1)** (the shared engine of §5.2; 10 learners per row, 365 days; starter words,
grammar with 2 cards, 5-item lessons with the heavy cap, the allowance, the level test with 2
passages per level 2–20, every word started — today's real passages, and a stand-in for the new
lists: 6 level words and 6 lower words). Flat and the smoother ramp now spread their words evenly
(flat 154–155 words in levels 4–60; smoother 100–140 in levels 4–8, then 157–158), so neither is
out of range. Steady 21 (median, with the 10th–90th percentile):

| Levels | Day at L2 | L5 | L10 | Level at day 365 | Prompts a day: d1–30 / d31–90 / d91–180 / d181–365 | Busiest day (95th pct) | Words started by day 365 | Kanji by day 365 |
| --- | --- | --- | --- | --- | --- | ---: | ---: | ---: |
| Today | 19 (8–25) | 81 (55–92) | 163 (145–181) | 23 (19–24) | 28 / 43 / 73 / 116 | 177 | 1,404 | 661 |
| **Ramp B (default)** | 22 (15–24) | 83 (63–107) | 194 (162–211) | 17 (14–18) | 27 / 61 / 88 / 133 | 182 | 2,129 | 474 |
| Flat | 16 (15–24) | 75 (67–90) | 179 (159–216) | 17 (14–19) | 35 / 77 / 104 / 142 | 191 | 2,352 | 490 |
| Smoother ramp | 15 (14–41) | 74 (54–96) | 195 (144–234) | 17 (16–19) | 36 / 63 / 93 / 135 | 191 | 2,210 | 490 |

Equal study days (Steady; words started; N5 = share of all N5 words started; exposure = Tatoeba
content-word exposure, §5.10):

| Day | Today: level · words · N5 · exposure | Ramp B | Flat | Smoother ramp |
| ---: | --- | --- | --- | --- |
| 30 | 2 · 69 · 9% · 18.6% | 2 · 92 · 10% · 22.4% | 2 · 106 · 11% · 24.5% | 2 · 106 · 12% · 24.2% |
| 90 | 5 · 175 · 23% · 23.7% | 5 · 390 · 33% · 40.7% | 5 · 494 · 36% · 42.9% | 5 · 396 · 36% · 41.9% |
| 180 | 11 · 462 · 50% · 49.0% | 8 · 871 · 62% · 57.1% | 9 · 1,121 · 67% · 60.2% | 9 · 872 · 64% · 57.9% |
| 365 | 23 · 1,384 · 76% · 64.7% | 17 · 2,222 · 85% · 71.9% | 17 · 2,343 · 85% · 72.3% | 17 · 2,200 · 85% · 72.0% |

What revision 6 showed (historical):

- **All numbers are slower than revision 5's.** Revision 5's model counted the lesson as a
  correct review, let a failed item recover the same day, and passed the level test at once. One
  rule at a time (`repro/slow_factors.mjs`, 200 days, 5 runs): with perfect recall ramp B reaches
  level 10 on day 96; with realistic recall on day 194. The level test costs about 30 days by level
  10 (the stand-in passages need every word started); the heavy cap costs nothing. A failed radical
  or kanji review holds its kanji, its words and the level gate for days.
- **The new list levels up more slowly than today's** (level 17 against 23 at day 365) **but
  teaches more**: about 1.5 times the words, more N5 words and more exposure at every day. A level
  holds more words, and the words take lesson slots.
- **The three new options are within one level of each other** at every day. Flat starts about
  10% more words in a year, with about 5% more prompts in months 7–12. The busiest days are about
  the same (182–191; today 177).
- **Recommendation: keep ramp B** (decision 13). The numbers do not justify a change: flat is a
  little faster, with more reviews, and its level sizes are one setting (`LEVEL_SIZES`).
- **Limits.** 10 learners per row; every learner studies every day; the new lists use stand-in
  passages; the recall model is FSRS with an assumed 0.9 for the first review after a lesson.

**Historical (revision 5, replaced).** Results at Steady (21 lessons a day):

| Levels | Day at L10 | L20 | L30 | L60 | Days per level, 4–10 / 11–20 / 21–60 | Reviews a day: month 1 / months 2–3 / 4–6 / 7–12 | Words learned by day 365 |
| --- | ---: | ---: | ---: | ---: | --- | --- | ---: |
| Today | 86 | 179 | 295 | 726 | 9 / 9 / 13 | 29 / 49 / 70 / 128 | 3,853 |
| Approved: 150–170 from level 4 (out of range) | 104 | 222 | 327 | 654 | 11 / 10 / 10 | 34 / 71 / 108 / 133 | 4,630 |
| Smoother ramp: 100, 110, 120, 130, 140 in levels 4–8 (out of range) | 109 | 213 | 336 | 673 | 10 / 10 / 10 | 34 / 59 / 99 / 127 | 4,331 |
| **Ramp B (default): 115, 125, 135, 145 in levels 4–7** | 115 | 212 | 328 | 649 | 10 / 10 / 10 | 34 / 57 / 102 / 138 | 4,612 |

**Equal study days (historical, revision 5)** (Steady; exposure = Tatoeba content-word exposure of the words started by
that day, §5.10):

| Day | Approved (out of range): level · words · exposure | Ramp B: level · words · exposure | Today: level · words · exposure |
| ---: | --- | --- | --- |
| 30 | 3 · 200 · 31.1% | 3 · 199 · 31.1% | 4 · 121 · 21.2% |
| 60 | 5 · 488 · 42.9% | 5 · 433 · 42.7% | 7 · 251 · 34.7% |
| 90 | 8 · 893 · 54.7% | 7 · 716 · 53.1% | 10 · 403 · 44.2% |
| 180 | 16 · 2,112 · 71.0% | 16 · 2,013 · 70.7% | 20 · 1,022 · 60.9% |
| 365 | 33 · 4,630 · 86.0% | 33 · 4,612 · 85.9% | 35 · 3,764 · 73.1% |

The share of all N5 words started is the same in both (36% by day 60, 83% by day 180, 100% by day
365; today: 32%, 75%, 81%). (Words learned by day 365 in the first table and words started at day
365 here are two measures, so "Today" differs between them.)

What this showed (revision 5 numbers, historical):

- **The review workload is about the same in all options.** The daily lesson setting sets the
  workload, not the level size. The 95th-percentile day in year 1 is 156–165 reviews at Steady
  (today 157).
- Level size changes **how often a learner levels up**, not how much they learn by a day. With
  the lesson-day fix, the three options are within one level of each other at every day; flat is
  one level ahead at day 90, and all three reach level 33 by day 365. Revision 3's reason for ramp
  B ("one level ahead from day 60 to day 180, more exposure") no longer holds.
- Today's list levels up faster early, but it teaches fewer words and much less exposure at every
  day.

**Decision: ramp B** (recommended in revision 3; the operator chose it on 2026-12-14, decision 13).
With the fixed simulation, ramp B is about equal to the flat sizes in pace, workload and
coverage; flat and the smoother ramp are out of range in this preview, and ramp B keeps every pin.
Revision 5 keeps ramp B and proposes no change. The sizes are one setting (`LEVEL_SIZES`), so the
approved flat sizes stay one line away. Revision 6 keeps ramp B too (above).

## 7. Approaches

| | A. One new word-list build (**chosen**) | B. Repair the lists we have |
| --- | --- | --- |
| What | One script builds all ~9,000 words from the JLPT and subtitle lists, the beginner layer and the overrides. The hand lists supply content and the layer's draft. | Edit the hand lists for levels 1–20 by hand. Rebuild only levels 21–60 from the two lists. |
| Gain | One rule for all 60 levels. The share can change and the build runs again. | Smaller change in levels 1–20. |
| Cost | Large one-time change. The hand lists stop deciding which words exist. | Two ways to pick words. The mix rule does not reach levels 1–20. About 1,100 words added by hand. |

The operator chose A (2026-12-12). These were not used:

- copying WaniKani's list (operator: WaniKani is a check only);
- jpdb's anime frequency list **as an input** (no open licence; it may still be the local anime
  check, §5.10);
- the hermitdave OpenSubtitles lists (they stop at 2018, and they count surface forms, not
  dictionary forms).

## 8. Decisions (operator)

1. (2026-12-12) WaniKani is a check, not the target.
2. (2026-12-12) A word that the rule, the beginner layer, the soft pins and the overrides do not
   pick is retired, not moved.
3. (2026-12-14) Words per level: 45, 70, 90 in levels 1–3, then 150–170 in levels 4–60. Words may
   come earlier than their frequency place when their kanji are taught. This replaces the first
   ramp (about 110 a level in levels 1–20 and 170 in levels 21–60). §6.2 compares it with two
   ramps. Decision 13 replaces levels 4–7 with ramp B.
4. (2026-12-12) The mix: JLPT-led early. **Replaced by decision 10** for levels 21–60 (the share
   follows the coverage target, about 70% JLPT, not "equal").
5. (2026-12-12) Approach A.
6. (2026-12-12) Skeleton first, content after. Release with levels 1–10 complete. Levels 11–20 may
   lack mnemonics. A one-time notice names levels 11–20.
7. (2026-12-12) The radical rule of §5.5 (3 parts; 4 only to remove a one-kanji radical), and its
   cost.
8. (2026-12-12) Mark the items keep or regenerate after the skeleton. Plan to regenerate all
   passages in levels 1–20.
9. (2026-12-13) All grammar sentences in levels 1–20 are fixed before the release.
10. (2026-12-13) JLPT coverage target: all N5–N2 words and at least 80% of N1, at about 9,000
    words in total. The share in levels 21–60 follows from it.
11. (2026-12-14) The overall approach and the targets (about 9,000 words, 2,050 kanji, simpler
    radicals) are approved. Revision 2 adds: the beginner layer, kanji-aware hard pins, the
    workload comparison, strict JLPT matching, the conversation and anime checks, the migration
    plan, gates A and B, and a new preview before content regeneration.
12. (2026-12-14) Revision 2 is approved for implementation planning, with these calls: schema 3,
    the migration approach of §5.6, a new id for a regenerated passage, a catch-up share of 50%
    (an internal setting), and pins that use at most 90% of the kanji slots. The operator's
    amendments are in revision 3 (§12). Content regeneration needs the operator's review of the
    final preview.
13. (operator, 2026-12-14) Level sizes: ramp B (§6.2), the default of the preview and the build.
14. (operator, 2026-12-14) Anime source: the Jiten anime list, downloaded to the operator's machine
    only (§5.10). It is never checked in and never ships.
15. (pending, operator) The 29 N5–N2 exception words and the 16 unmatched N5–N2 rows (§5.1): one
    decision each, after the operator reviews that entry. Each stays pending until then; the
    proposals ("teach in kana", "leave out") are not decisions. The release gate fails while one
    is pending.
16. (operator, 2026-12-14) Words with the same spelling (§5.1): the third review's decisions
    (pair, split or check, with the teaching order; revision 5 records them as four separate
    decisions, decision 18), everyday standalone readings before
    specialised ones, and the default rule for the other spellings. The 4 "check" spellings stay
    open. `FORMAL_SPEECH_LEVEL` is 20 until a keigo grammar point exists (my call); formal speech
    comes at most 5 words a level.
17. (operator, 2026-12-14) Execution: subagent-driven, with an independent review of each task and
    of the whole branch. Implementation starts only after the operator approves the plans.
18. (pending, operator; revision 5) Same-spelling words (§5.1):
    - the hand review of the 21 "pair" groups: placement, shared answers and the meaning on each
      card (the table in §5.1);
    - leave out the compound readings 体 たい, 子 し, 姉 ねえ, 店 てん and 星 せい (proposal);
    - the tanos row 琴 きん: count it for 琴 こと and leave きん out (proposal);
    - (historical, revision 5 options; the operator chose なに at level 2 with を in revision 6) 何 なに at
      level 1 with the cue 【何】？, or なに at level 2 with を;
    - a cue for every word whose answers are not all shared, at every level (content cost; the
      alternative is to leave late same-spelling words out). Count: revision 5 242, revision 6 231,
      revision 7 243 words, 218 still to write (§5.1);
    - the kept word 値 あたい gets a new card meaning ("value; worth"), so its content changes.
    - revision 6: the operator directed the compound readings out, 琴 きん out (row counted for
      琴 こと), 何 なに at level 2 with を, and 値 あたい "value / worth"; the preview applies them, and
      they become decisions when the operator approves revision 6. Still open: the proposals for
      the 50 default and 4 open spellings (§5.1; 25 keep, 25 leave out, 4 open), the answer-check
      order (other_word before typo), and the cue count (revision 7: 243 words, 218 still to write).
19. (pending, operator; revision 5) The first session (§5.2): the 10 starter words and their order,
    and the first lesson = the first five on an empty device. Revision 6: the order is the
    operator's (こんにちは … これ); still pending: the card texts and examples, the
    starter-example rule, audio on the starter cards, and romaji on the starter cards for a learner
    who is still learning kana.
20. (pending, operator; revision 5) Number + counter words: the list holds about 30 words made of a
    number and a counter (三人, 一回, ７時 at level 56, ９時 at 49, ５時 at 58, 一匹 at 20, 四人 at
    16 …; 112 number-like words in all). They take places in the level sizes, but a learner reads
    them from their parts. Proposal: leave the ones that a number word and a counter word already
    teach out of the list, and keep those with a sound change or a special reading (一人, 二人,
    一日, 二十歳). Revision 6: the operator directed this; the preview applies it with the reviewed
    counter table (§5.2). Still open: the months (四月, 七月, 九月 as items, or a table), and the
    spelling of the kept words (７時 or 七時).
21. (pending, operator; revision 6, changed in revision 7) 四, 七, 九 and 昨夜 (§5.1): two items each
    today. Proposal (applied in the revision 7 preview): one item with several accepted readings (四
    よん / し, 七 なな / しち, 九 きゅう / く, 昨夜 ゆうべ / さくや, and 毎年 まいねん / まいとし); the card says where
    each is used; the counter tables practise them. **The retiring item merges** through the
    replacement map (Part B Task 4): when only the retiring item was studied, its rows are copied to
    the kept item, so the progress stays visible; when both were studied, the kept rows stay. The
    old rows stay in `user.db`. Revision 6 proposed "no merge", which hid the progress of a learner
    who studied only し. The four cases are Part B Task 4 tests.
22. (pending, operator; revision 6) Level 1 (§5.2): alternative B (the sentence words' radicals and
    kanji first, a data order) is recommended; C is a no-op and D costs a week. Optional no-lesson
    day activities, with no SRS effect. Revision 7 (paired, 300 learners, §16.1): B is still
    recommended, but its gain is small (the sentence words 0–2 days sooner, level 2 the same); C = A
    and E = B at level 1; D costs 1 day at the median and up to 16 at P90. The no-lesson options
    move to decision 27.
23. (pending, operator; revision 6; revision 7 applies the proposals in the preview, §16.4) The fill of
    levels 1–10 (§5.2, the preview's levels 1–10 review): ない "nonexistent" at level 1; inflected forms and phrases as items (来た "all right",
    何を, なんだ, 行ける, 聞ける "to tell", 言える …); rough and slang words from level 4 (あんた, おい,
    くそ, あいつ, こいつ, お前ら, まじ …); wrong card meanings (ため, あの人, 下げる); 時分 at level 2.
    Proposals: an N5-only fill for levels 1–3, no inflected form or phrase as an item, and a
    register rule (derogatory, vulgar and rough-male words not before level 15). Revision 7: an
    N5-only filter is not enough (ない is N5), so levels 1–3 are reviewed by hand word by word (the
    preview's before/after table: 28 words moved out with a reason, 28 came in, 4 card meanings
    corrected); a register rule (dictionary tags derogatory / vulgar / slang / rude, plus a hand list
    of rough words: not before level 15); 14 fragments and mechanical inflections leave the list;
    useful set phrases stay (そうです, お願いします). Levels 4–10 keep the controlled frequency fill,
    with the exclusions and a report of questionable words for the operator.
24. (pending, operator; revision 6; revision 7 measures it) Practical tasks (§5.2): ordering food
    (ください at level 6) and shopping with counters (level 8) were not possible in the first 90 days
    at Steady. Revision 7: ください at level 1, いい at level 2, 時 じ at level 3; ten practical
    milestones, each measured alone (§16.5).
25. (pending, operator; revision 7) JLPT coverage counts an entry only when the list teaches its
    meaning (§5.1). The hand-kept equivalences with their evidence: トラック and 琴 approved (they
    count); いとこ "cousin", おばさん "aunt; ma'am" and よし "good; all right!" are card-meaning
    proposals (they count only when the operator approves the card). A JLPT entry enters on its own
    merit, so the same-spelling pairs そば, ある, なる, かかる, まく, あら, いやいや and おごる need cues.
26. (pending, operator; revision 7) The level-1 arrangement of the review (ください at 1, ない at 2,
    時分 at 6, the starter order kept under B), the three request sentences, いい at level 2 and 時
    じ at level 3 (§5.2).
27. (pending, operator; revision 7) Days without new lessons (§16.6): the options are design only.
    Recommendation: offline guided listening and sentence practice with introduced material, no
    SRS effect; a Talk role play only as an optional extra (network and a BYOK key).
28–42. (pending, operator; revision 8) Listed in §17.8: the JLPT matcher and its hand decisions, the
    N1 target, the card proposals, the simulation corrections, the catch-up heavy cap, the beginner
    manifest guard, ばか, 時分, labels and cards, the level 4–10 verdicts, the cues, the migration
    marker, the three merges, the shopping option and the days without new lessons. Revision 8
    changes decision 26 (時分 has no pin) and decision 27 (order of the activities, §17.4).

## 9. Left to the builder

- File names and formats for the new word list, the beginner layer, the overrides and the marks.
- How multi-token words are counted in the subtitles.
- The exact share per level, inside the coverage target (§5.1).
- The exact kanji total inside 2,000–2,100, and the frequency cut for non-Jōyō kanji.
- Names for the new radical parts.
- Studio column and filter layout.
- How the lesson planner applies the catch-up share (§5.6), as long as it keeps the per-day
  formula and gate A tests 2 and 8 pass.
- The file format of the beginner layer and its sentences, and of the exception list.

## 10. Not checked yet

- The anime list maps by spelling and reading, and Jiten can name the wrong entry for a kana token
  (藻 for the particle も). The check takes the most common entry, but the list of missing anime
  words still needs a check by eye (§5.10).
- The catch-up numbers (§5.6) come from a simulated learner who started everything below their
  level and skips nothing. Real learners differ in pace, skip known words, and use other lesson
  sizes.
- The review's same-spelling decisions are an editorial pass. Unusual senses need a check with
  Japanese examples (the review cues, §5.1), and 50 spellings use the default decision without a
  review.
- The "to check" column of the sentence check (§5.2) lists ambiguous grammar matches (そうです as
  hearsay, すみません as ません). The operator reads them; the build does not fail on them.
- The OPUS v2024 Japanese text beyond the test count (3.1 M lines, 9.5 M content words): duplicate
  subtitles of one film are counted as they are.
- The 92 "wrong part" kanji: how many are real errors, and how many use only another name.
- The beginner layer's objective levels, word choice and sentences are a draft. The operator
  reviews them.
- The preview maps a token to JMdict without its part of speech (§5.1). The real build adds it;
  some frequency ranks will move.
- The merge review decides "same meaning" from today's English meanings and the JMdict senses. One
  pair is doubtful (是非 / ぜひ merged). The operator checks the merge table in Studio.
- (revision 5) The first-week simulation is one model learner who studies every day and answers
  as FSRS predicts. It does not model skipped days, the onboarding screens or the audio. The
  preview does not build the kana-exception prompt groups (あめ and 雨): the exception words are
  still pending (decision 15).
- (revision 5) The preview's same-spelling table reads the card meanings from a hand-kept table in
  `gen.py`; the real build reads `same_spelling.json`. The 50 spellings with the default decision
  have no hand review.
- (revision 5) The sentence check's passes are partly by construction (the sentence words pin
  first). The 21 negative cases are the evidence that the check works.
- (revision 6) **The simulations are models, not forecasts.** They run the app's own functions,
  but the learner is a model: recall follows FSRS with an assumed 0.9 for the first review after a
  lesson; two sessions a day at fixed times; lessons only after the morning session; every day
  studied unless a missed-day pattern is set. The year runs use 10 learners per row and the
  catch-up runs 5, so their tails are rough. The new lists use stand-in passages for the level
  test. The first-month runs use 100 learners.
- (revision 6) **What is checked by the same rules that make the data.** The sentence check and
  the cue check use the same tokenizer and level table as the build, so a pass confirms the pins
  more than it proves the content right; the negative cases and the counter table's self-test are
  the independent evidence. The counter table itself is hand-reviewed, not checked against a
  second source. The answer recount uses the app's functions, so it is as right as they are. The
  levels 1–10 review and the default-spelling review are one reviewer's reading; the starter cards
  and the cue texts need a native speaker's check.
- (revision 6) The preview does not model audio, the onboarding screens or a learner with no kana.
- (revision 7) **Stand-in level-test passages.** The new lists' level test uses two stand-in
  passages per level 2–20: 6 frequent words of the level and 6 of lower levels, passed when every
  word is started. They model the gate's timing, not reading: real passages have more words, need
  grammar, and are rewritten for the new lists. Today's curriculum uses its real passages, so the
  two are not fully comparable after level 2.
- (revision 7) **Milestones are exposure and recall, not ability.** A milestone is "introduced"
  when every part has had a lesson, "recalled" when every part was answered right on a later day,
  and "Guru" when all are at Guru on one day. None of them shows that a learner can say the sentence.
  Each task has one to three sentences; a real task has many ways to say it. The grammar detector
  reads Nの間 as the 〜間 grammar point (level 17), so a spatial 間 cue must wait.
- (revision 7) **Coverage equivalences are one reviewer's reading** of JMdict and the tanos glosses.
  The preview's subtitle counts have no part of speech, so a subtitle-only twin can stay in the list
  (驕る "to be proud" beside 奢る, イエス "Jesus"): the real build's counts are POS-aware.
- (revision 7) The levels 1–3 hand review and the register list are one reviewer's reading; a
  native speaker should check the card meanings and the request sentences.
- (revision 7) The simulations: 300 learners in the first month and the milestones, 50 in the
  year runs, 20 in the catch-up runs. Differences between alternatives are given as paired
  differences with a sign test; a difference of a day or two at the median is not evidence.

## 11. What revision 2 changed in revision 1

These statements in revision 1 disagreed with other parts of the design. Revision 2 fixes them:

| Revision 1 said | Problem | Revision 2 |
| --- | --- | --- |
| The subtitle list is "anime, drama and film speech" (goal 1). | §5.1 said it is mostly foreign films, not anime. | Goal 1 says film and TV dialogue. Anime is a separate check (§5.10). |
| The mix is "equal later" (decision 4). | Decision 10 sets the share from the coverage target (about 70% JLPT). | Decision 4 is marked as replaced. |
| "The textbook pins still win" (§5.1), but a pin was only a lowest level (§5.3). | A pinned word could land later than its pin when its kanji came late. | Hard pins are exact and bring their kanji (§5.4 rule 1b). |
| "Levels 1–20 take 3 JLPT words to 1 subtitle word." | Rule 3 separates a word's place from its level. | The share applies to the first 20 levels of frequency places (§5.1). |
| The coverage table showed N5–N2 at 100%. | About 300 unmatched JLPT rows were in the list as words that do not exist, and they counted as covered. | Strict matching and strict coverage (§5.1). |
| "Rules for overrides do not change" (§5.3). | Pins changed. | Only the rules for radicals, grammar, passages and in-level order stay the same. |
| "The build stays green" (§5.6), but there is a release gate (§5.9). | It was not clear when the checks fail. | Marks during the work, gates at the release (§5.7, §5.11). |
| "The review queue is not checked yet" (§5.5, §10). | Now checked: retired items can empty the review session and cut lessons. | Gate A (§5.11). |
| New words below a learner's level become lessons (§6). | Catch-up words would take the kanji slots and stop level-ups. | The catch-up half and "I know these" (§5.6). |
| "No SRS change. No change to the level gate" (non-goals). | The migration needs two app changes. | The non-goals name the two changes (§3). |
| Notice text: new words in levels 11–20 only. | New words come at every level, with catch-up lessons. | New text (§5.9). |
| Release on schema 2; curriculum first, then the app. | Old apps do not have the gate A fix, and they would install the new list. | Schema 3: only the new app installs the new list; the notice triggers on schema 3 (§5.9, §5.11). |
| About 185 of today's level 1–20 words move past level 20. | Today's reviewed beginner words would go late. | Soft pins keep them in levels 1–20 (0 move past 20). |

## 12. What revision 3 changed (operator amendments, 2026-12-14)

| Amendment | Revision 3 | Where |
| --- | --- | --- |
| 1. Check the beginner objectives with 3–5 sentences each; add はい, いいえ, 円, 歳, 名前, 好き, 左, 右; spread the level-1 demonstratives. | 74 sentences; sentence words pin first; exact levels 1–4 for the first words; all sentences pass (40 of 69 failed before). | §5.2 |
| 2. Evaluate ramp B at equal study days. | Ramp B keeps the pins and the total; one level ahead in days 60–180, same workload, same day-365 result. Recommended. | §6.2, decision 13 |
| 3. Fix spelling prerequisites, grammar-form exclusions and JLPT coverage; explicit exceptions for missing N5–N2 words. | Prerequisites from the displayed spelling (20 conflicts → 0); four grammar-form rules; coverage over all matched words; the build fails on a missing N5–N2 word with no exception (29 need one). | §5.1, §5.4 |
| 4. Review merged entries; keep progress when only the retiring word was studied. | Merge only the same word; 12 pairs stay apart; wrong matches fixed by meaning; a replacement map copies progress. | §5.1, §5.6 |
| 5. Migration tests: partial level-test progress, changed prerequisites, new learners, schema-2 installs with equal or higher versions. | Gate A tests 3–7; a schema check at install (a real gap: the shared version counter). | §5.6, §5.11 |
| 6. Catch-up share as an internal setting; prerequisites for current lessons and tests first; bulk mark-known. | `CATCH_UP_LESSON_SHARE`; priority order; "Mark all as Known" in Browse; gate A test 8. | §5.6 |
| 7. Tatoeba as content-word exposure, not comprehension. | Renamed metric and columns; a "not comprehension" note. | §5.10 |
| 8. Investigate the jpdb list; do not download. | Facts table; the Jiten anime list is recommended instead; nothing downloaded. | §5.10, decision 14 |

**Second review (operator, 2026-12-14):**

| Request | Done | Where |
| --- | --- | --- |
| Rebuild the preview with ramp B as the default, with the level browser, charts and migration estimates. | Ramp B is the default; all tables rebuilt; the simulation now takes the median of 5 seeds. | §5.6, §5.12, §6.2, decision 13 |
| Show readings on each card, and the register (formal, casual …). | Reading under each word; register from JMdict tags or notes. | §5.1, §5.12 |
| A pin names one word: spelling, reading and meaning (私 わたし at level 1, 私 わたくし later). | Pins by reading; a sentence word is the beginner word; same-spelling items get their own pins; formal speech waits for level 20. | §5.1, §5.2, §5.4 |
| A report of every same-spelling word, with readings, meanings and levels. | The same-spelling table: 118 spellings, 251 words, with proposals. | §5.1, decision 16 |

Other fixes found while doing the amendments:

- The new notice cannot reuse `level_change_notice` (a learner who saw it has `seen`); it gets a
  device-only `word_list_notice`, and new installs get no notice (§5.9).
- Today's words were matched to JMdict by spelling and reading alone, so some merges joined
  different words (おす / 押す, わた / 海) (§5.1).
- The subtitle counts need the part of speech (そう) (§5.1).
- The "now" JLPT timing in revision 2 counted only the words that the app has; today never reaches
  90% of any list (§5.12).

## 13. What revision 4 changed (third review, 2026-12-14)

The operator approved ramp B and the direction of the design, and asked for these changes before
the commit. The review document was `preview-review.md` (local).

| Request | Revision 4 | Where |
| --- | --- | --- |
| Level 1: practical greetings, fewer numbers. | A new first objective, "hello" (level 1, hand-picked): こんにちは, はじめまして, ありがとう, すみません, さようなら and the words of five first-day sentences. Level 1 has 45 words, 3 of them numbers (一 二 三); it had 25 number, quantity and time words. ゼロ moves to level 4, 一月 ひとつき to the time objective, 〜じん to people, よう waits for ように. わたし is the standard self-introduction; its JMdict note goes to the details. | §5.2 |
| Apply the same-spelling recommendations; everyday standalone readings first. | The review's rule and order for 54 spellings (コート by meaning: coat before court); a default for the others; pins checked before levels (0 conflicts), the order checked after (0 broken). | §5.1, decision 16 |
| A solution for ambiguous review prompts, in Part B. | Review cues, a retry hint for the other word's answer, one meaning text for a pair, a visible register label; gate A test 10; Part B Task 10. | §5.1, §5.11 |
| Count every separately taught item. | The 12 items that stay apart take places in the sizes; the build is keyed by item; browser, charts and simulation agree per level (asserted). | §5.1, §5.4 |
| Fix the beginner sentence check. | Names of countries are checked (日本, アメリカ); sample names are listed (スミス, 山田); every number with a counter has its reading; ください is the item, not 下さる; grammar comes from the grammar detector too. 79 sentences, all pass. | §5.2 |
| Unrounded N1 coverage. | The target is a count (2,126 of 2,657 rows), checked after every addition; reports round down. | §5.1 |
| Catch-up calculations. | The share is per day (a formula over the synced started count); the table comes from a simulation with 5-item lessons, not from total ÷ 10.5; the level-5 count is a scenario, not a maximum. | §5.6 |
| Schema 3 in release and restore. | Release shape check for schema 3; the replacement map holds old slugs, so restore and sync on a new phone keep merged and passage progress; gate A test 9. | §5.6, §5.11 |
| Download the Jiten anime list locally. | Downloaded; facts and the anime check are in §5.10. | §5.10, decision 14 |
| Keep the 29 JLPT exceptions pending. | Every decision is pending; words and rows are counted apart; 11 kana spellings need a usage cue. | §5.1, decision 15 |
| Subagent-driven execution with independent reviews. | Recorded in both plans. | decision 17 |

Other fixes found while doing the review:

- The simulation picked one run by its level-20 day, so its other columns could differ from their
  own medians (the approved sizes showed 5,784 words at day 365; their median was 5,782). Each
  number is now the median of its own five values (§6.2).
- The preview's cards said "was 6" for an old level; they now say "from L6".

## 14. What revision 5 changed (fourth review, 2026-12-14)

The fourth review was an independent implementation review of revision 4 (commit `81e153e8`) and
its preview (`implementation-review.md`, local). The operator asked to resolve its findings in the
design, the plans and the preview before any implementation.

| Request | Revision 5 | Where |
| --- | --- | --- |
| A first session with useful Japanese at once. | 10 starter words (kana greetings and answers) are ready at level 1 with no kanji wait; an empty device's first lesson is the first five, in order. Kanji and grammar prerequisites stay. The kanji sentences of level 1 are a goal "by the end of level 1". | §5.2, decision 19, Part B Task 6a |
| Preview of a new learner's first seven days. | `first_week.mjs` (a port of the app's planner); the page shows each day's lessons in order and the workload, with today's rules and with the starter words, at three paces. | §5.2, §5.12 |
| Review all 21 "pair" groups; keep 一日, 杯, 市場 and 琴 distinct. | Four separate decisions per spelling (placement, order, shared answers, card meaning). Only 何, 四, 七, 九, 十 and 昨夜 share answers; the other 15 are different words with their own meanings. | §5.1, decision 18 |
| Learner-facing meanings, readings and cues in the preview; no "(alt)". | The level browser and the tables show the card meaning; word cards show the draft cue; the same-spelling table shows the accepted answers, the sibling-answer rule and each cue's check. The page has no "(alt)". | §5.1, §5.12 |
| Cue rules. | A cue for every item whose answers are not all shared, at every level; another item's answer that is not shared is a retry with no grade; no "correct when there is no cue"; cues are checked like sentences (本を読む fails at level 1); `prompt_group` links kana exceptions. | §5.1, §5.11, Part B Task 10 |
| Fix the number + counter check; every part taught; negative tests; conjugated verbs. | Per-part readings (三百円 さん びゃく えん); every unit taught by itself; whole list words pass only when taught, else every part; 買いました is 買う; 21 negative cases. 79 of 79 sentences pass; all 21 cases fail or pass as expected. | §5.2, Part A Task 4 |
| Baseline preservation. | A pinned baseline from the last schema-2 release; every comparison reads it; a second build changes nothing. | §5.6, Part A Task 0 |
| Retired references. | Resolved before the first ladder run: merged words remapped when the span text matches, the JLPT reference rebuilt, the rest in a draft report that Studio shows; the release stays strict. Consumers of `vocab_skeleton.json` move to `word_list.json`. | §5.6, Part A Task 7a |
| Merge prerequisites. | A word whose kanji the learner never started (メガネ → 眼鏡) keeps its copied row but waits for its kanji; no kanji progress is written; its kanji come first in the catch-up share. Stage counts skip retired rows. | §5.6, §5.11, Part B Tasks 1, 4, 6 |
| Restore transactions. | One owner: restore runs the inner merge operation inside its own transaction; a failure rolls the restore back; the resolver returns the old slug; passage credit needs a nonempty old question list. | §5.6, §5.11, Part B Tasks 2, 4, 5 |
| Bulk Known safeguards. | Each item is read again inside the transaction; an item started meanwhile is skipped; the real count is shown. The simulation and the Browse list use the same population (220 at level 5). | §5.6, Part B Task 7 |
| Other findings of the review. | Quota tests on the real planner (active work available, used up, partial day); refreshed link figures (26 / 154 / 1,419); the 9 formal words past level 20 listed as deliberate exceptions; flat and the smoother ramp labelled out of range; anime match details kept out of the checked-in report; JMdict `stagr` kept in the index. | §5.6, §6.2, Part A Tasks 2, 8, 10, 11 |

Other fixes found while doing the review:

- **The simulations graded each new item twice on its lesson day** (`sim.mjs`), so every item
  reached Guru on that day. Fixed: ramp B now reaches level 10 on day 115 (was 69) and level 60
  on day 649 (was 545), and a Steady learner has started 4,612 words by day 365 (was 5,767). The
  three level-size options are now within one level of each other; ramp B stays (§6.2).
- The catch-up simulation takes the median of 9 runs (was 3): with 3, the level-30 row showed
  "all Known" one level-up later than "with catch-up" by noise alone.
- The preview now pins 479 beginner words (was 483); 働く pins at level 5 for its time sentence.

## 15. What revision 6 changed (fifth review, 2026-12-15)

Design and preview only. No production code, curriculum data, build tool or learner data changed;
nothing is committed. Every new rule is a proposal until the operator approves it.

| Request | Revision 6 | Where |
| --- | --- | --- |
| Reproduce the 100-seed first-level findings; extend the preview to 30+ days and level 1 completion at three paces, with perfect and realistic recall and missed days. | One shared engine (`simcore.mjs`) that calls the app's own functions; `firstmonth.mjs`: 100 learners × 90 days × 3 paces, perfect / realistic / weaker recall, two missed days a week, a 5-day break. Median, 90th percentile and worst for level 2, zero-lesson runs, days with few new items, prompts, the day each sentence word is met and each sentence and objective is fully started, unstarted words at level 2. | §5.2 |
| Compare alternatives A–E and recommend; no-lesson days. | B recommended (a data order); C is a no-op (proved); D costs a week; E = B. No-lesson-day activities proposed, with no SRS effect. | §5.2, decision 22 |
| Fix the "complete on day one" text. | Objective 0 is "by the end of level 1"; the sentences start on days 1, 8, 14 and 15 (B, Steady). | §5.2 |
| New starter order; beginner meanings and usage; よろしく example; starter-example rule; reading support; 1- and 3-item lessons. | The operator's order in the data; 10 first-lesson cards with meaning, example, translation and usage; よろしく's example is はじめまして。よろしく。; the rule and its test; audio and starter-only romaji proposed; 1-, 3- and 5-item lessons all start the 10 words in order. | §5.2, decision 19, Part A Task 4, Part B Task 6a |
| Counter readings: the four wrong readings; reviewed rules with positive and negative tests; 一匹 and 四人 prerequisites; all 79 sentences. | A reviewed counter table (regular / change / lexical); the four wrong readings fail; 61 + 26 self-test cases; 一匹 and 四人 pass through 一 + 匹 (L8) and 四 + 人 にん (L5); 79 of 79 pass, no result changed (the data was right, the check was weak). | §5.2, Part A Task 4 |
| Same-spelling answers with the app's functions; fuzzy matching; the 50 default and 4 open groups; 四, 七, 九, 昨夜 as one item. | 33 overlap spellings (32 in the review, the difference explained); 10 cases where a sibling's exact answer is also a typo, so other_word comes before typo; every default and open spelling has a proposal; an option table for one item with several readings, with no merge of learner data. | §5.1, decisions 18 and 21, Part B Task 10 |
| Review cues: recount; availability, leaks, retry; the 杯 cue; the 18 drafts; level-1 cues; sample cards. | 231 words need a cue (was 242); two new checks (a counter's reading, furigana leaks); 杯 fixed to コーヒーを二【杯】; the 18 drafts reviewed (17 pass, 琴's is no longer needed); cues for 一, 人, 水, 私; sample meaning and reading cards with the planned result. | §5.1, Part A Task 9 |
| Workload: one engine; starters, grammar, batches, heavy cap, prompts, allowance, level test, catch-up, missed days, 1-based days; fair flat and smooth; variability; keep ramp B; fix inconsistent numbers. | `sim.mjs` rebuilt on the engine; flat and smooth spread evenly; 10th–90th percentiles and level-ups per month; one-rule-at-a-time factors explain the gap with revision 5. All numbers replaced; revision 5's are marked historical. Ramp B kept. | §5.6, §6.2 |
| Editorial directions. | 体 たい, 子 し, 姉 ねえ, 店 てん, 星 せい and 琴 きん out (with the words that teach each reading); 何 なん L1, なに L2; 値 あたい "value / worth"; predictable number + counter words out, irregular and lexical ones kept at their counter's level; the JLPT exception table with the extra columns and pending decisions. | §5.1, §5.2, decisions 15, 18, 20 |
| Independent review of levels 1–10, with learner profiles and practical tasks. | A levels 1–10 profile and 19 findings: ない at level 1, inflected forms as items, rough words from level 4, wrong meanings, slow practical tasks; profiles (beginner, still learning kana, relaxed with missed days, anime learner, moving learner, N5 candidate). | §5.2, decisions 23 and 24 |
| Consistency, planned tests, revision 6. | The design, both plans and the preview agree; each new rule has a planned test. | Part A, Part B |

## 16. What revision 7 changed (sixth review, 2026-12-15)

Design and preview only. No production code, curriculum data, build tool or learner data changed;
nothing is committed. Every new rule is a proposal until the operator approves it. The sixth review's
findings were checked one by one; where this revision disagrees, it says why.

### 16.1 Simulation engine

**Finding confirmed: the revision 6 engine was wrong.** It graded each card of an item with
`√p`, where p is the item's recall chance. That is right only for an item with two cards. A
one-card item (a radical, a kana word with no meaning card … every first review) then succeeded
with √0.9 = 0.949, not 0.9. The engine now gives each of an item's n cards the chance p^(1/n), so the
item succeeds with p. A test (`simcore.test.mjs`) checks the observed success rate against the
intended one for one- and two-card items, at the first and later reviews: the revision 6 engine
fails it (0.9495 observed, 0.9 intended), the revision 7 engine passes.

**The review's figures reproduce exactly** (`repro/`, the revision 6 engine, 100 seeds): level 2 on
day 16 (P90 26), 17 of 100 with a run of 7 or more days with no new item, 63 essential words not
started at level 2. With only the p^(1/n) fix: 23 / 36 / 28 / 57, as the review says.

Other fixes:

- **Paired random numbers.** Each item has its own random stream (seed, pace, item id), so two
  curricula or two alternatives see the same luck for the same item. Differences are given per
  learner (median, P10, P90 of the paired difference; learners earlier / later / same; an exact
  sign test). Revision 6 compared medians of separate runs.
- **One order and the planned catch-up everywhere.** The year runs and the catch-up runs use order
  B and the starter words, as the first month does; every new-list run uses the planned catch-up
  share 0.5. The catch-up rule acts only above level 1, so it changes nothing before level 2 (checked:
  identical runs with and without it).
- **One median rule** (nearest rank, the lower middle value; a learner who never reaches a day
  counts as later than every day). **2,129 against 2,222** (§6.2): two counts and two median rules.
  2,129 was the median of items started (the engine's rule); 2,222 was Python's median of unique
  dictionary entries started, the mean of the two middle runs of 10 (2,118 and 2,325; the 10 runs
  went from 1,762 to 2,361). The tables now show items and unique entries apart, each with the one
  rule.
- **Two missed days a week** are two different days, never day 1 (revision 6 could pick one day
  twice).
- **Sample sizes:** 300 learners for the first month and the milestones, 50 for the year runs, 20 for
  the catch-up runs. The stand-in passages of the level test stay a limit (§10).

**First month** (`firstmonth.mjs`: 300 learners per case, 90 days, realistic recall, no missed day;
L2 = the day level 2 starts: median (P10–P90); a run = consecutive studied days with no new item before
level 2; the 19 sentence words = the words of the level-1 sentences (revision 6 had 16; revision 7 added ください, コーヒー and 水; revision 7's text said 16 here by mistake); prompts = review cards a day, days
1–30). Every new-list case has the catch-up share 0.5.

| Alternative | L2: Light | L2: Relaxed | L2: Steady | Run of ≥7 days (of 300), Steady | All 19 sentence words started, Steady: median / P90 | Reach level 2 with one unstarted (of 300), Steady | Prompts a day, days 1–30, Steady: median (P90) |
| --- | --- | --- | --- | ---: | --- | ---: | --- |
| Today's app and curriculum | 23 (16–37) | 23 (15–37) | 23 (14–36) | 126 | — / — | — | 26 (34) |
| New list, today's rules | 25 (16–37) | 24 (15–39) | 23 (14–42) | 80 | 25 / 46 | 204 | 28 (37) |
| A: + starter words | 26 (18–39) | 24 (15–40) | 24 (15–42) | 83 | 25 / 46 | 204 | 27 (36) |
| **B: A + the parts of the sentence words first (data order)** | 26 (18–38) | 24 (16–39) | 24 (15–42) | 81 | 25 / 46 | 195 | 27 (36) |
| C: A + carry-over priority | 26 (18–39) | 24 (15–40) | 24 (15–42) | 83 | 25 / 46 | 204 | 27 (36) |
| D: A + level 1 waits for the 19 sentence words | 28 (19–46) | 27 (17–47) | 29 (16–51) | 134 | 25 / 46 | 0 | 21 (35) |
| E: B + C | 26 (18–38) | 24 (16–39) | 24 (15–42) | 81 | 25 / 46 | 195 | 27 (36) |
| E + D | 28 (18–46) | 26 (16–46) | 28 (16–51) | 131 | 25 / 46 | 0 | 22 (35) |

**Paired differences** (the second alternative minus the first, per learner, same random numbers; days; negative = earlier): median (P10, P90); learners earlier / later / same; exact sign test.

| Pair | Pace | Level 2 day | Longest run with no new item | All 16 sentence words started |
| --- | --- | --- | --- | --- |
| today → B | light | 3 (-13, 17); 98 / 194 / 8; p < 0.001 | -1 (-10, 5); 150 / 120 / 30; p = 0.077 | -66 (-74, -47); 300 / 0 / 0; p < 0.001 |
| today → B | steady | 1 (-13, 21); 123 / 158 / 19; p = 0.042 | -1 (-10, 7); 152 / 118 / 30; p = 0.044 | -66 (-76, -45); 299 / 0 / 1; p < 0.001 |
| new list → A | light | 1 (0, 2); 4 / 255 / 41; p < 0.001 | 0 (-1, 1); 94 / 67 / 139; p = 0.04 | 1 (0, 2); 8 / 261 / 31; p < 0.001 |
| new list → A | steady | 0 (0, 1); 1 / 135 / 164; p < 0.001 | 0 (-1, 1); 74 / 81 / 145; p = 0.63 | 0 (0, 1); 1 / 138 / 161; p < 0.001 |
| A → B | light | 0 (-2, 2); 120 / 116 / 64; p = 0.85 | 0 (-2, 2); 82 / 127 / 91; p = 0.0023 | -2 (-2, -1); 274 / 4 / 22; p < 0.001 |
| A → B | steady | 0 (-1, 1); 79 / 45 / 176; p = 0.0029 | 0 (-1, 1); 66 / 88 / 146; p = 0.09 | 0 (-1, 0); 111 / 1 / 188; p < 0.001 |
| B → C | light | 0 (-2, 2); 116 / 120 / 64; p = 0.85 | 0 (-2, 2); 127 / 82 / 91; p = 0.0023 | 2 (1, 2); 4 / 275 / 21; p < 0.001 |
| B → C | steady | 0 (-1, 1); 45 / 79 / 176; p = 0.0029 | 0 (-1, 1); 88 / 66 / 146; p = 0.09 | 0 (0, 1); 1 / 111 / 188; p < 0.001 |
| B → D | light | 2 (-2, 16); 67 / 198 / 35; p < 0.001 | 0 (-2, 8); 91 / 135 / 74; p = 0.0041 | 2 (1, 2); 4 / 271 / 25; p < 0.001 |
| B → D | steady | 1 (0, 16); 26 / 200 / 74; p < 0.001 | 0 (-1, 9); 60 / 125 / 115; p < 0.001 | 0 (0, 1); 1 / 111 / 188; p < 0.001 |
| B → E | light | 0 (0, 0); 0 / 0 / 300; p = 1 | 0 (0, 0); 0 / 0 / 300; p = 1 | 0 (0, 0); 0 / 6 / 294; p = 0.031 |
| B → E | steady | 0 (0, 0); 0 / 0 / 300; p = 1 | 0 (0, 0); 0 / 0 / 300; p = 1 | 0 (0, 0); 0 / 0 / 300; p = 1 |
| E → E + D | light | 0 (0, 13); 0 / 132 / 168; p < 0.001 | 0 (0, 6); 0 / 74 / 226; p < 0.001 | 0 (0, 0); 8 / 0 / 292; p = 0.0078 |
| E → E + D | steady | 1 (0, 16); 0 / 167 / 133; p < 0.001 | 0 (0, 9); 0 / 86 / 214; p < 0.001 | 0 (0, 0); 0 / 0 / 300; p = 1 |

**Recall and missed days** (L2 day, median (P10–P90), — = not by day 90; learners with a run of ≥7 days, of 300; Steady):

| Case | Today | A | E (= B) |
| --- | --- | --- | --- |
| perfect recall | 8 (8–8); 0 | 8 (8–8); 0 | 7 (7–7); 0 |
| realistic recall | 23 (14–36); 126 | 24 (15–42); 83 | 24 (15–42); 81 |
| recall 0.1 weaker | 78 (44–—); 293 | 84 (43–—); 282 | 84 (45–—); 278 |
| two missed days a week | 25 (14–40); 95 | 27 (16–47); 79 | 27 (16–45); 74 |
| a 5-day break in week 2 | 25 (15–41); 154 | 26 (18–44); 97 | 27 (15–43); 100 |

**The level-1 sentences** (B, Steady: the median day every word and grammar point of the sentence is started): こんにちは。はじめまして。 day 1; 私はスミスです。よろしく。 day 8; あなたは学生ですか。はい、そうです。 day 15; すみません、これは何ですか。それは日本語の本です。 day 21; ありがとう。さようなら。 day 1; これ、ください。 day 4; コーヒー、ください。 day 4; 水、ください。 day 7.

**Lesson sizes** (B, 300 learners each):

| Lesson size | Pace | Starter words in order | Level 2 day: median (P10–P90) | これ and ください both started: median (P90) |
| ---: | --- | ---: | --- | --- |
| 1 | light | 300 of 300 | 26 (18–37) | 6 (7) |
| 1 | steady | 300 of 300 | 24 (15–42) | 4 (5) |
| 3 | light | 300 of 300 | 26 (18–38) | 7 (7) |
| 3 | steady | 300 of 300 | 24 (15–42) | 4 (5) |
| 5 | light | 300 of 300 | 26 (18–38) | 7 (7) |
| 5 | steady | 300 of 300 | 24 (15–42) | 4 (5) |

**One year** (`sim.mjs`: 50 learners per row, 365 days, order B, the starter words and the catch-up share on the new lists; Steady 21; day: median (P10–P90); items = separately taught items started, entries = unique dictionary entries started):

| Levels | L2 | L5 | L10 | Level at day 365 | Items · entries started by day 365 | Kanji by day 365 | Prompts a day: d1–30 / d31–90 / d91–180 / d181–365 | Busiest day (95th pct) |
| --- | --- | --- | --- | --- | --- | ---: | --- | ---: |
| Today | 23 (14–37) | 94 (78–126) | 197 (176–242) | 18 (15–21) | 977 · 930 | 519 | 26 / 37 / 55 / 92 | 140 |
| **Ramp B (default)** | 24 (15–39) | 99 (80–129) | 231 (186–274) | 15 (13–17) | 1,900 · 1,892 | 428 | 27 / 51 / 87 / 126 | 180 |
| Flat | 24 (15–39) | 100 (81–129) | 234 (188–276) | 15 (12–17) | 1,985 · 1,977 | 424 | 27 / 54 / 96 / 131 | 184 |
| Smoother ramp | 24 (15–39) | 99 (80–129) | 228 (186–273) | 15 (13–17) | 1,878 · 1,870 | 428 | 27 / 50 / 82 / 126 | 180 |

Level 20 is not reached by day 365 in any new-list row (today's list: P10 day 344). Equal study days (Steady; level · items started · Guru items):

| Day | Today | Ramp B | Flat | Smoother ramp |
| ---: | --- | --- | --- | --- |
| 30 | 2 · 62 · 52 | 2 · 78 · 66 | 2 · 78 · 66 | 2 · 78 · 66 |
| 90 | 4 · 153 · 143 | 4 · 301 · 272 | 4 · 337 · 301 | 4 · 288 · 264 |
| 180 | 9 · 330 · 310 | 8 · 736 · 708 | 7 · 816 · 792 | 8 · 700 · 657 |
| 365 | 18 · 977 · 945 | 15 · 1,900 · 1,850 | 15 · 1,985 · 1,903 | 15 · 1,878 · 1,831 |

**Catch-up** (a learner who moves to the new list at level L; 20 learners per level; Steady):

| Level L | Catch-up items | Catch-up a day, days 1–30 | Day the last one starts | Next level-up, day: with catch-up / all Known | Prompts a day, days 1–30: with catch-up / all Known |
| ---: | ---: | ---: | ---: | --- | --- |
| 5 | 224 | 6.4 | 37 | 28 / 22 | 123 / 87 |
| 10 | 749 | 11.6 | 66 | 25 / 14 | 189 / 127 |
| 15 | 1,295 | 10.9 | 111 | 20 / 13 | 235 / 169 |
| 20 | 1,678 | 11.4 | 142 | 7 / 4 | 279 / 185 |
| 30 | 2,510 | 11.7 | 207 | 13 / 8 | 425 / 320 |

What the revision 7 figures show:

- **Revision 6 against revision 7** (the same order B, Steady): level 2 on day 16 (P90 26) → day 24
  (P10 15, P90 42); learners with a run of 7 or more days with no new item before level 2: 17 of 100 →
  81 of 300 (27%); one year with ramp B: level 10 on day 194 → 231, level 17 → 15 at day 365, 2,129 →
  1,900 items started; today's list: level 23 → 18, 1,404 → 977 words. **Every revision 6 simulation
  figure was too optimistic.** The order of the options did not change (today's list levels up
  faster, ramp B teaches about twice the items, flat and the smoother ramp stay within one level of
  ramp B), but the days did. One comparison changed: revision 6 had B reach level 2 three days before
  today's app (16 against 19); now B is one day later (paired median +1, p = 0.042).
- **The review's level-1 arrangement:** level 2 median day 24 at Steady (the review said 23; the
  difference is inside the noise: paired difference against the revision 6 list 0 at the median).
  これ and ください are both started by day 4 (P90 5) at Steady and by day 6–7 at Light: the review's
  "by day 5" holds at Steady. 1-, 3- and 5-item lessons all start the 10 starter words in order (300
  of 300) and give the same level-2 day.
- **B against A is small:** level 2 the same (paired median 0); all 16 sentence words started 0 days
  sooner at Steady and 2 at Light; 195 instead of 204 learners reach level 2 with one unstarted.
  Revision 6's "about 4 days sooner" came from comparing medians of separate runs. B is still
  recommended, because it costs nothing (a data order), but it is not the main gain: ください at
  level 1 is (§16.5).
- **C is A, and E is B**, to the exact number, at level 1: the catch-up rule acts only above level 1.
- **D costs:** level 2 one day later at the median but up to 16 days at P90, and 134 instead of 81
  learners have a run of 7 or more days with no new item. Not recommended.
- **Ramp B stays** (decision 13): flat and the smoother ramp are within one level at every day;
  flat starts about 4% more items in a year, with 4–10% more prompts after day 90.
- **The workload grows through the year:** 27 prompts a day in month 1, 126 in months 7–12; the
  busiest day (95th percentile) 180 at Steady. Today's list: 92 and 140, with half the items.
- **Catch-up:** the next level-up comes 6–11 days later than with "all Known" at levels 5–15
  (revision 6 said 7–11).

### 16.2 JLPT coverage

**Finding confirmed.** Revision 6 counted a JLPT entry as covered when any list word had the same
spelling and reading. 14 entries were counted that way. Each is now decided on its meaning
(`coverage_rules.py`, the preview's `jlpt-equiv` table):

- **Different words, not covered by the twin** (tests in `coverage_rules_test.py`): 蕎麦 そば "soba" /
  側 そば "near"; ソース "source" / "sauce"; 奢る "to treat" / 驕る "to be proud"; 生る なる "to bear fruit" /
  成る "to become"; 或る "a certain" / 有る "to exist"; 罹る "to fall ill" / 掛かる; 嫌々 "reluctantly" /
  いやいや "no!"; 粗 あら "fish scraps" / あら "oh!"; 蒔く "to sow" / 撒く "to scatter"; イエス "yes" / イエス
  "Jesus". Eight of these JLPT entries now enter the list on their own merit (蕎麦 そば at level 20, 或る
  13, 生る 27, 罹る 29, 蒔く 28, 粗 27, 嫌々 47, 奢る 51). ソース "source" and イエス "yes" (both N1) are not in
  the list and count as missing N1 words; the list keeps ソース "sauce" and イエス "Jesus" from the
  subtitle counts (the real build's counts are POS-aware, §10).
- **Approved equivalences (count):** トラック (the tanos row says "truck; (running) track"; the list
  item is "truck"); 琴 きん (the tanos row describes the koto; operator direction of revision 6).
- **Card-meaning proposals (pending, never counted):** いとこ (card "cousin", today "cousin (male)"),
  おばさん ("aunt; ma'am"), よし ("good; all right!"). Each counts only when the operator approves the
  card text. いとこ (N3) and おばさん (N2) are pending exceptions until then.

Result (revision 7): N5 702/704, N4 650/651, N3 2,046/2,056, N2 1,663/1,681, N1 2,168 of 2,657 rows
(81.7%; target 2,126). Revision 6's preview showed N1 2,128, but 2,123 were real: it was 3 below the
target. The N1 share is now searched in 1-point steps (late share 0.69).

### 16.3 Counts that were wrong in revision 6

- Same spelling: revision 6 said "0 pin conflicts", but its preview showed one (何 なん / なに). The
  teaching order of 何 is now なん, then なに. Revision 7: 114 spellings, 243 words, 243 need a cue,
  25 drafts pass, 218 to write, 0 conflicts, 0 broken orders.
- The four level-2 words that needed a cue and had none now have one: 今 【今】、何時ですか; 分 ふん
  五【分】です (ごふん); 来る 先生が【来る】; 間 あいだ その【間】. All pass the cue check. A spatial cue
  (本とペンの間) fails at level 2: the grammar detector reads Nの間 as the 〜間 grammar point (level 17).
- Part A Task 5 still seeded the 18 revision 5 drafts with 【何】？; Part B still said "approves revision
  5's preview" and planned 四 し / よん as two items; Part B Task 11 step (11) had the old starter order.
  All fixed.

### 16.4 Levels 1–3, word by word (AI review)

Every word of levels 1–3 (205 items) was read. The preview's `r7-levels-1-3-changes` table lists
each change against revision 6, with its reason. Summary: level 1 gains ください and loses ない (to level 2);
level 2 loses 11 words to later levels, each with a reason (やる, たち, ああ, ため, 先, 大きな, 生きる, 語, 見つかる,
行う, 時分) and the three retiring readings 四 し, 七 しち, 九 く (now accepted readings of 四, 七, 九), and
gains ある's partner ない, いい and useful frequent words (ちょっと, じゃあ, もしもし, この間, ちょうど …);
level 3 loses お前, やつ and ら (register rule, to level 15) and gains 時 じ (o'clock) with 時 とき, and
frequent everyday nouns (ホテル, ニュース, アパート, ズボン …); card meanings are corrected (ない, どうも, 後,
下げる, あの人, さん; and 先, 語, ため at their new levels). Sizes stay 45 / 70 / 90.

Rules behind the changes (proposals, decision 23):

- **Register:** a word whose first sense JMdict tags derogatory, vulgar, slang or rude, or a word of
  a hand list of rough words (お前, あんた, おい, くそ, お前ら, お前たち, 食う, 飯, 君ら, まじ, やつ, ら), waits
  for level 15.
- **Fragments and mechanical inflections leave the list:** 何を, 来た, なんだ, 行ける, 言える, 使える, 聞ける,
  思える, 知れる, ござる; two entries whose subtitle count belongs to another word: あし (葦 "reed"; 足
  teaches あし) and 生ける いける (mostly 行ける "can go"); two compound readings: 書 しょ (図書, 辞書) and 物
  ぶつ (動物, 荷物). Conventional expressions stay (そうです, お願いします, どうぞ).
- **Review floors:** a word with a misleading frequency waits for the level where it is useful, with
  its reason in the report (やる after する, たち after 私たち, ため with ために, 先 5, 語 10 …).
- **Card meanings corrected:** ない "there is no; not"; 後 "after; later"; 下げる "to lower"; あの人
  "that person"; さん "Mr / Ms (after a name)"; どうも "thanks (casual); very"; 先, 語, ため, キロ.

Levels 4–10 keep the controlled frequency fill with the same exclusions (the `r7-levels-4-10-exclusions` table: 33 words that the rules hold back or remove). The
`r7-levels-4-10-questionable` table lists the words that need the operator's look (a rare reading
with no JLPT row, a register label, or no JLPT row and a low subtitle rank): kept for now.

**Disagreement with the review:** 時分 at level 6. The review asked for it; the preview applies it.
My view: 時分 is old-fashioned (subtitle rank 19,335) and should not be a beginner pin at all; its
soft pin (today's level 1–20) would keep it by level 20 anyway. Decision 26.

### 16.5 Practical milestones

Each milestone is one task with one to three sentences. Its prerequisites are the sentence's words
(a number + counter or a compound may come as the whole word or as its parts, when every part is a
content word) and its grammar points. Each is measured alone, at three stages: **introduced** (every
part had its lesson), **recalled** (every part answered right on a later day) and **Guru** (every part
at Guru on one day). None of these shows that a learner can say the sentence (§10).

**Steady (21 new items a day), revision 7 list, order B, starter words, catch-up 0.5; 300 learners, 90 days.** Day: median / P90 (— = not by day 90). % = share of the 300 learners at that stage by day 7 / 14 / 30 / 60 / 90.

| Milestone | Sentences | Introduced | Recalled | Guru | % introduced by day 7 / 14 / 30 / 60 / 90 | % Guru by day 7 / 14 / 30 / 60 / 90 |
| --- | --- | --- | --- | --- | --- | --- |
| Greet someone | こんにちは。 | 1 / 1 | 3 / 3 | 3 / 12 | 100 / 100 / 100 / 100 / 100 | 78 / 97 / 99 / 100 / 100 |
| Introduce yourself | はじめまして。私はスミスです。よろしく。 / はじめまして。スミスです。よろしくお願いします。 | 8 / 23 | 10 / 25 | 18 / 35 | 1 / 65 / 95 / 100 / 100 | 0 / 38 / 86 / 99 / 100 |
| Ask what something is | これは何ですか。 | 14 / 25 | 16 / 27 | 18 / 37 | 0 / 56 / 94 / 100 / 100 | 0 / 30 / 82 / 98 / 100 |
| Ask where the toilet is | トイレはどこですか。 | 25 / 43 | 27 / 46 | 29 / 51 | 0 / 0 / 71 / 99 / 100 | 0 / 0 / 54 / 96 / 100 |
| Ask for water | 水、ください。 / 水をください。 / 水をお願いします。 | 7 / 21 | 9 / 23 | 15 / 27 | 63 / 76 / 97 / 100 / 100 | 0 / 47 / 93 / 99 / 100 |
| Order a coffee | コーヒー、ください。 / コーヒーをください。 / コーヒーをお願いします。 | 4 / 5 | 7 / 7 | 7 / 16 | 100 / 100 / 100 / 100 / 100 | 65 / 80 / 99 / 100 / 100 |
| Ask a price | これはいくらですか。 | 52 / 76 | 54 / 78 | 59 / 82 | 0 / 0 / 0 / 70 / 98 | 0 / 0 / 0 / 55 / 96 |
| Buy one or two items | これを一つください。 / これを二つください。 | 53 / 77 | 55 / 79 | 55 / 80 | 0 / 0 / 0 / 69 / 98 | 0 / 0 / 0 / 60 / 97 |
| Give the time | 三時です。 / 二時です。 | 54 / 78 | 56 / 80 | 59 / 82 | 0 / 0 / 0 / 67 / 98 | 0 / 0 / 0 / 54 / 96 |
| Ask a simple question | あなたは学生ですか。 | 15 / 29 | 17 / 31 | 21 / 39 | 0 / 37 / 91 / 99 / 100 | 0 / 17 / 77 / 97 / 99 |

**Paces, and the revision 6 list** (introduced; day: median / P90). The last column is the paired difference per learner, revision 7 minus revision 6 at Steady (negative = earlier): median (P10, P90); learners earlier / later / same; exact sign test.

| Milestone | Light | Relaxed | Steady | Steady, revision 6 list | Paired difference |
| --- | --- | --- | --- | --- | --- |
| Greet someone | 1 / 1 | 1 / 1 | 1 / 1 | 1 / 1 | 0 (0, 0); 0 / 0 / 300; p = 1 |
| Introduce yourself | 10 / 26 | 12 / 25 | 8 / 23 | 8 / 23 | 0 (0, 0); 0 / 5 / 295; p = 0.062 |
| Ask what something is | 10 / 22 | 8 / 25 | 14 / 25 | 14 / 25 | 0 (0, 0); 0 / 0 / 300; p = 1 |
| Ask where the toilet is | 30 / 41 | 26 / 40 | 25 / 43 | 25 / 43 | 0 (0, 0); 16 / 7 / 277; p = 0.093 |
| Ask for water | 9 / 17 | 8 / 20 | 7 / 21 | 38 / 62 | -26 (-53, -14); 300 / 0 / 0; p < 0.001 |
| Order a coffee | 7 / 7 | 5 / 5 | 4 / 5 | 38 / 62 | -34 (-57, -20); 300 / 0 / 0; p < 0.001 |
| Ask a price | 64 / 88 | 54 / 79 | 52 / 76 | 53 / 77 | 0 (-1, 0); 56 / 28 / 216; p = 0.003 |
| Buy one or two items | 65 / 88 | 55 / 79 | 53 / 77 | — / — | -38 (-51, -14); 295 / 0 / 5; p < 0.001 |
| Give the time | 67 / 90 | 56 / 82 | 54 / 78 | — / — | -36 (-47, -13); 295 / 0 / 5; p < 0.001 |
| Ask a simple question | 16 / 33 | 15 / 29 | 15 / 29 | 15 / 29 | 0 (0, 0); 0 / 2 / 298; p = 0.5 |

What this shows:

- **The requests are the real gain.** Ordering a coffee: day 4 (P90 5) against day 38 (P90 62) with
  the revision 6 list; asking for water: day 7 (P90 21; 水 waits for its kanji) against 38. With the
  revision 6 list, 1% of learners could buy one or two items and 20% give the time by day 90; now
  day 53 and 54 at the median, 98% by day 90. Almost every learner is earlier (sign test p < 0.001).
- **Nothing else moved.** Greet, introduce, ask what, ask a question: no difference (sign test p ≥
  0.06; the toilet and price differences are 0 at the median).
- **Price, buy and time are slow** (day 52–54 at Steady, about 64–67 at Light): いくら, 一つ / 二つ and
  時 じ are level-3 words, and level 3 comes at about day 50. Moving them to level 2 is an option for
  the operator (decision 26); it is not measured here.
- **Exposure is not ability.** Even Guru on every part does not show that the learner can say the
  sentence.

### 16.6 Days without new lessons

**Measured** (the milestone runs: 300 learners, 90 days, order B; a day "without new lessons" is a
studied day with no new item; reviews still come):

| Pace | Days without new items in 90: median (P10–P90) | Longest run: median (P90) | Learners with a run of 7 days or more | Review prompts on those days: median (P90) | Milestones introduced before the first such day: median |
| --- | --- | --- | ---: | --- | ---: |
| Light | 24 (12–38) | 7 (15) | 157 of 300 | 19 (27) | 4 |
| Relaxed | 26 (16–40) | 7 (16) | 166 of 300 | 19 (30) | 4 |
| Steady | 30 (18–45) | 8 (17) | 177 of 300 | 21 (32) | 2 |
| Steady, revision 6 list | 29 (18–45) | 7 (18) | 171 of 300 | 21 (32) | 1 |

Before level 2 (the first-month runs, B, Steady): the longest run with no new item is 5 days at
the median (P90 13); 81 of 300 learners have a run of 7 days or more (today's app: 126 of 300).

**Why.** A level's items are all started some days before the level gate opens (90% of the level's
kanji at Guru), and a kanji waits for its radicals at Guru. On those days there is nothing to teach:
the catch-up share has nothing below the level to take. A faster pace reaches the wait sooner, so
Steady has more such days than Light. The revision 7 list does not change this (paired difference 0
at the median).

**Options (design only; decision 27):**

| Option | What the learner does | Offline | SRS effect | Cost | Assessment |
| --- | --- | --- | --- | --- | --- |
| Today's design (no change) | Reviews only; the Home ring shows reviews; Browse is open. | yes | none | none | A quiet day feels like no progress, most of all in weeks 2–4. |
| Guided listening (proposal) | Plays the milestone and objective sentences whose words are all introduced (on-device TTS); tap for the reading and the meaning. | yes | none | a sentence list per level in the curriculum | Uses what the learner already met; never grades an item. |
| Sentence practice (proposal) | Builds a known sentence from tiles (これ・ください), or picks the word for a gap. | yes | none (practice only) | a small exercise screen | Active recall of whole requests before their grammar point; no penalty. |
| Conversation activity (proposal) | A short role play (order a coffee, ask a price) in the Talk tab, limited to introduced words. | no: network and a BYOK key | none | a scenario prompt per milestone | Optional only; most learners have no key, so it must never be the only activity. |
| Pull a later item forward (not proposed) | Teaches an item of the next level. | yes | new SRS items | a planner rule | It removes the wait, but it breaks the level structure and the catch-up rule, and adds reviews in the weeks that already carry the most. |

**Recommendation:** guided listening and sentence practice, offline, with no SRS effect, shown on a day
with no new lesson; the Talk role play as an optional extra. Not measured: the effect on retention
needs real usage data (§10).


### 16.7 四, 七, 九, 昨夜 and 毎年

**Revision 8 corrects this section (§17.5):** only 四, 七 and 九 merge; 昨夜 and 毎年 only gain accepted
readings; and the merge needs a synced done marker, or a reset is undone.

**Finding confirmed:** revision 6's "no merge" proposal hid the progress of a learner who studied
only the retiring item (for example 四 し). Revision 7: each is one item with several accepted
readings (四 よん / し, 七 なな / しち, 九 きゅう / く, 昨夜 ゆうべ / さくや, 毎年 まいねん / まいとし). The app already
accepts every `reading` row of a vocabulary item (`useReviewQueue`); `answers.mjs` checks each
reading with the app's own `evaluateReviewAnswer` (よん and し correct, よ incorrect …). The retiring
item merges through the replacement map (Part B Task 4). The four cases:

| Learner studied | What the merge does | What the learner sees |
| --- | --- | --- |
| neither | nothing | the kept item is new |
| only the kept item | nothing | progress as before |
| only the retiring item | its rows are copied verbatim to the kept item; the old rows stay | the progress of し shows on 四 |
| both | nothing: the kept rows stay | the kept item's own progress; the retired row is never served or counted |

A second run, a restore and a sync copy nothing more (the kept rows exist); gate A counts live
items only, so there is no duplicate credit. Part B Task 4 tests all of these. Content (not
generated here): the card says where each reading is used; the counter tables practise them.

### 16.8 What is still open

- Decisions 15, 18–27 (§8), each pending.
- The figures are a model: see §10 (revision 7 entries). Independent checks still needed: a native
  speaker's check of the level 1–3 card meanings, the request sentences and the cues; the
  POS-aware subtitle counts of the real build (Part A Task 1); the real level-test passages; real
  usage data for the days without new lessons.

## 17. What revision 8 changed (seventh review, 2026-12-15)

(Kept as published. §18 corrects §17.2, §17.3, §17.5 and §17.6; its table §18.6 lists each change.)

The seventh review was an independent review of revision 7. Each finding was checked again before
it was accepted. This section holds every revision 8 figure. **Simulation corrections** (§17.1)
change how the preview measures; **curriculum changes** (§17.2–§17.6) change the list. On the
frozen revision 7 list, the corrected engine is run apart from the curriculum changes, so the two
effects never mix. Facts, simulated figures, judgement and assumptions are marked as such. Every
new rule is a proposal until the operator approves it (§17.8). The local preview has a
"Revision 8 review" section with a filter box for every table named here.

Runs: 300 learners for 90-day runs, 50 for the 365-day runs, 20 for catch-up; seeds 1…N; the
app's own functions (`simcore.mjs`). The revision 6 and revision 7 exports are frozen fixtures
(`fixtures/FROZEN.sha256`); the reproduction scripts read only them. The preview's first table
(`r8-status`) says when a result is older than its inputs or a fixture changed.

### 17.1 Simulation corrections (engine only)

| Finding | Verdict | Correction | Effect on the frozen revision 7 list |
| --- | --- | --- | --- |
| p^(1/n) card chance | kept (revision 7) | — | — |
| Catch-up runs stop early (`sim.mjs`: the run stopped once everything was started and the level passed, so the "30-day" mean covered fewer days) | **confirmed** | every run observes 30 days; it stops only after day 30 (`catchup.mjs` fails on a shorter run) | Known mode, prompts a day (days 1–30): L5 87 → 98, L10 127 → 149, L15 169 → 199, L20 185 → 243, L30 320 → 381. Share mode: 123 → 124 at L5, the rest unchanged (those runs lasted 30 days anyway). The review's figures are reproduced exactly. |
| Catch-up bypasses the heavy cap (`simcore.mjs` appended catch-up items after planning) | **confirmed** | `planCatchUp`: the active part by `planLesson`, catch-up fills the slots left under the lesson's heavy cap (look-ahead as `planLesson`); empty slots go back to active work (the Part B Task 6 rule, now exact) | over-cap lessons in the first 30 days: L5 204 of 2,240; L10 257 of 3,000; L15 319; **L20 231 of 3,000** (the review's figure); L30 302 → **0** at every level. Medians unchanged (prompts, all-started day, next-level day). |
| Paired runs share no random numbers (ids by slug today, by entry in the new list) | **confirmed** (0 shared ids) | the stream key is the item identity: r:/k: character, v: JMdict entry, v:slug: an item that stays apart | today and the new list now share 638 radical, 1,947 kanji and 4,881 word streams |
| Unreached milestones counted as day 91 (`paired()`) | **confirmed** | the difference uses only learners who reached the day in both lists; a learner who reached it in one list only counts in the sign test (that list is earlier); counts of one-sided and neither are reported | revision 7 vs revision 8 baseline, Steady: no difference on any milestone (295 pairs; 5 learners reach price, buy and time in neither) |
| Causes of no-lesson days not recorded | **confirmed** | `noLessonCause` reads the planner's own input when a morning gives no lesson | §17.4 |

Regression tests (`simcore.test.mjs`, 15 tests, all pass): the card chance; the 30-day window (both modes); the
heavy cap over active and catch-up items for lesson sizes 1, 3, 5, 10 and 21 and several started
counts, with and without ready active work; the catch-up share over a day (10 of 21 for 5-, 3-, 1-
and 21-item lessons); a partial lesson; catch-up priority; censored pairs; shared item identities; a
recorded cause on every no-lesson day.

**First month (facts, confirmed):** the level-1 sentences hold **19** words, not 16 (revision 6 had 16;
revision 7 added ください, コーヒー and 水 and kept the old label in two tables, now corrected). With
order B at Steady, **195 of 300** learners reach level 2 with at least one of them not started
(日本語, 学生 and 何 なん most often). All ten starter words start on day 1 for only **128 / 197 / 294**
of 300 learners with 1-, 3- and 5-item lessons at Steady (`r8-first-month`): with small lessons the starter words spread over days 1–2. At Light (8 new items a day) all ten can never start on day 1, and at Relaxed (15) they did not for any learner: the first lesson gives five, then they share word slots with radicals. The starter order itself is kept for all 300 learners at every size (Light and Steady measured). Assumption kept: a learner does at least one lesson a day.

### 17.2 JLPT coverage: requirement → sense → item

**Finding confirmed:** all ten of the review's examples were wrong credits in revision 7. Causes:
the whole entry's glosses were compared with the row, unstemmed (くらい → 暗い "dark"); a tie went
to the lowest entry number (ぶどう → 武道 "martial arts"); a zero-score entry was still credited (粗,
強, 月並, 丸々); the form without する was tried together with the full form (制する → 制
"system"); and presence counted even when the card shows another sense (募る "to grow in
intensity", 〜増し "preferable", 〜寄り "a sumo technique").

**Revision 8 rule** (`jlpt_audit.py`; Part A Task 2): for each requirement unit (a tanos row can hold
two words or two spellings) the matcher tries the full form, then the form without a final する / と,
then the kana self-key, then the spelling alone; it scores every sense of every candidate entry
(stemmed gloss words; `stagr` honoured). A spelling-only match is never credited. A tie is broken
only by a unique common entry, else the unit is **unresolved**. A single entry with no shared word
is **needs-review**. Grammar units go to the grammar list. A unit counts (**verified**) only when
the list item's card shows the matched sense; an approved equivalence counts (**equivalent**); a
card proposal counts only after approval (**pending**). An entry counts once, at its easiest level,
when every row-sense of that level is taught. 200 hand decisions (`jlpt_reviewed.py`) settle the
N5–N2 ties, single entries and card gaps; each has its reason. Every unit, with its entry, sense,
item, card, evidence and status, is in `data/jlpt_audit.json` and in the preview table
`r8-jlpt-audit`. Regression tests: `jlpt_audit_test.py` (8, a fake index) and
`jlpt_audit_real_test.py` (4, the real output: the ten examples, "presence never counts", every
uncovered N5–N2 unit has an exception row, the N1 target counts only credited words);
`coverage_rules_test.py` still passes.

| List | Units | Grammar | No match | Unresolved | Words | Verified | Equivalent | Card proposal pending | Card lacks sense | Needs review | Kanji not taught | Not picked | Credited / denominator |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| N5 | 724 | 5 | 1 | 0 | 704 | 700 | 0 | 0 | 2 | 0 | 2 | 0 | 700 / 705 (99.2%) |
| N4 | 672 | 8 | 1 | 0 | 650 | 644 | 0 | 0 | 5 | 0 | 1 | 0 | 644 / 651 (98.9%) |
| N3 | 2,140 | 2 | 0 | 9 | 2,055 | 2,022 | 1 | 1 | 22 | 0 | 9 | 0 | 2,023 / 2,064 (98.0%) |
| N2 | 1,906 | 7 | 14 | 12 | 1,676 | 1,649 | 1 | 1 | 8 | 0 | 17 | 0 | 1,650 / 1,702 (96.9%) |
| N1 | 2,699 | 2 | 4 | 14 | 2,648 | 2,160 | 0 | 1 | 22 | 38 | 33 | 394 | 2,160 / 2,666 (81.0%) |

Denominator = words + no-match units + unresolved units (grammar units leave it). Coverage rounds
down. **Revision 7 → revision 8** (revision 7: credited / words matched, the N1 figure / rows; revision 8: credited / denominator): N5 702/704 → 700/705; N4 650/651 → 644/651; N3
2,046/2,056 → 2,023/2,064; N2 1,663/1,681 → 1,650/1,702; N1 2,168/2,657 → 2,160/2,666.

**Why the denominator moved (facts):** (1) grammar units leave it (くらい; ぐらい was credited to 暗い;
now the grammar point ぐらい at level 11); (2) a row with two words is two units, and two reading
variants of one entry are one word; (3) a unit with no defensible entry is unresolved instead of
credited to the nearest spelling (N1: 14). N1 words 2,653 → 2,648; unresolved +14; no match 4 →
4: **2,657 → 2,666 rows**. **N1 target:** 80% of 2,666 = **2,132.8 (so at least 2,133)** (unrounded); the build
asserts credited ≥ target; credited 2,160. The selection moved little: late share 0.69 → 0.70,
retired words 4,885 → 4,869.

**2,168 vs 2,126 (reconciled):** 2,126 was revision 7's target (80% of 2,657, rounded up); 2,168 was
what its matcher credited. Revision 8 credits 2,160 against a target of 2,132.8 (so at least 2,133).

**Exceptions (decision 15, recounted).** Revision 7: 31 N5–N2 words (29 with a kanji outside the
set, proposal "kana"; 2 card-meaning proposals, いとこ and おばさん) and 16 unmatched N5–N2 rows.
Revision 8: 68 words = the same 29 + 2, plus 37 entries whose card lacks the row's sense
(revision 7 counted them by presence; each has a card proposal or a "card lacks sense" status), and
37 rows = the same 16 unmatched rows plus 21 unresolved units. Every one is pending; the
release gate fails while one is pending.

**Not yet reviewed (open):** the N1 units that need a hand decision (needs-review 38,
card lacks sense 22 (+1 pending), unresolved 14) are not counted; a review can only raise N1 coverage.

### 17.3 Shopping: options A and B

**The options (proposals):** **A** moves いくら, 一つ and 二つ from level 3 to level 2, and さあ, ころ and
パーティー from level 2 to level 3. **B** = A + 時 とき and 時 じ to level 2 (とき before じ, the
same-spelling order), and ちょうど and この間 to level 3. Sizes stay 45 / 70 / 90; no kanji moves; no
other word changes level; JLPT coverage is the same as the baseline (`r8-shopping-options`).

**The review's isolated experiment, reproduced (fact):** on the frozen revision 7 export with only
the moved words' levels changed, revision 7's engine gives exactly the review's Steady figures
(Rev 7 / A / B): price 52 / 24 / 24, buy 53 / 30 / 30, time 54 / 54 / 36, level 3 day 50 / 50 / 51,
days with no new lesson 30 / 30 / 31, learners with a 7-day gap 177 / 177 / 181 of 300. Two
conditions were needed (assumptions about the review's method, found by testing): the moved-up
words come first in level 2 (at the end of level 2, price is day 26, not 24); and a level-2 test
passage holds the moved-up words in place of the moved-down ones (without this, no level-2 test can
open and nobody reaches level 3). The revision 8 engine gives the same figures (`r8-shopping-isolated`).

**Full rebuilds (`SHOP=A` / `SHOP=B` gen.py; 300 learners, 90 days, revision 8 engine).** Day the
milestone is introduced, median / P90:

| List | Pace | Ask a price | Buy one or two items | Give the time | Level 3 day | Days with no new lesson: median | Learners with a 7-day gap |
| --- | --- | --- | --- | --- | --- | --- | ---: |
| Revision 8 baseline | Light | 64 / 88 | 65 / 88 | 67 / 90 | 56 / 80 | 24 | 156 |
| Revision 8 baseline | Relaxed | 54 / 79 | 55 / 79 | 56 / 82 | 50 / 75 | 26 | 165 |
| Revision 8 baseline | Steady | 52 / 76 | 52 / 77 | 54 / 78 | 50 / 74 | 30 | 177 |
| Option A | Light | 32 / 44 | 32 / 44 | 67 / 90 | 57 / 80 | 24 | 159 |
| Option A | Relaxed | 27 / 41 | 31 / 45 | 57 / 82 | 51 / 75 | 26 | 167 |
| Option A | Steady | 25 / 43 | 30 / 48 | 54 / 79 | 50 / 75 | 30 | 180 |
| Option B | Light | 31 / 43 | 32 / 44 | 42 / 58 | 57 / 80 | 24 | 161 |
| Option B | Relaxed | 27 / 41 | 31 / 45 | 38 / 55 | 51 / 77 | 27 | 169 |
| Option B | Steady | 25 / 43 | 30 / 48 | 36 / 58 | 51 / 76 | 31 | 184 |

The revision 7 list gives the same figures as the revision 8 baseline in these 90 days (the
revision 8 list changes no level 1–3 word; paired difference 0 on every milestone at Steady).

**Paired, per learner (Steady):** A − baseline: price −24 days (P10 −42, P90 −17), all 300 earlier (5 reach it only with A); buy −20 (300 earlier); time unchanged (13 learners later); level 3 day unchanged at the median (16 later); days with no new lesson unchanged at the median (13 learners more, 2 fewer; sign test p = 0.007). B − baseline: price −24, buy −20, time −17 (P10 −32, P90 −3; 282 earlier, none later); level 3 day unchanged at the median but 37 learners later; days with no new lesson: 68 learners more, 18 fewer (p < 0.001). At Light, A brings price and buy 31 days earlier and B brings the time 24 days earlier.

**Per sentence (Steady, the baseline):** コーヒー、ください introduced day 4 (P90 5), Guru day 7 (P90 16); コーヒーをください introduced day 30 (P90 48), Guru day 33 (P90 55); コーヒーをお願いします day 38 / Guru 43; 水、ください day 7 / Guru 15; 水をください day 30 / Guru 33. A bare request (コーヒー、ください) comes weeks
before the one with を; neither "introduced" nor "Guru" means that a learner can say it.

**Recommendation (judgement): option A.** It brings "ask a price" and "buy one or two items" about
three to four weeks earlier at every pace, for nearly no cost (level 3 day unchanged at the median;
a few learners a day later; days with no new lesson unchanged at the median). Option B adds "give
the time" about 2½–3½ weeks earlier, but it costs more: more learners reach level 3 later and have
more days with no new lesson, it puts the 時 とき / じ pair (two cues) into a 70-word level, and it
moves two useful words (ちょうど, この間) out of level 2. Choose B only if telling the time in the
first month matters more than a slightly slower level 2 (decision 41).

### 17.4 Days without new lessons: why, and what to offer

**Measured (simulation; 300 learners, 90 days, order B, the revision 8 engine).** A "no-lesson
morning" is a studied day on which the planner has nothing startable. The app's allowance always
gives the first lesson of a day, so a review backlog never causes one. The cause is read from the
planner's own input at that moment; the conditions overlap.

| List | Pace | Mornings (300 learners) | Per learner: median (P10–P90) | Learners with a 7-day gap | Primary cause: kanji waits for radicals / word waits for kanji / nothing left | Any morning with a word waiting for kanji | Catch-up left, none ready |
| --- | --- | ---: | --- | ---: | --- | ---: | ---: |
| Revision 8 baseline | Light | 7,082 | 24 (12–38) | 156 | 4,681 / 2,304 / 97 | 6,984 | 324 |
| Revision 8 baseline | Relaxed | 8,286 | 26 (16–40) | 165 | 5,561 / 2,612 / 113 | 8,163 | 582 |
| Revision 8 baseline | Steady | 9,265 | 30 (18–45) | 177 | 6,637 / 2,445 / 183 | 9,069 | 818 |
| Option A | Steady | 9,329 | 30 (18–45) | 180 | 6,656 / 2,490 / 183 | 9,133 | 818 |
| Option B | Steady | 9,487 | 31 (18–45) | 184 | 6,670 / 2,627 / 190 | 9,284 | 786 |

Review prompts on such a morning: median 19 (Light), 19 (Relaxed), 21 (Steady). Milestones already
introduced before the first such morning: median 4 (Light, Relaxed), 2 (Steady).

**Review's counts (Steady, revision 7):** 9,263 mornings, 183 with no candidates, 9,067 with words
waiting, 6,635 with kanji waiting. Revision 8 engine on the frozen revision 7 list: 9,266 / 183 / 9,070 / 6,638 (the
heavy-cap fix moves a few lessons). **Confirmed.**

**Why (fact):** nearly every such morning has a word that waits for its kanji to reach Guru, and
most also have a kanji that waits for its radicals to reach Guru; only about 2% have nothing left
below the level gate. The wait is the Guru step of the prerequisites (radical → kanji → word), not
the allowance and not the catch-up share. A faster pace reaches the wait sooner.

**Options, all outside SRS (judgement):**

| Activity | What the learner gets | Offline | SRS effect | Material on the first such day (median milestones introduced) | Cost | Assessment |
| --- | --- | --- | --- | --- | --- | --- |
| **Blocked-prerequisite explanation** | Home says what is waiting and when it frees: "行 opens when 彳 reaches Guru (next review tomorrow 08:00)". | yes | none | not needed | low: the planner input already holds the blocked items; the due time is in `srs_states` | Answers the real cause of nearly every such morning; no content work. **First.** |
| Guided listening | Plays introduced sentences (objective and milestone sentences) with on-device TTS; tap for reading and meaning. | yes | none | 2 (Steady) to 4 (Light, Relaxed) | a sentence list per level (exists in the build) and a player | Useful from week 2; thin in week 1. |
| Sentence practice | Builds an introduced sentence from tiles, or fills a gap. | yes | none (no grade) | same | a small exercise screen | Active recall of whole requests; never touches SRS. |
| Talk role play | A short scenario with introduced words. | no (network, BYOK key) | none | same | a prompt per milestone | Optional extra only. |

**Recommendation (decision 42):** the blocked-prerequisite explanation first, then guided listening
and sentence practice; all offline and outside SRS. Not measured: the effect on retention.

### 17.5 Migration: a reset must stay a reset

**Finding confirmed (code reading; no learner database was used).** Revision 7's merge rule copies
the retiring item's rows when the kept item has none, and calls "the kept rows exist" its done
marker. A deliberate reset removes those rows, so the copy runs again:

1. 四 し (`shi-num`, id 856) is Known with no SRS row (placement, import and "Mark all as Known" make
   such rows).
2. The merge step copies the row to 四 よん (`yon-v`, id 999).
3. The learner sets 四 よん to "Not started". `StudyStatusControl` calls `clearStudyStatus`, which
   deletes the `item_study_status` row and keeps no tombstone (the CHECK allows `not_started`, but
   nothing writes it).
4. The next start, restore or sync runs the step again: the old row is there, the kept row is not,
   so it copies again. The reset is undone.

**Options compared:**

| Option | Result | Why |
| --- | --- | --- |
| A. A per-device marker (a `user.db` row "merge done") | fails | It does not travel: a restore or a second device has no marker and replays the copy. |
| **B. A synced marker and one owner of the step (recommended)** | works | Below. No new table or column. |
| C. A reset tombstone (`not_started` row) | works, wider | Every reader that treats "row present" as studied (counts, Browse filters, sync `isKnownRow`) must learn the new value. |
| D. Delete the merge source when it is copied | fails | Offline race: device B copies, then pulls A's reset; the three-way merge keeps B's local add (the base has no row) and the reset is lost. |
| E. Derive the kept item's progress at read time | too broad | Every progress reader (queue, Browse, stats, sync) must know the merge map for ever. |

**Recommended design (Part B Task 4):**

- Marker: the preference `item_merges_applied`, a sorted JSON list of the old slugs whose merge has
  run. A pair runs at most once per learner: the step applies the copy rule only when the old slug
  is not in the marker, and then adds the slug (copied or not). The key syncs and is in every backup;
  `mergePreferences` merges it as a union (the `seenUnlockedPassageIds` pattern), so no device can
  forget a merge that another device ran.
- One pure step on `BackupData` (`core/sync/itemMerges.ts`), with one owner on each path: the sync
  runner applies it to the merged file before the write, the base and the push; restore applies it
  to the parsed backup before `writeRestore`, inside the restore transaction; the first start
  applies it only on a device that is not signed in. A signed-in device waits for its first sync, so
  the step sees the other devices' markers and resets.
- Transaction ownership: sync and restore keep their single existing transaction; the first-start
  path has one `withTransactionSync`. No nested transaction.
- Known limit (accepted): a device still on the old app that studies the retiring item after another
  device ran the merge keeps that new progress on the retired item. Rejected refinement: a content
  hash per old slug (a map that two devices can disagree on).
- Tests (isolated fixtures only): the reset survives a relaunch (with and without an SRS row), a
  restore of a backup made after the reset, a sync with a second device and the offline race; a
  pre-upgrade backup copies once; the marker merges as a union; a second run changes nothing; both
  items studied keep the kept rows; "Mark all as Known" and then a reset does not replay.

**Corrected requirement: three merges, five multi-reading items.** Only 四 し → 四 よん, 七 しち →
七 なな and 九 く → 九 きゅう are merges (a retiring item exists). 昨夜 (`v-yuube`, ゆうべ) and 毎年
(`mainen`, まいねん) are already one item each in today's curriculum: they only gain the accepted
readings さくや and まいとし, with no retiring id and no merge pair. Revision 7's Part A Task 5 and
Part B Task 4 listed them as merges; both plans are corrected. §16.7's sentence "a second run, a
restore and a sync copy nothing more (the kept rows exist)" is wrong after a reset; this section
replaces it.

### 17.6 Editorial: levels 1–10, the manifest, cues

**Hard pins (fact):** 150 of the 205 level 1–3 words are hard pins: level 1 45 of 45, level 2 51
of 70, level 3 54 of 90. The other 55 come from the frequency rule (31) and today's-level soft pins
(24).

**The beginner manifest (applied in the preview).** `data/beginner_manifest.json` lists every level
1–3 item in teaching order: identity (the JMdict entry; today's slug for an item that stays
apart), reading, card, register label, level, order, reason, JLPT level and prerequisites (each
kanji and its level; radicals come with the kanji). `beginner_manifest_reviewed.json` is the copy
that AI review read (status: proposal, not approved). **Guard:** the build fails when levels 1–3
differ from the reviewed copy (an item in or out, or a new level, reading, card or label) and
`review_notes.MANIFEST_CHANGES` does not name the item with a reason. A change in the subtitle
counts or the JLPT lists can no longer replace a reviewed beginner word silently. A shopping
variant (A or B) only reports its changes. Part A gets the same guard (decision 33).

**Changes applied (each explained):**

| Item | Change | Why |
| --- | --- | --- |
| ください | label "honorific" → "polite request" | JMdict tags it honorific (from くださる); the card says what a learner uses it for. |
| ばか | label "rude (an insult)"; level 4 → 15 | JMdict has no tag on its first sense, so it had no label. With the label, the existing register rule applies (rough words from level 15, as くそ and お前). Alternative: keep it at level 4 with the label (decision 34). |
| 時分 | no pin (revision 7 pinned it to level 6) | Without the pin, the frequency rule does not pick it (subtitle rank 19,335, no JLPT row), so it leaves the list (today's item retires). Revision 7 said "its soft pin keeps it by level 20": wrong, a soft pin holds only words that the rule picks (decision 26). |
| お父 おとう | leaves the list | A tokenizer fragment of お父さん (the existing fragment rule). |

**Read by AI review (proposals, not applied):** all 205 level 1–3 cards; seven small changes are
proposed (`r8-l13-cards`: お願いします and さん labels; 時 とき "time; when"; ころ, どちら, タバコ,
着物). The questionable level 4–10 words (68) each have a verdict in `r7-levels-4-10-questionable`: keep, card, later (a floor) or out.
Proposed "out": the four number + counter items in full-width digits (１０分, ３０分, ７時, ９時;
their irregular readings belong to 分 and 時 as examples). Proposed "later": 所 しょ, 父上, 祖, 上
うわ, 下 もと, 医, 院. Conventional expressions stay; fragments stay filtered. The kanji budget is
unchanged (2,050).

**Cues (levels 1–3 complete).** Before: 243 words need a cue; 25 pass; 218 to write; 7 of them in
levels 1–3 (ある, そば, 事, 君 きみ, 後 あと, 時 とき, 時 じ). Now: 243 need a cue, 32 pass, 211 to write (all past level 3), 0 fail. Every level 1–3 word that needs a cue has one, and it passes the build's check:

| Word | Cue |
| --- | --- |
| ある | ペンが【ある】 |
| そば (near) | ドアの【そば】 (checked by AI review: the tokenizer reads kana そば as 蕎麦 "soba"; the check skips only that misreading) |
| 事 こと | 日本の【事】 |
| 君 きみ | 【君】は学生ですか |
| 後 あと | 【後】五分 (あと五分 "five more minutes") |
| 時 とき | その【時】 |
| 時 じ | 三【時】です (さんじ) |

Rechecked: 今 (【今】、何時ですか; こん cannot stand alone), 分 (五【分】です; ごふん, and 五分 ごぶ
"even" is rare), 来る (先生が【来る】; きたる is attributive), 間 (その【間】: spoken そのあいだ; そのかん
is formal writing; a spatial cue 本とペンの【間】 needs と, which comes at level 3). Cues past level 3
are content work and are not written here.

### 17.7 Corrections to earlier text (contradictions removed)

| Revision 7 text | Fact | Now |
| --- | --- | --- |
| "the 16 sentence words" (two revision 7 tables) | revision 6 had 16; revision 7 has 19 (ください, コーヒー, 水 added) | 19; the revision 6 tables keep 16 (historical) |
| "79 of 79 sentences" and "82 of 82" | 79 = revisions 4–6; 82 = revision 7 (three request sentences added) | 82 of 82 and 32 of 32 negative cases (revision 8; each figure now names its revision) |
| "29 JLPT exceptions" and "31 exception words" | 29 kanji-outside-the-set words + 2 card-meaning proposals = 31 (revision 7) | revision 8 counts in §17.2 |
| "58 merge and 12 others" (Part A Task 3) and "61 merge and 9 stay apart" (§5.6) | 58/12 = revision 6; 61/9 = revision 7 | 61 merge, 9 stay apart (revisions 7 and 8) (Part A Task 3 now says so) |
| "四, 七, 九, 昨夜 and 毎年 … merge" | 3 merges; 昨夜 and 毎年 are single items | §17.5 |
| "a second run, a restore and a sync copy nothing more (the kept rows exist)" (§16.7) | false after a reset | §17.5 |
| "its soft pin would keep 時分 by level 20" (§16.4) | a soft pin holds only words the rule picks | 時分 leaves the list (§17.6) |
| "Not reached by day 90 counts as day 91" (paired tables) | biased | censored pairs (§17.1) |
| JLPT "N1 2,168 (target 2,126)" | revision 7 credited wrong senses (§17.2) | §17.2 |
| Catch-up "prompts30Known 185 at level 20" | early stop | 243 (§17.1) |
| Starter guarantee "the first lesson is the ten starter words" | true for 5-item lessons (all ten on day 1 for 294 of 300); with 1- and 3-item lessons the order is kept but they spread over two days (128 and 197 of 300 start all ten on day 1) | stated per lesson size (§17.1) |
| Approval status | unchanged: implementation is not approved | header |

### 17.8 Decisions for approval (revision 8)

Each is a proposal until the operator approves it. Earlier pending decisions (15, 18–27) stay
pending; decision 15 now holds the revision 8 exception counts (§17.2).

28. **JLPT matcher and the reviewed decisions** (§17.2; Part A Task 2): the requirement → sense →
    item rule and the 200 hand decisions (199 for N5–N2, 1 for N1: 137 name an entry, 40 propose a card, 21 leave a row unresolved, 2 name a grammar point) in `jlpt_reviewed.py`.
29. **N1 target:** 80% of the revision 8 N1 denominator, unrounded (2,132.8 of 2,666; credited 2,160).
30. **The card proposals that would make a JLPT sense count** (`r8-jlpt-audit`, status pending /
    sense-not-on-card): approve, reject or change each.
31. **Simulation corrections** as the measurement basis (§17.1; no product change).
32. **Catch-up heavy cap:** one cap per lesson for active and catch-up items (Part B Task 6).
33. **Beginner manifest and its guard** (Part A Task 5; §17.6).
34. **ばか:** level 15 by the register rule (preview) or level 4 with the label.
35. **時分:** leaves the list (preview), or a pin.
36. **Labels and cards:** ください "polite request" (preview); the seven level 1–3 card proposals.
37. **Levels 4–10 verdicts** (68 words): the four "out" and seven "later" proposals.
38. **Cues:** the seven new level 1–3 cues; the hand check of そば; その間 kept for 間 あいだ.
39. **Migration:** the synced done marker and one owner per path (Part B Task 4; §17.5).
40. **Multi-reading:** three merges; 昨夜 and 毎年 gain accepted readings only.
41. **Shopping:** option A (recommended), option B, or neither (§17.3).
42. **Days without new lessons:** the blocked-prerequisite explanation first, then guided listening
    and sentence practice, all outside SRS (§17.4; replaces the order of decision 27).

### 17.9 What is still open

- Not tested: the app itself (no production code changed); real learner data; a native speaker's
  check of cards, cues and request sentences; the POS-aware subtitle counts of the real build.
- The N1 rows that still need a hand decision (`needs-review`, `unresolved`, `sense-not-on-card` at
  N1) are not counted; reviewing them can only raise N1 coverage.
- Cues past level 3 (content work).

## 18. What revision 9 changed (eighth review, 2026-12-15)

The eighth review was an independent review of revision 8. Each finding was reproduced before any
change. Revision 8's preview, data and these three documents are frozen, read-only, in
`.workbench/level-preview-rev8-backup/` (118 files, SHA-256 in `FROZEN_R8.sha256`). Revision 8's
three word lists are fixtures too (`fixtures/FROZEN.sha256`). **The revision 9 word lists are equal
to revision 8's**, so every revision 8 simulation still describes them; the preview's first
revision 9 table (`r9-status`) fails when that stops being true. Only these three documents and the
local preview changed. No production file, content or learner data was touched. Every new rule is a
proposal (§18.7). The preview has a "Revision 9 review" section with a filter box.

Labels: **fact** = read from code or data, or reproduced; **simulated** = the preview's model (300
learners, 90 days, seeds 1–300, the app's own functions); **judgement** = an opinion.

### 18.1 Migration: a marker does not remove a copy that is already there

**Finding reproduced (fact).** `.workbench/level-preview/migration/model.mjs` runs the app's own `mergeSyncData`
(`mobile/src/core/sync/`, bundled unchanged by `migration/build.sh`) on synthetic devices only. Device
A reset 四 よん (`yon-v`); device B copied 四 し (`shi-num`) Known to 四 よん while signed out; both
markers name `shi-num`. With no base, or a base that holds only 四 し, `mergeRows` sees B's 四 よん
row as a local add (`keep_local`) and keeps it with no dialog. The marker stops a second copy, but
B's copy stays and A's reset is lost. Revision 8's test text ("the reset wins: the marker in the
merged preferences stops the copy") was wrong.

**Second gap (fact, code reading).** Revision 8 ran the step only after `mergeSyncData`. Three runner
paths push without a merge: revision 0 (empty account), the 204 path (remote unchanged) and a pending
restore. Revision 8 also made a signed-in device wait for its sync at first start. So a signed-in
learner whose remote never changes would never get the copy.

**Facts about the app that the rule must respect.** "Not started" (`clearStudyStatus`) deletes the
status row only; the SRS row stays ("its review history is kept"). With no base, the existing merge
keeps a row that is on one side only, and asks one dialog when both sides have different rows.

**Options compared** (simulated on the real merge; 24 cases: status-only and status + SRS rows; no
base and a base with only 四 し; table `r9-migration`):

| Option | Cases as expected | Fails on |
| --- | ---: | --- |
| Revision 8: the step on the merged file; synced marker | 10 of 24 | the offline race (4 cases); A's re-study after its reset (a dialog about derived rows); B's reviews after the copy; an old-app remote (the copy keeps stale progress); two devices that copied different old rows (a dialog) |
| The step on the base too | 21 of 24 | B reset, the remote file comes from the old app: that file has no marker, so the merge "deletes" the marker and the copy replays |
| A reset tombstone (`not_started` row) | not modelled | the reset of the status row becomes a dialog, the SRS row still syncs, and every "row present" reader must learn the value (§17.5 option C) |
| **Revision 9 (proposal): the step on base, local and remote before the merge, and on the result** | **24 of 24** | — |

**The revision 9 rule (Part B Task 4).**

- The pure step (`applyItemMergesToData`, unchanged from revision 8: a pair runs once per learner;
  it copies only when the kept item has no row; it then adds the old slug to the marker) runs on
  **every input of the sync merge**: base, local and remote; then `mergeSyncData`; then the step on
  the result. A copy then has a common ancestor, so it is never a one-sided add: A's reset and A's
  re-study win over B's untouched copy, and both resets and both copies agree.
- **No base** (first sync of a device with progress, for example after an offline sign-in): before
  the merge, a side's unmodified copy (its kept rows equal the copy of its own old rows) gives way
  when the other side's marker names the pair and both sides hold the same old rows. The other
  side's kept state (none after a reset, or a re-study) is then the informed state.
- **First start:** every device runs the step, signed in or not. The "a signed-in device waits"
  rule is removed. So the push paths (empty account, unchanged remote) push data that already has
  the copy and the marker.
- **Restore:** unchanged: the step runs on the parsed backup, inside the restore transaction. A
  backup made before the upgrade copies once; a backup made after the reset keeps the reset. A
  restore replaces the data, so an old backup brings back its old state (stated, not a defect).
- **Retries** read the same inputs again; the step is pure, so a retry gives the same result, and a
  second merge of the result changes nothing (checked for the 22 no-dialog cases).
- The marker merges as a union (as revision 8).

**Accepted limits (stated).** With no base, B's reviews of its copy against A's reset keep B's rows
(the existing two-way rule keeps a one-sided row); two different real SRS rows still give the
existing dialog. These are the app's normal rules for any item; the merge pair now behaves like an
ordinary item.

**Obsolete references reconciled.** Part B no longer names `applyItemMergesInTransaction`,
`applyItemMerges`, "kept rows already exist" or `copied === 0` as the done signal. §5.6's sentence
"the copy is the same on every device, so a sync sees the same row content (no conflict)" is wrong
when the old rows differ or after a reset; this section replaces it.

### 18.2 JLPT coverage: the card must name the row's sense

**Findings verified (fact; JMdict senses and the displayed cards):**

| Row | Revision 8 credit | Why it was wrong | Revision 9 |
| --- | --- | --- | --- |
| 横 N5 "beside; side; width" | card "horizontal (as opposed to vertical)" | the card is sense 0; the row is senses 1–3; the shared word was "opposed" | card lacks sense |
| 一方 N3 "on the other hand; meanwhile" | card "one (esp. of two) / the other / one way" | the card is sense 0; the row is senses 1–2; shared word "other" | card lacks sense |
| パート N1 "part-time job" | card "part" | the card is sense 0; the row is senses 1–2; shared word "part" | card lacks sense |
| ダンプ N1 "dump truck" | card "dump" | sense 0 against sense 1; shared word "dump" | card lacks sense |
| 仰ぐ N1 "to look up (to), to respect; to ask for" | card "to look up (at)" | the card is sense 0 (physical); "look up to" is sense 1 | card lacks sense |
| 上げる N5 "to raise, to lift" | item あげる, card "to give (up/out)"; shared word "up" | the raising card is the item that stays apart, 上げる "to raise" | verified by 上げる "to raise" |
| 〜寄り N1 | a revision 8 reviewed decision ("the card shows it") | the displayed card is the sumo sense; the decision named no card text | needs review |

**Revision 9 rule (proposal; `jlpt_sense.py`, used by `jlpt_audit.coverage_status`; Part A Task 2).**
English word overlap alone cannot name a sense. Each part of the row meaning and of the card (split at
`;`, `,` and ` / `) is matched to the entry's senses: first an exact gloss, then the gloss without its
bracket note, then shared content words (generic words such as "other", "up", "opposed" do not
count). A row counts (**verified**) when its row and the displayed card say the same text (within
one entry the same English names the same sense; not when both carry a bracket note, so 仰ぐ "look up
(to)" and "look up (at)" stay apart), or name a common sense with an exact gloss on at least one side.
Shared words alone are a **weak match** (not counted). A **reviewed decision** counts only when the
card passes that check or the card text it names (`card "..."`) is the displayed card; otherwise its
evidence is stale or unpinned (**needs review**). Revision 8's word check (`card_teaches`) stays only
to write new-word cards (unchanged, so no beginner card moved) and to show what revision 8 credited.

**Tests.** `jlpt_audit_test.py` (12): the six findings above with the outcome written down by hand
before the rule ran, each also shown to pass revision 8's check; the raising card; "look up to";
same text; a weak match; a reviewed decision pinned to another card. `jlpt_audit_real_test.py` (6,
the real output): the same cases plus hand-expected negatives (物理 "physics" / card "laws of nature";
給仕 "waiter" / "waiting on a table"; 漢和 / "China and Japan") and positive controls (犬, 上がる, 来る,
ああ); every credit has an exact gloss on one side, the same text, or a pinned decision; one
definition in every table.

**Weak matches at every level (fact).** 158 units changed status (table `r9-jlpt-changes`): 156 lose
credit (N5 21, N4 19, N3 43, N2 44, N1 29), 1 gains it, 1 moves between uncounted outcomes. Of the
reviewed decisions, 84 are pinned to the displayed card and 17 pass the card check; 33 name another
card text and 6 name none (now needs review).

**One definition of credit (fact).** Revision 8 had two: the audit table (§17.2) and the selection's
count (`credit_ok`: any one row of an entry, one shared word), which the build log and the shopping
table printed (N5 699, N4 645, N3 2,027, N2 1,653, N1 2,160). Revision 9: the audit, shopping and
90% tables all use the audit's credit; raw presence is a separate, labelled column (`r9-jlpt-credit`).

| List | Revision 8 audit | Revision 8 build log / shopping | Revision 9 credited / denominator | Strict | Raw presence (not credit) | Card lacks sense | Weak match | Needs review |
| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| N5 | 700 | 699 | 680 / 705 | 96.4% | 702 | 7 | 9 | 6 |
| N4 | 644 | 645 | 628 / 651 | 96.4% | 649 | 10 | 6 | 5 |
| N3 | 2,023 | 2,027 | 1,981 / 2,064 | 95.9% | 2,044 | 44 | 2 | 18 |
| N2 | 1,650 | 1,653 | 1,611 / 1,702 | 94.6% | 1,657 | 32 | 0 | 15 |
| N1 | 2,160 | 2,160 | 2,133 / 2,666 | 80.0% | 2,220 | 44 | 0 | 43 |

**N1 threshold (fact).** Denominator 2,666 (2,648 words + 4 no match + 14 unresolved). Target =
ceil(0.8 × 2,666) = **2,133** (an integer; the build and the table use the same denominator,
asserted). Credited **2,133**; **margin 0**. The target rule still chooses the late share 0.70, so
the list is unchanged. Risk: one lost N1 credit fails the build. Reviewing the N1 words that are not
counted (needs review 43, card lacks sense 44) can only raise it. An intermediate rule without the
same-text test credited 2,126 (margin −7); its target rule chose 0.71, which took 48 words out, put
47 in and moved 1,552 words to other levels from level 9 on. It was rejected because it refused
identical texts (五つ "five things" / card "five things").

**90% by level.** Credited, over the denominator: N5 level 21, N4 25, N3 45, N2 49, N1 never.
Revision 8 printed raw presence over the words (N5 20, N4 25, N3 40, N2 43); the preview now labels
those as presence.

**Exceptions (decision 15, recounted).** 185 N5–N2 words (revision 8: 68) and 37 rows (unchanged):
every N5–N2 word that is not credited is a pending exception (a card proposal, a pinned reviewed
decision, or kana for a kanji outside the set). The release gate fails while one is pending.

### 18.3 Shopping A and B: a fair comparison

**Method (simulated).** Revision 8's original results are kept (§17.3). `repro/shop_fair.mjs` repeats
the 90-day paired runs (300 learners, three paces) and changes only the level-2 test passages. Two
bases: the frozen revision 8 rebuilds (SHOP=A / SHOP=B) and the isolated variant (only the moved
words' levels change). Passage sets: **common** (the review's: さあ, ころ, パーティー, ちょうど → する, ある,
いる, どこ; every variant); **kanji** (来月, 今月, 下がる; every variant); **shopping** (いくら, 一つ, 二つ;
A and B); **time** (shopping + 時 じ, 時 とき; B); **own** (each list's own gen.py passages = revision 8).
"Shopping A / B" are word moves; "lesson order B" is the level-1 teaching order. They are different
things.

**Reproduced (fact).** Common set, Steady: level 3 day 50 for baseline, A and B; give the time day
54 / 54 / 36 (both bases; `r9-shop-checks` fails otherwise).

**Results (simulated; rebuild base, common set; `r9-shop-fair`):**

| Pace | Level 3 day (all three) | Learners ≥ 7 days later at level 3 (A, B) | Ask a price: baseline → A, B | Give the time: baseline → B | Not reached by day 90: price, time (baseline → A / B) | Month one, introduced / recalled (of 300): price (A, B); time (B) |
| --- | --- | --- | --- | --- | --- | --- |
| Light | 56 (P90 80) | 0, 0 | 64 → 32, 31 | 67 → 42 | 23, 29 → 0, 2 (B) | 125–130 / 91; 8 / 1 |
| Relaxed | 50 (P90 75) | 0, 0 | 54 → 27, 27 | 56 → 38 | 11, 13 → 0, 1 | 190 / 174; 61 / 52 |
| Steady | 50 (P90 74) | 0, 0 | 52 → 25, 25 | 54 → 36 | 5, 5 → 0, 1 | 213 / 202; 93 / 51 |

Buy one or two items: 65 / 55 / 52 → 32 / 31 / 30 (A and B). Days with no new lesson, median: equal
for all three (24 / 26 / 30). Learners with a 7-day gap: 156 / 165 / 177 (baseline) and 156 / 164–165
/ 176 (A, B).

**Where revision 8's cost came from (simulated).** Learners ≥ 7 days later at level 3 than the
common baseline, Light / Relaxed / Steady: kanji set 4 / 7 / 9 **for the baseline too**; own
passages A 4 / 7 / 9, B 7 / 17 / 23; time set (B) 4 / 11 / 14; shopping set 1 / 1 / 0 (rebuild).
Learner 253 reaches level 3 on day 46 with the common set and on day 67 with the kanji set (every
variant) and with A's and B's own passages. Learner 160 reaches it on day 50, and on day 83 with the
time set or B's own passages, after a 31-day run without new lessons (`r9-shop-seeds`). The delaying
sets put words from late in level 2's teaching order (positions 38–58 of 70: 下がる, 今月, 来月, 時)
into the first test passage; the common and shopping sets add words at positions 5–21. The preview's passage
builder takes the level's most frequent words, not its first-taught words, so A's and B's rebuilds
drew late words when さあ, ころ and パーティー left.

**Recommendation (judgement, changed): shopping B**, with level-2 test passages built from words
taught early in level 2. With equal passages, A and B cost nothing at level 3 at any pace and B
brings "give the time" 18–25 days earlier; revision 8's case against B (37 learners later at level
3, more days without lessons) came from its passages. B's remaining costs are unchanged: the
時 とき / じ pair needs two cues in a 70-word level (both written and passing, §17.6), and ちょうど and
この間 move to level 3. Choose A if those costs matter more than the time. The passage rule applies
to the baseline and A too. Not measured: real passages (the preview's are proxies).

### 18.4 The beginner manifest and the cues

**Finding reproduced (fact).** Revision 8's manifest differs from the simulator's teaching order at
**33 / 38 / 39** positions in levels 1 / 2 / 3 (`manifest_order.test.mjs`; the 39 needs 十 とお matched
by its slug: by raw id it is 40). Causes: the manifest sorted words by a second kanji order (by
level only, not strokes) and left out the essential-first step of lesson order B; its guard compared
level, reading, card and label only, so an order change was never caught.

**Revision 9 (preview).** The manifest's order is the simulator's order (the export order with lesson
order B on top). The reviewed copy took that order; nothing else changed (`repro/r9_reviewed_order.py`
fails if another field differs; 110 positions moved = 33 + 38 + 39). The guard (`manifest_guard.py`)
now also compares form, teaching position (rank), kanji prerequisites and starter position. Tests:
`manifest_guard_test.py` (8: each kind of drift, a named change, the ten starters) and
`manifest_order.test.mjs` (5: both manifests equal the simulator order; the ten starter words lead
level 1 in the operator's order; revision 8's 33 / 38 / 39). The ten starters keep places 1–10. The
guard also caught two card changes that an early revision 9 draft made (アパート, そうです); the card
writing was then left as revision 8.

**Cues: meaning as well as reading (fact).** Revision 8 checked a cue's reading and levels only.
【後】五分 reads あと but shows "five more minutes" (the "more" sense), not the card's "after; later".
Now each level 1–3 cue has the meaning it shows, written by hand, and the build checks that it names
the card's sense; a failing level 1–3 cue stops the build. Drafts for 後 あと: 【後】で is the grammar
point あとで (level 7); 【後】から needs から (level 4); その【後】 passes the check but is also read
そのご, the reading of its sibling 後 ご; **【後】にします** ("I will leave it for later") passes. All 21
level 1–3 cues pass reading, level and meaning (`r9-cues`). Not checked: a native speaker.

### 18.5 Reproduction scripts stop on a failure

**Finding reproduced (fact).** Revision 8's `run_all.sh` ran its tests as `a && b && echo` under
`set -e`. Bash does not stop for a failure inside such a chain, so a failing test let the run go on.
Now every command is on its own line; `repro/run_r9.sh` checks the frozen inputs (revisions 6–8),
runs the migration model, the fair shopping runs and their report, and the revision 9 tests; each of
these exits 1 on a failed expectation.

### 18.6 Corrections to revision 8 text

| Revision 8 text | Fact | Now |
| --- | --- | --- |
| "offline race → the reset wins (the marker in the merged preferences stops the copy)" (Part B Task 4) | the merge keeps B's copy | §18.1 |
| "a signed-in device waits for its first sync" (§17.5) | the push paths then never copy | every device runs the step at first start (§18.1) |
| "the copy is the same on every device, so a sync sees the same row content (no conflict)" (§5.6) | false after a reset, or when the old rows differ | §18.1 |
| JLPT credited N5 700, N4 644, N3 2,023, N2 1,650, N1 2,160 (§17.2) | one shared English word was enough | §18.2 |
| "JLPT coverage is the same as the baseline" (§17.3) and the build log's coverage | a second definition of credit | one definition (§18.2) |
| N1 "target 2,132.8 (so at least 2,133); credited 2,160" | the integer target is 2,133; revision 9 credits 2,133 | margin 0 (§18.2) |
| "90% of all the JLPT words are taught by level N5 20 …" (§5.12) | raw presence | credited: N5 21, N4 25, N3 45, N2 49 (§18.2) |
| Shopping: "option B costs more: more learners reach level 3 later" (§17.3) | the cost came from B's passages | §18.3 |
| The beginner manifest "lists every level 1–3 item in teaching order" (§17.6) | not the simulator's order (33 / 38 / 39) | §18.4 |
| Cue 【後】五分 "passes the build's check" (§17.6) | it shows another sense | 【後】にします (§18.4) |
| run_all.sh "any failing step stops it" | not for `&&` chains | §18.5 |

### 18.7 Decisions needed next (revision 9)

Each is a proposal. Decisions 15 and 18–42 stay pending; these replace parts of 28, 33, 38, 39 and 41.

43. **Migration rule** (replaces the owners in 39): the step on base, local and remote before the
    sync merge and on the result; with no base, an unmodified copy gives way to an informed other
    side; every device runs the step at first start (§18.1).
44. **JLPT credit rule** (replaces the card check in 28): the card must name the row's sense (same
    text, or an exact gloss on one side); a reviewed decision must name the displayed card text
    (§18.2). This makes 156 units uncounted and leaves N1 at margin 0. Choose: accept the margin, or
    first review the 87 uncounted N1 words (card proposals and pinned decisions).
45. **Shopping** (replaces 41): shopping B (recommended now) or A, and the rule that level-2 test
    passages use words taught early in level 2 (§18.3).
46. **Manifest order and guard** (adds to 33): the manifest uses the simulator's order; the guard
    compares form, rank, prerequisites and starter position (§18.4).
47. **Cue for 後 あと** (adds to 38): 【後】にします, and the meaning check for every cue (§18.4).

### 18.8 What is still open

- Not tested: the app itself (no production code changed); the migration rule in `syncRunner.ts`
  (the model calls the real merge, not the runner); real learner data; a native speaker's check of
  cards and cues; real level-2 passages (the preview's are proxies).
- The uncounted JLPT units (card lacks sense, weak match, needs review) wait for card proposals or
  pinned decisions; at N1 a review can only raise coverage.
- The passage rule rests on five passage sets; the mechanism (which word in which passage decides the
  test day) is not isolated further.

## 19. What revision 10 changed (ninth review, 2026-12-15)

The ninth review was a focused review of revision 9. Each finding was reproduced before any change.
Revision 9's preview, data and these three documents are frozen, read-only, in
`.workbench/level-preview-rev9-backup/` (154 files, SHA-256 in `FROZEN_R9.sha256`; the documents as
they were before this revision). **The word lists are still revision 8's**, so every revision 8 and 9
simulation still describes them. Only these three documents and the local preview changed. No
production file, content or learner data was touched; nothing was committed. Every new rule is a
proposal (§19.8). The preview has a "Revision 10 review" section with a filter box.

Labels as in §18: **fact** = read from code or data, or reproduced; **simulated** = the preview's model
(300 learners, 90 days, seeds 1–300, the app's own functions); **judgement** = an opinion.

### 19.1 The reproduction scripts parse

**Finding reproduced (fact).** `repro/run_all.sh` line 23 ended `echo "engine and manifest order tests
pass""`: the second quote opens a string that never closes, so `bash -n` fails. Bash runs lines 1–22
(the five list rebuilds and the tests) and then stops with a syntax error (exit 2; checked with a
three-line script): the simulations, `run_r9.sh` and the page rebuild never ran from `run_all.sh`.
Fixed; all eight shell scripts pass `bash -n` (and `sh -n`), and `repro/run_r10.sh` checks them first.

**Second finding, from the first full run (fact).** With line 23 fixed, `run_all.sh` stopped at line 11:
`SHOP=A` and `SHOP=B gen.py` failed revision 9's manifest-order check (`r9_tables.py`), which compared
the variant's manifest with the **baseline** export. On revision 9's own frozen files the check gives
[0, 20, 30] positions (A) and [0, 62, 40] (B) for levels 1–3; against their own exports both give
[0, 0, 0]. So revision 9's full run could not pass either way. Fixed: the check reads the run's own
export.

| Script | What it runs | Rebuilds lists or page |
| --- | --- | --- |
| `repro/run_all.sh` | everything: the five gen.py variants, every test, every simulation, `run_r9.sh`, `run_r10.sh`, then the page (118 minutes in this review, on a busy machine) | yes |
| `repro/run_sims.sh` | every simulation and test on the current exports, `run_r9.sh`, `run_r10.sh`, the page | page only |
| `repro/run_r9.sh` | revision 9 only: the revision 6–8 fixtures and freeze, the migration model, the fair shopping runs, the revision 9 tests (about 7 minutes) | no |
| `repro/run_r10.sh` | revision 10 only: `bash -n` on every script, the revision 9 freeze, the migration model and the reset check, the N1 review, the passage runs, the cue check through the build, the revision 10 tests (about 4 minutes on an idle machine; about 15 when busy) | no |

`run_r9.sh` is the shorter check of one revision; `run_all.sh` is the full rebuild that calls it.
**Full run (fact, 2026-12-15):** `run_all.sh` exits 0. Every simulation output equals revision 9's
byte for byte (`first_month.json` differs only in its own run time, `ms`); the revision 9 freeze is
unchanged; the `r10-status` table reports no stale result.

### 19.2 Migration: a generated copy and a later decision are recorded, never inferred

**Findings reproduced (fact; `migration/model.mjs` runs the app's own `mergeSyncData` on synthetic
devices).** Device A started, copied 四 し (`shi-num`) Known to 四 よん (`yon-v`) and then reset 四 よん:
A holds 四 し Known and no 四 よん. Device B holds an untouched migration copy.

- **F1 — a common base that holds neither item.** The step on the base copies nothing, so B's copy is a
  one-sided add against that base and `mergeRows` keeps it: Known returns silently, in both
  directions (status-only rows: Known; status and SRS rows: in progress, SRS reps 3). A's re-study
  after its reset becomes a dialog. Revision 9's "a copy then has a common ancestor" holds only when
  the base holds 四 し.
- **F2 — no base.** Revision 9 drops a side's kept rows when they equal
  the copy of its own old rows. `rowsEqual` ignores `updatedAt`, so B's **own** Known (earned before
  the upgrade, when the step copies nothing) and B's Known **re-marked** after a reset both equal "the
  copy" by value and disappear.
- **"Not started" with SRS history (fact; `migration/reset_eligibility.mjs` runs the app's own
  `buildLessonPlan` and `filterServableItemIds` on a `user.db` made by the app's own migrations, against
  a temporary copy of the bundled seed curriculum).** `clearStudyStatus` deletes the status row only.
  With an SRS row left, the planner counts the item as started, so it is **not** offered in lessons;
  the review filter **serves it in reviews**. With no SRS row it is back in lessons. Revision 9's model
  note "it waits in lessons with its history" was wrong, and so is the app's own hint "Waiting in your
  lessons again — its review history is kept." (`StudyStatusControl.tsx`; an app finding, not changed:
  decision 54). A merge result "no status, SRS reps n" therefore means: in reviews with that history.

**Designs compared (simulated on the real merge; 46 cases, each also with local and remote swapped =
92; table `r10-migration-designs`):**

| Design | Cases as expected | Fails on |
| --- | ---: | --- |
| Revision 9: value inference, no base only | 70 of 92 | F1 (the race, A's re-study, B's reset against an old-app file); F2 (own and re-marked Known); the two changed expectations below |
| G: the copy recorded; "untouched" still by equal values | 88 | the re-marked Known (it equals the copy) |
| D: the decision recorded; "a copy" still by equal values | 84 | B's own Known (it equals the copy) |
| **GD (proposal): copy and decision both recorded and synced** | **92** | — |
| GD-local: the same records kept on the device only | 66 | every case where the other device's decision decides |

**The revision 10 rule (Part B Task 4; replaces §18.1's no-base rule).**

- **Records**, each a sorted JSON array of old slugs in `user_preferences`, synced, in every backup:
  `item_merges_applied` (the marker, as revision 8), **`item_merge_copies`** (the step copied rows for
  the pair) and **`item_merge_decisions`** (a learner write on the kept item after the step).
  `mergePreferences` merges each as the **union of base, local and remote**, so a record never shrinks
  (fact: with the ordinary key rule, a file from an old-app device — stepped inside the merge, so it
  holds the marker and the copy record but no decision — replaces the record by `take_remote`, and the
  decision is lost).
- **One transaction each.** The step writes the copied rows, the copy record and the marker together.
  Every learner write on a kept item — `setStudyStatus`, `clearStudyStatus`, `bulkSetStudyStatusKnown`,
  the SRS writes of a review or a lesson, import — writes the decision record in the same transaction.
  Restore and sync apply carry the records inside the data (they are not decisions); seeding a missing
  SRS row for an in-progress item is not a decision. (Simulated: a crash between the rows and the
  records makes the retry treat the copy as B's own rows, and Known returns; a reset without its
  record does the same. So both are one transaction.)
- **Sync merge** (`mergeWithItemMerges`): the step on base, local and remote; then, for each pair, a
  side that holds an **untouched copy** (copy recorded, no decision recorded, kept rows present) takes
  the other side's kept rows when the other side has a decision recorded; then `mergeSyncData`; records
  = union; then the step on the result. With or without a base. **No value comparison decides that
  rows are a copy.**
- Two decisions follow the app's ordinary per-row rules, as for any item (with a base that holds the
  copy, B's Known → reset → Known is no net change, so A's reset wins; two different status changes
  give the existing dialog).
- **Two expectations differ from revision 9's (judgement):** B reset, the remote file from the old app
  with newer 四 し reviews (status and SRS rows): B's decision stands (SRS reps 3; the old device's later
  四 し reviews stay on 四 し, the stated known limit), where revision 9 took reps 5; with no base the
  dialog names 四 し only (1 entry), not 四 し and 四 よん (2).
- **Paths (fact, pure checks):** a pre-upgrade backup restores to one copy with its record; a backup
  made after the reset keeps the reset and the decision; a relaunch changes nothing; the push paths
  (empty account, unchanged remote) push the started device (copy and records); a retry with the same
  inputs gives the same result and merging a result with itself changes nothing (78 of 78 no-dialog
  cases); an old-app file without the records keeps the decision (with the union).

**Accepted limits (stated).** Two decisions with no common ancestor keep the one-sided row (B's
Known against A's reset) or ask the existing dialog, as for any item. A reset of an item with SRS
history keeps it in reviews (the app's behaviour). The runner (`syncRunner.ts`) and the repositories
that must write the decision record are not modelled: the model calls the real merge, planner and
review filter only.

### 19.3 JLPT N1: a hand review of 282 entries (the 80% target kept)

**Findings reproduced (fact; JMdict senses and the displayed card, `data/jlpt_audit.json`):**

| Word | Row (tanos) | Row's sense | Displayed card | Card's sense | Verdict |
| --- | --- | --- | --- | --- | --- |
| 賜る たまわる | to grant, to bestow | 1: to give; to bestow (honorific) | to be given | 0: to be given; to be granted (humble) | credit removed: opposite direction |
| 称する しょうする | to take the name of, to call oneself | 1: to call oneself …; to go by the name of … | to call | 0: to call; to name | credit removed |
| ～著 ちょ | written by ~ | 1: (written) by | (written) work / book | 0: (written) work; book | credit removed |
| ずるずる | dragging on, sound of sniffling | 2: on and on; interminably | (dragging a large or heavy item) slowly | 0 | credit removed (found in this review) |
| うたた寝 うたたね | dozing, napping | 0 (one sense): doze; nap; snooze | doze | 0 | credit recovered |
| 於いて おいて | at, in, on | 0: at (a time or place); in; on | at (a time or place) | 0 | credit recovered (at / in / on are stop words, so the matcher named no sense) |
| ～症 しょう | disease | 0 (one sense): illness; condition; -pathy | illness | 0 | credit recovered |

**Method (fact for the data, judgement for each hand verdict; `jlpt_review_r10.py`, `n1_review.py`).**
The 195 N1 entries credited by "exact one side": 105 single-sense entries are kept by rule (the card
is a gloss of the only sense and the row shares words with it; all 105 read by eye), 90 multi-sense
entries by hand: 84 kept, 4 removed, 2 pending (かなわない: "be unable" may be sense 2, the card is sense 0;
ルーズ: "loose" is usually "lax", the card is the clothing sense). The 87 excluded entries (89 rows;
card lacks sense 44, needs review 43): 43 recovered, 28 exclusions confirmed, 16 pending. Every hand
verdict names the row's JMdict sense and is **pinned to the exact displayed card**; `n1_review.py`
exits 1 when a pinned card is no longer the displayed one, when an entry has no verdict, or when a
named case above has another verdict. One case shows the limit of the single-sense rule: ～薬 "medicine"
matched the slang entry 薬 やく "dope" (one sense, the wrong entry): exclusion confirmed. Doubtful cases
stay pending and never count (財政, さも, なにより, 移民, 縁側 — the card "engawa" names the sense but
teaches nothing —, 行政, 諸君, 処置, 相対, 給う, 地元, 終始, 腐敗, 埋蔵, 末期, 人影, かなわない, ルーズ).

**Coverage on the frozen list, before any reselection (fact):** 2,133 − 6 (4 removed, 2 pending) + 43
= **2,170** of 2,666 (81.3%); target ceil(0.8 × 2,666) = 2,133; **margin +37** (revision 9: 0). 18
pending entries are not counted (2,188 if all were credited). **No reselection is needed, so there is
no churn.** The build's target rule picks the smallest late share that meets the target; with more
credit it could pick a smaller share and reselect words that did not need to move. Proposal (decision
49): keep the list and run the target rule only when credit falls below the target.

**90% levels count approved equivalents (fact).** Revision 9's 90% table counted list words only, so
the two approved equivalents (トラック N3, 琴 N2) were credit in the coverage table but never in the 90%
level. Now they count at their target word's level (`r10-jlpt-90`): N3 1,980 → 1,981 and N2 1,610 →
1,611 credited, now equal to the coverage table; the 90% levels do not move (N5 21, N4 25, N3 45, N2
49; N1 never).

**Exceptions stay visible (fact):** 185 N5–N2 words and 37 rows, every one pending (unchanged;
`r10-exceptions` asserts both counts; the full list is the table `jlpt-exc`).

### 19.4 Shopping B: level-2 test passages judged by introduction day

Shopping B stays the **preferred word list** (§18.3). It is not lesson order B (the level-1 teaching
order): every run here uses lesson order B, unchanged.

**Method (simulated; `repro/passage_ready.mjs`, `repro/passage_ready_report.mjs`).** On shopping B
(the frozen revision 8 rebuild), only the 12 level-2 slots of the two level-2 test passages change;
the 12 level-1 slots stay the baseline's. For each learner the **ready day** is the day the last word
of both passages is introduced (the level test needs every passage word started). Sets: **common**
(revision 9's: さあ, ころ, パーティー, ちょうど → する, ある, いる, どこ, with 誰か, 間, 今年, 来年, 十分 still in
them); **first 12** (the first 12 level-2 words of shopping B's teaching order, 大学生 #4 and 何 なに #9
among them); **groups** (passage 1: ちょっと, じゃあ, もしもし, する, ある, いる; passage 2: どこ, どれ, この,
いくら, 一つ, 二つ); two pairs of **natural drafts**, preview only: "At a shop" with "In class" (every
word a level-1 word or one of the first 24 level-2 words), and "At a shop" with "A phone call"
(今 #40, 行く #49). Long delays and missed milestones are counted apart.

**Reproduced (fact):** the common set gives revision 9's level 3 days at every pace (Light 56 / P90 80,
Relaxed 50 / 75, Steady 50 / 74). The review's Steady figures — level 3 day 46, P90 69, 153 of 300
learners with a 7-day run without new lessons — are the **groups** set (first 12 gives 47, P90 70, 156).

**Results (simulated; `r10-passages`):**

| Pace | Set | Level 3: median / P90 | Not by day 90 | Ready: median / P90 | Passages decide the day | ≥ 7 days later than common | 7-day run, no lesson |
| --- | --- | --- | ---: | --- | ---: | ---: | ---: |
| Light | common | 56 / 80 | 10 | 54 / 77 | 183 | — | 156 |
| Light | first 12 | 53 / 71 | 6 | 31 / 49 | 15 | 3 | 142 |
| Light | groups | 53 / 71 | 6 | 32 / 50 | 12 | 1 | 140 |
| Light | shop + class | 53 / 70 | 6 | 33 / 49 | 10 | 1 | 138 |
| Light | shop + phone | 53 / 71 | 7 | 44 / 59 | 51 | 6 | 136 |
| Relaxed | common | 50 / 75 | 6 | 49 / 73 | 184 | — | 164 |
| Relaxed | first 12 | 48 / 68 | 1 | 28 / 47 | 15 | 1 | 149 |
| Relaxed | groups | 48 / 68 | 1 | 28 / 46 | 11 | 1 | 150 |
| Relaxed | shop + class | 47 / 68 | 1 | 29 / 46 | 8 | 3 | 149 |
| Relaxed | shop + phone | 48 / 68 | 1 | 39 / 59 | 64 | 10 | 156 |
| Steady | common | 50 / 74 | 3 | 48 / 72 | 217 | — | 176 |
| Steady | first 12 | 47 / 70 | 4 | 27 / 53 | 23 | 4 | 156 |
| Steady | groups | **46 / 69** | 2 | 27 / 48 | 16 | **0** | 153 |
| Steady | shop + class | 46 / 69 | 2 | 27 / 49 | 17 | 4 | 154 |
| Steady | shop + phone | 46 / 70 | 2 | 39 / 61 | 93 | 9 | 157 |

**Long delays: what the learners waited for (simulated).** Every learner 7 or more days later than the
common set waited for a word with a kanji gate: 大学生 (first 12: 3 / 1 / 4 at Light / Relaxed / Steady),
日本語, a level-1 word that needs 日, 本 and 語 at Guru (shop + class: 0 / 2 / 4), 行く (shop + phone:
5 / 9 / 9), and 一つ (one learner at Light and one at Relaxed, in groups and in shop + class).

**Missed milestones (counted apart, fact of the runs):** not introduced by day 90 — ask a price 0,
buy one or two items 0, give the time 2 / 1 / 1 (Light / Relaxed / Steady), **the same in every set**:
the passage words do not change the milestones within 90 days. They change the level 3 day only.

**Learners 23 and 179 (Steady, first 12; fact of the traces).** Neither reaches level 3 by day 90
(common set: days 56 and 47): 大学生 is never introduced. It needs 大, 学 and 生 at Guru (or Known)
before its lesson. Learner 23 reaches level 2 on day 30; 生 is at Guru on days 16–30 and 85–90 and 大 on
days 7–17, 23–55 and 62–68, so after day 30 the three are never at Guru on the same day. Learner 179's
生 never reaches Guru. One lapsed kanji holds the whole level test; a kana word has no such gate
(`r10-passage-seeds`; `repro/passage_ready.mjs` records the days). A word's position in the teaching order (#4) does not show this; its introduction day does.

**Recommendation (judgement, sharpened from §18.3):** shopping B, with level-2 test passages written
from **kana words taught early in level 2** plus level-1 words: the two groups, or natural drafts that
use only such words ("At a shop" with "In class" costs 4 learners a week at Steady, all from 日本語).
The two groups are the best set tested; their only cost is 一つ (one learner a week later at Light and
at Relaxed), the price of a counting word in a shopping passage. A word with a kanji gate (大学生, 日本語,
今, 行く) only when the simulation shows it costs no more than that. Not measured: real passages, their
questions, and a native speaker's reading of the drafts.

### 19.5 A reviewed cue is bound to its text, readings and meaning

**Finding reproduced (fact).** Revision 9 keyed the reviewed cue meaning by the word alone
(`'後:あと': 'later'`); the meaning check compared that meaning with the card and never read the cue.
Through the build (`CUE_TRY`, `data/cue_try_r10.log`): 【後】五分 with 五分 ご ふん passes every revision 9
check (level, reading, and "later" against the card "after; later"), though it shows "five more
minutes".

**Revision 10 (preview).** `CUE_APPROVED` holds, for each of the 21 level 1–3 cues, the reviewed text
(with its 【target】), its readings and its meaning; `cue_approval.problems` fails a cue whose text or
readings differ from the reviewed ones, so 【後】にします → 【後】五分 with "later" kept now fails (the only
failing check). A level 1–3 cue that fails stops the build. Tests: `cue_approval_test.py` (6) and the
build check in `run_r10.sh`. All 21 current cues are bound and pass.

### 19.6 The selected preview needs a reviewed, hash-bound manifest

**Finding (fact, code reading).** gen.py skipped the manifest guard when
`beginner_manifest_reviewed.json` was missing ("no reviewed copy"); the reviewed copy had no status, so
a proposal could not be told from an approved copy; a variant run (shopping B) only printed its
differences.

**Revision 10 (preview).** The reviewed copy's header names the list it reviews (`rampB`), its status
(`proposal`) and the SHA-256 of its items (`manifest_guard.approval`). The selected preview (the page)
stops when the file is missing, names another list, or its items changed after the review;
`RELEASE=1` also needs status `approved`, so the release gate fails today, as it should. The items,
the ten starters in places 1–10 and the corrected teaching order are revision 9's, byte for byte
(`manifest_guard_test.py`: 14 tests; `manifest_order.test.mjs`: 5). **Shopping B has no reviewed
manifest of its own:** 102 items differ from the reviewed copy (the 10 moved words change level; 92
words only change their teaching position; no form, reading, card or label differs); before shopping B can be the
selected list, its levels 1–3 need that review (decision 53).

### 19.7 Corrections to revision 9 text

| Revision 9 text | Fact | Now |
| --- | --- | --- |
| "A copy then has a common ancestor, so it is never a one-sided add" (§18.1) | not when the base holds neither item (F1) | §19.2 |
| "No base: a side's unmodified copy (its kept rows equal the copy of its own old rows) gives way" (§18.1, Part B Task 4) | drops B's own or re-marked Known: equal values are not a copy (F2) | records, §19.2 |
| "24 of 24" (§18.1) | the 24 cases had no base with neither item and no own Known; on 92 cases revision 9 passes 70 | §19.2 |
| "it waits in lessons with its history" (the model, `r9-migration`) | the app serves it in reviews, not lessons | §19.2 |
| N1 "credited 2,133; margin 0" (§18.2) | 4 false credits, 2 doubtful, 43 recoverable | 2,170, margin +37 (§19.3) |
| "90% by level. Credited, over the denominator" (§18.2) | approved equivalents were left out | §19.3 |
| "each level 1–3 cue has the meaning it shows … the build checks that it names the card's sense" (§18.4) | the meaning was not bound to the cue text | §19.5 |
| the guard "fails when levels 1–3 differ" (§17.6, §18.4) | skipped when the reviewed copy is missing; no status | §19.6 |
| `run_all.sh` "halts on every failure" (§18.5) | it stops at line 11 (the manifest check fails on the shopping variants) and, past that, at line 23 (a syntax error) | §19.1 |
| "level-2 test passages built from words taught early in level 2" (§18.3) | position is not enough: 大学生 (#4) | introduction day, §19.4 |

### 19.8 Decisions needed next (revision 10)

Each is a proposal. Decisions 15 and 18–47 stay pending; these replace or add to parts of 43–47.

48. **Migration records** (replaces the no-base rule of 43): the copy and decision records, synced
    and merged as a union of base, local and remote, each written in the same transaction as its rows;
    an untouched copy takes the other side's kept rows when the other side decided (§19.2).
49. **N1 verdicts** (adds to 44): the hand verdicts (4 removed, 43 recovered, 28 confirmed, 18
    pending), each pinned to its displayed card; keep the list (no reselection while credit ≥ target)
    (§19.3).
50. **90% levels count approved equivalents** (§19.3).
51. **Level-2 test passages** (adds to 45): kana words taught early in level 2 plus level-1 words (the
    two groups); a kanji word only when the simulation shows it delays no more learners than 一つ does
    (one at Light and at Relaxed) (§19.4). Shopping B stays the
    preferred list.
52. **Cue approval bound to text, readings and meaning** (adds to 47) (§19.5).
53. **Manifest approval** (adds to 46): the selected list needs a reviewed manifest that names the list
    and the items' SHA-256; a release needs status approved; shopping B needs its own review before it
    can be selected (§19.6).
54. **"Not started" with SRS history** (an app finding, outside this design): change the hint to say the
    item stays in reviews, or make "Not started" also take it out of reviews (§19.2).

### 19.9 What is still open

- Not tested: the app itself (no production code changed); the rule inside `syncRunner.ts` and the
  repositories that must write the decision record; real learner data; a native speaker's check of
  the cues and the passage drafts; real level-2 passages and their questions.
- 18 N1 entries pending; 185 N5–N2 words and 37 rows pending; the operator has approved none of the
  manifest, the cues or the verdicts.
- Shopping B's levels 1–3 have no reviewed manifest.
- The app's "Not started" hint (decision 54).

## 20. Revision 11 focused review (2026-12-16)

**For review only.** The baseline is still `rampB`. Shopping B is a separate candidate. No approval,
implementation, learner migration or content generation follows from this review. The paths below
are relative to the local `.workbench/level-preview/`. The read-only `frozen_r10/` includes the three
working documents, preview, inputs and outputs before this review (195 files, `FROZEN_R10.sha256`).
The comparison uses that working tree, including the uncommitted work.

### 20.1 A generated status and an independent review history can coexist

*Superseded by §22 (revision 12). Kept as the record of revision 11.*

**Reproduction.** In `migration/model.mjs` all three devices start with `shi-num` Known and no SRS.
A gets an untouched copy. B already has `yon-v` Known and 14 reviews. C resets its copy. With no
base, GD merges A+B to Known with 14 reviews **and a copy marker**. Adding C quietly removes both
rows. A+C first, then B, keeps both. The union says a copy once existed. It cannot say which of
the two current records came from it.

**Synthetic comparison.** Each cell counts exact successes out of 12 (six device orders, both
parenthesizations). B's expected rows are the ones it brought, including their original timestamps.
When B lacks status, C's reset removes A's generated Known. Old rows must survive too.

| Design | B has both | SRS only | Status only | Neither |
| --- | ---: | ---: | ---: | ---: |
| GD (§19.2) | 8 | 8 | 8 | 12 |
| GD plus a synced “already had rows” flag that protects the pair | 10 | 8 | 10 | 12 |
| Separate status and SRS origins | 12 | 12 | 12 | 12 |

The flag saves all 14-review histories in the first column, but two orders keep A's status timestamp.
With SRS alone, four orders protect A's generated status alongside B's genuine history and defeat C's
reset. Comparing just Known and the repetition count misses the timestamp failures.

**Proposed rule, replacing the GD pair rule in decision 48.**

1. Keep the synced, sorted union of done markers. Step every unmarked input, including a real base
   and old backups, once per pair. Keep the old rows. Copy only if the kept item has neither row.
   Store `item_merge_origins` by retiring slug and table, in sync and backups. Each slot starts as
   `copy`, `own` (pre-existing), or `absent`. Write rows, origins and marker atomically. Never infer
   origin from values or dates. Reject inconsistent marked data. An already combined GD file cannot
   be reconstructed from its union. GD was a preview, never a deployed format.
2. Record learner writes atomically per affected table. Use `decision` for a new write and `reset`
   for deliberately cleared status. A retained generated companion becomes `adopted` to preserve
   §19.2's two-decision cases (including reset retaining copied SRS and review retaining status).
   Leave a retained independent row independent. A missing SRS row alone is no deletion instruction.
   Mechanical seeding inherits the source status's protection. Restore and sync carry origins.
3. Take the origins out of ordinary preference merging. In each table an untouched copy defers to
   the other side's own, written, adopted or deliberately cleared state. Use the app's
   `mergeSyncData` and `mergeRows` decisions on those inputs. Carry the winning row's origin,
   retaining a reset when both lack status. A real item conflict takes **all original rows and
   both origins** of the chosen item, even an absent row. Cancel applies nothing. Keep unrelated
   items independent. Only the done marker is a union. A second step must do nothing.
4. Apply the complete selected rows together with the raw pulled base, as the runner requires.
   `diffSyncData` ignores `updatedAt`. The pure diff omitted 21 timestamp-only replacements across
   the repeated fixtures. Include these for the merge pair during apply, without using time to
   choose winners. Compare every field, including due date, stability, difficulty, lapses, stage,
   last review and both item references, through apply, backup round trip and retry.
5. If push fails after apply, the device already has the result and the base still holds the
   pulled file. A 204 pushes that snapshot. When another pull needs merging, protect an explicit
   local item choice while it is pending. In a mixed item, retry could otherwise replace the chosen
   copy's origin with the rejected side's decision. Blindly trusting any side different from base
   also fails (base and local reset, remote untouched copy → Known). Store the chosen pair snapshot
   with the local sync base on apply. Reuse only if local still matches it and the remote pair
   including origins still matches that base. Reconcile fresh edits normally. Clear on success,
   changed inputs, restore or base/account replacement. This local retry record never travels in
   backups. Comparison here checks whether a choice still applies, never who generated a row.

**Evidence and boundary.** The original 92 cases retain their outcomes, with both choices on the
14 dialogs (28 resolutions). The model also checks partial histories, choices followed by another
reset, restored and relaunched snapshots, unchanged and advanced remotes, and 118 synthetic retries
where the applied file differs from the remote. With an advanced reset against a common Known base,
the ordinary three-way rule clears unchanged status and keeps the independent 14 reviews. These
results use the app's pure merge, diff and carried-row functions, a synthetic in-memory apply and
JSON round trips. The model uses the existing union key as a stand-in for the done marker. It does
not exercise the runner, storage, codecs or live sync. The old-app limit in §19.2 still applies.
There is no claim of order independence for arbitrary conflicting learner edits.

### 20.2 N1 selection and review are separate

**Reproduction.** Changing 他方 (1407370) to “one party” in memory left the R10 script successful
at 2,170. The 84 retained multi-sense entries used IDs alone. Among 282 entries, **177 decisions
are manual** (90 multi-sense and 87 excluded), **105 use the single-sense rule**. The latter rerun
the exact-one-side test. The 177 pins in `n1_pins_r11.json` cover 179 requirements. 納まる / 収まる
and 当て / ～宛 each have two. The full reviewed population has 284 requirements.

Bind every manual decision to its exact requirements (level, expression, reading and meaning),
entry, item, displayed card, matcher evidence and sense, and reviewed sense indices and ordered
dictionary glosses. Use an explicit no-match for ～薬, whose matched slang entry lacks the required
sense. Require all rows. A changed card, requirement, sense, removed row or missing pin stops the
recount for fresh review, even if the new card shares words with that sense. Never refresh pins
from the build being checked. The shared sense for 一息, 質素, 中和 and 提供 is 0 in each case
(breath, simple, neutralization, providing). Their matcher indices 2, 1, 1 and 1 identify other
parts of the requirements. Keep both kinds of evidence distinct.

| Same 8,994 words, denominator 2,666 | Count | Margin over 2,133 | Pending in the 282 |
| --- | ---: | ---: | ---: |
| Baseline audit used by selection, 70% late share | 2,133 | 0 | — |
| R10 proposal, 2,133 − 6 + 43 | 2,170 | +37 | 18 |
| R11 proposal, 2,133 − 6 + 40 | 2,167 | +34 | 21 |

**Judgement.** Hold three recoveries. ～街 がい asks for “town” while the card teaches “street”.
The district gloss alone does not bridge that gap. 擦る かする asks for “rub, chafe” while the
card shows light contact (“graze”). Confirm the intended reading. 強いて asks for “dare, insist”
while the adverb card only gives “by force”. Seek usage evidence before granting these credits.
The 18 previous doubts remain pending. These counts describe this review subset. Other unresolved
requirements and the 185 N5–N2 words and 37 rows remain outside it.

The main preview labels all three counts. Only the baseline drove selection and the 90% table.
Neither proposal changes that baseline. If verdicts are later approved, apply one approved credit
rule across reports and keep the list while it meets the integer target. No reselection here.

### 20.3 Shopping B as a candidate

**Reproduction and review.** The R10 variant guard let `SHOP=B RELEASE=1` pass with no reviewed B
manifest. Compared with baseline, all 205 keys, forms, readings, cards, register labels, kanji
prerequisites and starters match. Both use lesson order B, with 45 / 70 / 90 words. The ten moves
below free exactly the five places needed. Removing the ten leaves the same ordered sequence of
195 keys. Of those, 92 shift position and 103 stay at the same position.

| L3 → L2 | Position before → after | L2 → L3 | Position before → after |
| --- | --- | --- | --- |
| いくら | 29 → 18 | さあ | 2 → 2 |
| 一つ | 31 → 19 | ころ | 4 → 4 |
| 二つ | 32 → 20 | パーティー | 5 → 5 |
| 時 とき | 1 → 57 | ちょうど | 7 → 6 |
| 時 じ | 41 → 58 | この間 | 63 → 17 |

B brings price, quantities and both uses of 時 into the same level as 何時. 一 and 二 are in L1,
時 is in L2. The L2 build checks both cues, その【時】 (とき, time) and 三【時】です (さん じ,
o'clock), including text, reading, target, meaning and prerequisites. The five deferred words
cannot appear in the new test. B is a viable proposal. Its cost includes later approximate-time
and conversational expressions.

| List | Reviewed file | SHA-256 of items | Status |
| --- | --- | --- | --- |
| rampB | `beginner_manifest_reviewed.json` | `357049120592fff6d8858cfb8e1332fb5bfa7a83b259357dcbe4db272228bd17` | proposal, baseline |
| rampB_shopB | `beginner_manifest_shopB_reviewed.json` | `75a1aa976e83f64676e0a2942710308cfee8a91db9b6baa983c68a3458104683` | proposal, unselected |

Check the list name, reviewed hash and generated items together. A reason for a change cannot
authorize it. Both release probes must fail until the operator approves the exact selected proposal.
Selection itself also requires an explicit decision.

### 20.4 Level-2 dialogue candidates

**Reproduction.** The original answer それはいいコーヒーです describes quality after これはいくらですか.
The phone says ああ, absent from its list and at **level 4** on B. The old substring check accepted
both. The original class requirements match but include 日本語 (§19.4). Retain all three as historical
checks. Neither old pair is recommended.

**Proposed texts, preview only.** Slashes separate turns.

- Shop — すみません、パンはどこですか。 / あそこです。 / あのパンですか。 / はい、そうです。 / じゃあ、あのパンを二つ、コーヒーを一つください。 / はい、どうぞ。 / ありがとうございます。
- Class — すみません、これはあなたのペンですか。 / いいえ。 / じゃあ、どれですか。 / そのボールペンです。 / これですか。 / はい、そうです。 / どうぞ。 / ありがとうございます。

`repro/drafts11.mjs` consumes every turn with a vocabulary for these drafts, checks for missing
and unused words and grammar in both directions, and checks levels. It distinguishes は from はい,
the book from the counter 本, 何 なん, 行き + ます, and whole taught expressions such as そうです and
ありがとうございます. The new shop needs 14 distinct items plus は, です, か, を. Class needs 13
plus は, です, か and possessive の. ください is a taught request word. The original phone also
uses ます. This checks listed forms and a specific faulty exchange. Native review still needs to
judge the scene, the implied owner in じゃあ、どれですか, gestures, register and questions.

**Simulated on shopping B**, lesson order B, seeds 1–300 at each pace, 90 days. Compare common
and groups (§19.4) against both complete dialogue vocabularies. The controls match the frozen
per-seed records. The passage gate checks vocabulary, with no extra grammar gate. Every dialogue
completer had started the required grammar by their L3 day. Readiness means every word introduced.
Median and P90 include misses sorted last. Gap counts learners with at least seven consecutive
study days without a new lesson, once each. Delays use only seeds reaching L3 in both runs.

| Pace | Set | L3 median / P90 | Miss L3 | Ready median / P90 | Miss ready | Gap | Paired | ≥7 days later |
| --- | --- | --- | ---: | --- | ---: | ---: | ---: | ---: |
| Light | common | 56 / 80 | 10 | 54 / 77 | 9 | 156 | 290 | — |
| Light | groups | 53 / 71 | 6 | 32 / 50 | 0 | 140 | 290 | 1 |
| Light | dialogues | 53 / 70 | 6 | 33 / 47 | 0 | 138 | 290 | 1 |
| Relaxed | common | 50 / 75 | 6 | 49 / 73 | 6 | 164 | 294 | — |
| Relaxed | groups | 48 / 68 | 1 | 28 / 46 | 0 | 150 | 294 | 1 |
| Relaxed | dialogues | 47 / 67 | 1 | 28 / 43 | 0 | 149 | 294 | 1 |
| Steady | common | 50 / 74 | 3 | 48 / 72 | 2 | 176 | 297 | — |
| Steady | groups | 46 / 69 | 2 | 27 / 48 | 0 | 153 | 297 | 0 |
| Steady | dialogues | 46 / 67 | 2 | 26 / 46 | 0 | 151 | 297 | 0 |

Light / Relaxed / Steady cutoff counts for dialogues versus common are 0 / 0 / 0 completing
only common, 4 / 5 / 1 only dialogues and 6 / 1 / 2 neither. The two week-plus delays end on
一つ (Light seed 42, day 60 → 73, Relaxed seed 250, 41 → 58). At Steady, 177 and 231 miss both
cutoffs and 237 reaches L3 only with the dialogues. Keep price and time in separate practice,
including いくら and 何時, with no test dependency. Across all sets, no one missed introducing
price or buying by day 90. Time misses were 2 / 1 / 1. The pair merits native review ahead of
groups on these results. The simulation cannot establish comprehension or question quality.

### 20.5 History-aware hint

**Confirmed** with the app's planner and review filter on three synthetic fixtures. Clearing Known
without SRS returns the item to the lesson pool. Clearing Known or In progress with SRS preserves
the row and allows due reviews. For “Not started” with an SRS row propose “Your review history is
saved. This item stays on its review schedule.” Without a row keep “Waiting in your lessons.”
Check current SRS presence when rendering. Keep scheduling, prerequisites, burned-item handling
and the status write unchanged. Do not promise a review is immediately due.

### 20.6 Review stop

Run `repro/run_r11.sh` in the local preview for the focused checks, simulations, shopping B and
baseline builds and rendered-page check. `--checks-only` skips those builds and page check. The
freeze is verified before and after. The script uses synthetic progress only. Historical reviews
and the two plans remain available in the freeze.

Decisions 15 and 18–54 remain pending. The following refinements also require explicit review.

55. Replace the pair union in 48 with per-table origins, atomic apply and bounded retry handling
    (§20.1). Verify the runner, real repositories and rollback on isolated fixtures before release.
56. Review the pinned N1 evidence and three additional holds (§20.2, amends 49).
57. Choose baseline or shopping B separately from approving the manifest and cues (§20.3, 52–53).
58. Review the dialogue pair, its questions and independent time and price practice (§20.4, 51).
59. Choose the history-aware wording alone (§20.5, 54). No scheduling change.

Neither plan may start without explicit implementation approval. Studio preview approval remains
a separate prerequisite to regenerating content. Release remains blocked.

## 21. Shopping B selection and focused review (19 December 2026)

### 21.1 What changed

The operator chose **Shopping B** (`rampB_shopB`, decision 57). This closes the choice of
arrangement in 41, 45 and 57. Keep the approved ramp B sizes. Level 1 and the first ten words
are unchanged. The ten moves in §20.3 give learners five shopping and time words in Level 2,
with five conversational words deferred to Level 3. Both arrangements contain the same 205
words across Levels 1–3. The comparison with identical test passages in §18.3 is the evidence
for moving the words. The separate passage trial in §20.4 used Shopping B throughout.

The local browser starts with Shopping B. It shows vocabulary in the simulator's planned order,
with the rank within each level. A learner's actual lesson timing depends on prerequisites.
The baseline switch changes the displayed words, ranks, search and movement labels. The optional
app comparison refers to the curriculum in use today. Earlier decision numbers and historical
tables are behind a disclosure. They preserve the earlier runs, including the original baseline.
The reference files and hashes in §20.3 remain proposals. Decision 57 gives no approval for
the exact manifest, cues, passage texts, questions, migration or either implementation plan.

### 21.2 Learner walkthrough

- **Level 1.** Start with こんにちは and はじめまして. Show よろしく as the closing line
  of the introduction using the existing example はじめまして。よろしく。 The gloss
  “please treat me well” alone gives little guidance on when to use it. By word 14 the learner
  has encountered すみません, これ and ください for a useful request.
- **Level 2.** Ask a price with いくら at position 18. Practise 一つ and 二つ at 19 and 20.
  Both draft dialogues use vocabulary from Level 1 and the first 24 words of Level 2.
  In the shop, ask what was ordered and how many. In class, establish that a student is
  looking for their pen among several found pens before asking which one belongs to them.
  The scene notes and English comprehension checks are preview suggestions. Keep price
  and time practice separate from the test. Teach 時 at 57–58 through その時 and 三時です
  before 何時 at 59. Neither vocabulary checks nor simulation establish comprehension.
- **Level 3.** Reuse the request pattern for three items. Contrast 三日 with 三つ. Give ころ
  and ちょうど time examples now that learners have met 時. This is a reason to keep these
  words in the next level. Leave the word order intact.
- **Later checks.** Review the four redundant number expressions and seven candidates for
  later placement in the existing Levels 4–10 report as one editorial batch. Keep the JLPT
  evidence separate. Each of the 185 N5–N2 words and 37 rows still needs a verdict before
  release. The 21 N1 holds in §20.2 remain uncredited. No new selection pass is warranted.

### 21.3 Preserve reviews across an upgrade (decision 55, proposed amendment)

*Superseded by §22 (revision 12). The amendment kept the reviews, but it silently dropped B's own
Known, and it could drop a genuine choice when both devices had studied 四 よん (§22.1).*

The independent review reproduced two failures. In the shared old file, 四 し is Known with
three reviews. A upgrades and clears the copied status while retaining its schedule. B already
had 四 よん Known and skipped copying. Migrating the shared base creates a review that B
never held. The ordinary three-way merge sees B's empty slot as a deletion and A's retained
schedule as unchanged. Both sync orders lose the active schedule. With an initial In progress
status, an actual conflict occurs. After choosing B's complete item without reviews, a third
device with an untouched copy and no base could bring back the rejected schedule.

Amend §20.1 for each pair independently.

1. If the base review is a generated copy and either side has an `absent` review slot, omit
   only this synthetic review from the comparison base. Retain the status comparison and the
   raw pulled base. A's cleared status and complete review schedule then survive together.
2. When the learner resolves a real item conflict, keep all original rows of the chosen item.
   Mark a chosen `absent` slot as `declined` atomically with the chosen rows. Keep that origin
   on sync and restore, including when both sides are empty. An untouched copy yields to it
   even without a base. A subsequent learner write replaces it. Leave genuine reviews subject
   to normal conflict handling. A blanket rule to ignore empty slots could undo explicit choices.
3. Retain the bounded local retry record per pair. Cancellation changes nothing. Work with
   complete rows and their origins. Keep the existing limits on old clients and unrelated edits.

The local model in `migration/proposal12.mjs` was exercised via `node migration/check12.mjs`
from the preview directory. The scratch runner uses the app's sync runner and test harness
with the proposed merge and local retry receipt substituted in temporary files. The checks cover
the previous 92 cases, 28 resolutions and 48 permutations, both sync directions, both choices,
cancellation and full-record comparisons with 四, 七 and 九 together. They include 18 runner
scenarios, 12 with a failed push followed by relaunch, plus returning devices with and without
a shared base. This is synthetic evidence. Real storage, encrypted backups, rollback, app
integration and live sync remain unverified. Hold migration approval.

### 21.4 Review boundary

The local preview can be rebuilt with `SHOP=B` followed by a default run of `gen.py` using the
curriculum Python environment. Run `node repro/check_page11.mjs`, `node repro/check_page12.mjs`
and `node migration/check12.mjs` for the focused checks. The original working files are preserved
in `.workbench/level-preview-rev11-backup/`. The exact card text, review prompts, Japanese
language review, questions and release checks remain open. Implementation requires explicit
permission. Regenerating content requires separate Studio approval.

## 22. Revision 12: learner progress across devices (22 December 2026)

*Replaced by §23.3 (revision 13), except decision 63. Kept as the record of revision 12.*

Scope: the three merges 四 し → 四 よん, 七 しち → 七 なな and 九 く → 九 きゅう, and every other pair in the
replacement map, because the rule is the same. Only design, plans and the local preview changed.
Below, `known/3` means status Known and 3 reviews. `-` means that there is no row.

### 22.1 Findings

| Finding | Result |
| --- | --- |
| Revision 11 deletes the reviews when one device resets its copy and the other skipped copying | **Confirmed**, both sync directions, no dialog: `-/-` |
| After the learner chooses B's item, a third untouched copy with no shared file brings the rejected reviews back | **Confirmed**: `known/3` after the choice `known/-` |
| The 19 December amendment (§21.3) solves both | **Only in part.** It keeps the reviews, but silently deletes B's own Known. When both devices studied 四 よん before the upgrade, it can drop one side with no dialog, where revision 11 and today's app ask |
| New: devices never agree on the record | Revision 11 and the amendment can send the file again at every sync. The rows are equal, only the origin labels differ |
| New: an old app clears 四 よん in a migrated file | Both older rules stop the sync with an error |
| New: B continued with 四 し offline (5 reviews) and then upgraded, A reset its copy (3) | Both older rules show 3 reviews |

The 92 original cases do not contain “B has its own 四 よん, and the shared file holds only 四 し”.
That gap is why the failure passed.

### 22.2 Root cause

The merge compares three files: the shared file, this device and the other device. Before the
comparison, the shared file is migrated too, so it gets a **copy that B never had**. The ordinary
merge then reads B's empty slot as “B deleted it” and A's kept copy as “A did not change it”. It
deletes the row. The same mistake exists for the status: B's own Known is equal to the generated
Known, so B looks unchanged, and A's reset removes it.

Revision 11 records where a row came from. It does not use that record when it reads the shared
file, and it cannot tell “never had a row” from “empty by choice”.

### 22.3 The rule

Each slot (status, reviews) of a kept word has one recorded state.

| State | Meaning |
| --- | --- |
| `absent` | No row, and the learner did nothing here. A skipped copy is `absent` |
| `copy` | The untouched copy of the retiring word's row |
| `adopted` | A copy that the learner kept: beside a write on the other slot, or chosen in the dialog |
| `own` | The learner's row. This slot never held the copy |
| `decision` | The learner's row. This slot held the copy before |
| `reset` | The learner cleared a slot that held the copy |
| `declined` | Empty by choice, and this slot never held the copy |

1. **A decision wins over an untouched copy, and a copy wins over nothing.** `absent` is never a
   deletion. Two rows that are both still the retiring word's row (`copy`, `adopted`) are compared as
   ordinary rows, so the newer study of 四 し wins.
2. **A copy in the shared file is shared history only for a device that held it.** If a device's
   `own` row is equal to it, that device has changed the slot. The comparison leaves that generated
   row out.
3. **Empty by choice is a change.** If only the record shows it, the app asks.
4. **The dialog takes the whole item, and the choice is a decision.** Rows, times and empty slots
   come from the chosen device. `copy` becomes `adopted`, `absent` becomes `declined`. So an older
   copy cannot bring the rejected item back, and a new review counts as usual.
5. **All the rest is the app's ordinary merge,** with its one dialog.

**Invariants.** (a) No row that a learner wrote, and no reset, disappears without a dialog, except for
the limits in §22.7. (b) An untouched copy never beats a decision. (c) Each merge runs once per
learner. (d) The rows and their record are saved together, or the record first. (e) Each word is
independent. (f) A second sync, or a restart, changes nothing.

**Expected behaviour**

| Situation | Behaviour |
| --- | --- |
| A record that never existed | Says nothing. The other device's row stays |
| The migration skipped copying | The same as above. It is not a deletion |
| An untouched generated record | Gives way to every decision, with or without a shared file |
| Genuine independent progress | Stays. If both devices have it and it differs, the app asks |
| A deliberate status reset | Stays against copies. The reviews stay. Against the other device's own status: decisions 61 and 62 |
| An explicit choice in the dialog | The whole item stays, also against a returning older copy |
| Genuine study after that | An ordinary change. It syncs to all devices |

### 22.4 Alternatives

All designs ran on the same 12,288 histories of two devices with 四: every start, every action before
and after the upgrade, both sync orders, three kinds of shared file and both dialog choices.

| Design | Silent loss | Endless re-upload | Needless dialog, shared file | Original cases |
| --- | ---: | ---: | ---: | ---: |
| Revision 11 | 652 | 672 | 456 | 92 |
| 19 December amendment | 840 | 714 | 72 | 92 |
| One origin for the whole word | 660 | 0 | 468 | 92 |
| Never sync copies, derive them on each device | 608 | 0 | 244 | 80 |
| **Revision 12** | **0** | **0** | **0** | **92** |
| Revision 12, a reset always wins (decision 61) | 92 | 0 | 0 | 92 |
| Revision 12, also ask with no shared file (decision 62) | 0 | 0 | 0 | 72 |

These counts are generated histories, not learners. They show which designs fail, not how often.

- **One origin for the whole word** is simpler, but a word with an own status and copied reviews
  needs two answers.
- **Never sync copies** makes the file simpler. But the file then cannot show that a learner kept or
  cleared a copy, so resets and chosen items are lost. In 518 histories the chosen item changed.
- **Ignore every missing review** (the scratch fix in the review) also ignores an explicit choice of
  an item with no reviews. Rejected by reasoning and by the review's own result; not run here.
- **A tombstone row or a “not started” status** changes a table that old apps read and write. Not run.
- **Compare times or values to find copies** breaks the rule “row content, never `updatedAt`”, and a
  vacation shift changes dates with no decision. Not run.
- **SQLite triggers** see every write, but also the writes of sync, restore and vacation shift. Not run.

Per-slot origin remains the simplest design that passes. Revision 12 needs less than revision 11: one
record in place of two, no local retry record, no change to the merge of preferences, and no error
for a row that an old app changed.

### 22.5 App changes (proposal, for Part B Task 4)

- **One record.** The synced preference `item_merge_origins` maps each kept word (`vocabulary:yon-v`)
  to its two states. An entry also means “this merge has run”. The marker `item_merges_applied` and
  the retry record of §20.1 are removed. A kept word can have only one retiring word (Part A Task 5
  checks this).
- **Pure code** in `core/sync/itemMerges.ts`: the step, the merge rule and the record check.
  `mergeSyncData` gets one optional parameter, the items to ask about.
- **First start:** rows and record in one transaction. **Restore:** the same pure step, before the
  write, in the existing transaction. **Sync:** the step on all three files, then the rule. The
  stored base stays the raw file from the server.
- **Learner writes** note the record before the row. If the app stops between the two, a copy is
  protected too much, never too little. Clearing a status needs no note: the next step sees a
  missing row and records `reset`. The same check reads an edit by an old app as the learner's change.
- **A record that the app cannot read** is `sync_bad_file`, or a damaged backup. Nothing changes.
- **Schema number** (decision 63): one empty `user.db` migration raises it. No table or column changes.

### 22.6 Evidence

`.workbench/level-preview/migration/r12/run.sh` copies the app source to a temporary folder, adds the
proposal there and runs the checks. `--full` repeats all of them. The preview shows the results.

**Verified on a temporary copy of the app** (real repositories, migrations, transactions, sync runner,
file codec and SQLite engine; synthetic learners; a server in memory):

- 35 new tests. They include the two reported failures with the three words in different states, both
  sync directions, both choices, cancel, failed push and restart, a third device with and without a
  shared file, later study, a later reset, old backups, a failed first start, a failed restore, an old
  app's edit, the schema stop, the times in the dialog and a damaged record. They compare every column, and each device has
  its own item ids.
- The app's existing test suites, with no change to a test.

**Simulated** (the app's real merge and sync runner, with devices in memory):

- The original 92 cases, 48 three-device permutations, 28 dialog choices and 121 retries pass. Four
  assertions changed. Two only read the new labels. Two are policy: decision 61, and a status chosen
  in the dialog now stays when a third device with no shared file had reset its copy.
- 18,432 histories with three different words at the same time (in 6,144 of them the learner
  cancels each dialog), 24,576 failed pushes with restart, and 9,000 runs of three devices in all six orders: no
  silent loss, no second question about the same choice, no second learning credit. In 4,480 cases
  with no dialog, the six orders gave the same result.

**Not verified:** real phones and browsers (the SQLite engine here is sql.js), live sync, two devices
that push at the same moment, the real compiled curriculum, and the old slugs in the lookups (Part B
Task 9; the tests assume that they are there). Passing synthetic tests does not prove that production
is safe.

### 22.7 Limits that stay

- With no shared file, a reset gives way to the other device's own status (decision 62).
- With no shared file, the app asks when two rows differ, also if only one is a decision. This is
  today's sync rule.
- If the shared file already shows Known, “mark as Known again” is no change. This is today's rule too.
- Two equal rows with different times: one time stays. The app never compares times.
- The dialog shows the word and the time of each device's last change. It does not show the status or
  the number of reviews, so a learner can pick a side without knowing which one holds the reviews. A
  reset leaves no time of its own. This is the dialog of today; no change is proposed here.
- If a learner cancels the dialog, nothing changes and the next sync asks again, as today.
- With no schema stop (decision 63), an old app that changes 四 よん in a migrated file can lose that
  change: 6 of 128 histories. With the stop: 0.

### 22.8 Decisions

**Approved as recommended** (operator, 2026-12-22). Decision 60 replaces 55. Decisions 56, 58 and 59
stay pending.

60. **The rule in §22.3** in place of §20.1 and §21.3. Recommended.
61. **One device reset its copy. The other device had its own Known.** Recommended: **ask**. The other
    choice, “the reset always wins”, shows fewer dialogs, but deletes a Known that the learner set,
    with no message (92 of 12,288 histories).
62. **The same conflict, but no shared file shows the reset.** Recommended: keep today's result, the
    status stays with no dialog. The original 92 cases require it. The other choice is to ask here
    too. It changes 20 of the 92 expectations.
63. **Stop old app versions from syncing after the upgrade,** with the existing “update the app”
    message. Recommended. The cost: a learner's old device does not sync until its app is updated, and
    it cannot restore a new backup. Its own progress stays on it and syncs after the update.

Implementation is not approved. (Revision 13 replaced decisions 60–62; see §23.)

## 23. Revision 13: basic words earlier, film names out, one-time copy (23 December 2026)

Scope: the design, the plans and the local preview. No production code or data. The 205 words of
levels 1–3, their order, cards and kanji are the same, so both reviewed manifests stay valid.

### 23.1 Basic words come earlier

**Problem.** The kanji order treats N5, N4 and pinned words alike. So 肉 came at level 18 (today 13),
魚 at 20 (today 13) and 野菜 at 20 (today 11), while level 15 takes about a year.

**Rule.** Each N5 word has a latest level. Its kanji get that level as a deadline (rule 1b, §5.4):

- today's level, when today's app teaches it by level 20 (never before level 4);
- else level 16, when it is one of the 3,000 most used words in the subtitles;
- else level 22.

If the kanji slots cannot hold these deadlines, soft pins give way: the least used word first, never
an N5 or N4 word, and only when that frees a kanji. The kanji of levels 1–3 stay as reviewed.

| N5 words taught by level | 5 | 8 | 10 | 12 | 15 | 20 | 22 | 25 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Before | 37% | 63% | 73% | 77% | 83% | 92% | 96% | 99% |
| Revision 13 | 36% | 62% | 75% | 83% | 93% | 95% | 100% | 100% |

- 肉, 魚 and 野菜 are at level 11, 海 at 10, 問題 and 公園 at 13, 一緒 and 誕生日 at 14.
- N5 words that come later than in today's app: 35 (before: 105), none by more than 3 levels.
- 90% of the N5 words are credited by level 15 (before: 21). N4 stays at level 25.
- **The cost.** N4 words by level 15: 46% (before: 56%). By level 20 it is 66% (before: 67%). 25 less
  common words, such as 漁業, 狐 and 鍋, leave levels 1–20.
- **Pace** (30 simulated learners, Steady, the same engine): level 10 on day 226 (before: 240), level
  15 on day 367 (before: 354), 98 reviews a day (before: 99). After one year a learner has started
  640 N5 words (before: 566). `repro/pace13.mjs`.
- **Still late:** 食堂 is at level 21, and 漢字, 鉛筆, 雑誌, 玄関 and 冷蔵庫 at 22. They are rare in films.
  A lower limit costs more: with all N5 words by level 20, 82 of today's level 1–20 words leave.
- One word misses its latest level: 私 わたくし waits for level 20 by the formal-speech rule.

The seven “later” proposals of decision 37 are applied: 所 しょ and 上 うわ wait for level 15, 下 もと, 医
and 院 for level 20, 父上 and 祖 for level 30.

### 23.2 The subtitle words are read one by one (AI review)

**Problem.** 1,712 words came from the subtitles only. No JLPT list has them, and the counts have no
part of speech. So names (サム, フィンチ), pieces of English (ザ, アンド), letters and wrong matches (蛾
“moth” from the particle が) entered the list.

**Rule.** Every subtitle-only word needs a verdict, kept or out. AI review gave the verdicts; no human read this list. The build stops and names each
word that has none. So a new count, or the word that fills a gap, can never enter unread.

170 words left. 144 subtitle words and 26 N1 words took their places, so N1 credit is 2,158 (before:
2,133; target 2,133). Another 25 candidates were read and rejected. The reasons for all 195: 62 names,
41 pieces of English and letters, 70 wrong matches, 9 cut words (お姉, ちょ), 8 vulgar words or slurs,
1 line about subtitles, and the 4 full-width counts of decision 37 (７時). くそ stays, from level 15.
Real loanwords stay (ワクチン).

The verdicts are in `.workbench/level-preview/subtitle_review.py` and `subtitle_kept.json`. The Jiten
anime list was not used to decide (decision 14).

### 23.3 Progress moves with a one-time copy

**Problem.** The rule of §22 needs a synced record with seven states, notes before every learner write,
its own merge step, and changes to the dialog, to the backup check and to four write paths. It protects
about 3 words of a level-5 learner.

**Rule.**

1. For each merge pair: if the kept word has no status row and no SRS row, copy the retiring word's
   rows to it. If it has any row, do nothing. The retiring rows stay.
2. Set one synced preference, `item_merges_applied`, in the same transaction. When it is present,
   the step does nothing. So a reset is never undone by a second copy.
3. Run the step at the first start, on a backup before it is restored, and inside a sync on the
   shared file, this device and the other device. Each file without the marker gets the same copies.
4. The rest is the app's ordinary merge, with its one dialog. No rule of the merge changes.

Two retiring words can never share a kept word (Part A Task 5 checks the map).

**Comparison** on the 12,288 two-device histories of §22.4. These are generated histories, not
learners, and most of them are unusual on purpose.

| Rule | Loss with no dialog | Own reviews lost | Endless re-upload | Code and tests |
| --- | ---: | ---: | ---: | ---: |
| Revision 12 | 0 | 0 | 0 | 885 lines |
| One-time copy | 744 | **0** | 0 | 431 lines |

**The known limit.** With a shared file, something is lost only when **all** of this is true: the learner
has two devices, one of them has its own progress on the same kept word (四 よん) from before the update,
and that progress was not synced before the update. Then the status of that word, or the copied reviews
of 四 し, can disappear. The learner's own reviews of 四 よん never disappear, and the rows of 四 し stay
in the database. The fix for the learner is one tap (set the status again). With no shared file, two
devices can also lose a reset, as today.

**Evidence.** `.workbench/level-preview/migration/r13/run.sh` (20 seconds) tests a temporary copy of the
app: 16 new tests on real SQLite, and the app's own sync, restore and backup tests, 330 in total. One new
test pins the known limit. Phones, live sync and the real compiled curriculum are not tested.

### 23.4 What is out of date

- The simulations of first month, milestones, workload and level sizes (§16–§21) used the earlier list.
  The first-month figures cover levels 1–3, which did not change. Repeat the others before release.
- JLPT credit for N5–N2 is unchanged. The N1 proposals of §20.2 are now 2,195 and 2,192. Two new N1
  words needed a decision: 脚色 (credit kept) and 大家 たいか (no credit). Both are proposals.
- The preview has 699 radicals (144 retire; revision 14: 704, §24), 2,050 kanji (54 retire) and 8,994 words (4,820 retire).

### 23.5 Decisions

The operator asked for these three changes on 23 December 2026. The exact words still need the
operator's review in the preview. Implementation is not approved.

64. **One-time copy** (§23.3). Replaces decisions 60, 61 and 62. Decision 63 (old app versions stop syncing
    until they are updated) stays: an old app cannot run the step.
65. **Latest levels for N5 words** (§23.1): today's level, else 16, else 22.
66. **A verdict for every subtitle-only word** (§23.2), and the “out” and “later” proposals of decision 37.

## 24. Revision 14: radicals that look like the shape in the kanji (23 December 2026)

Scope: the design, the plans and the local preview. No production code or data.

### 24.1 Problem

The operator asked whether each radical matches the shape in the kanji. The order was correct: every
radical comes before its kanji, and every kanji before its words (0 errors in 4,463 radical links and
12,469 kanji links). The shapes were not. 91 of 2,050 kanji showed a part that does not look like the
kanji, for three reasons:

- `FORM_ALIASES` folds different shapes into one: 学 showed 小 for ⺍, 受 showed 爪 for ⺤.
- KanjiVG names a part by its origin: 礼 showed 乙 for 乚, 尊 showed 八 for 丷, 欄 showed 束 for 東.
- A piece was counted twice: 章 = 音 + 早 has two 日, 主 = 亠 + 王 has one line too many.

The stroke check of §5.5 counts strokes. It does not compare shapes, so it passed all of them. Most of
these parts are also wrong in today's app.

### 24.2 The rule

**A part must look like the shape in the kanji.** The same radical may be shorter, narrower or flatter
because of its place (足 in 路, 竹 in 筆, 雨 in 雪).

Five new radicals (names approved by the operator, 23 December 2026):

| Shape | Name | The card showed | Kanji |
| --- | --- | --- | ---: |
| ⺍ | sparks | 小 | 20 |
| ⺤ | claw (top) | 爪 | 14 |
| ⺷ | sheep (top) | 羊 | 6 |
| ⺦ | plank (left) | 爿 | 4 |
| ⺗ | heart (bottom) | 忄 | 3 |

- **⺍ also stands for ⺌** (当, 光, 鎖, 尚, 肖). The operator chose one radical for the three short strokes
  on top. In these five the middle stroke is straight in the kanji.
- **⺦ is 爿 with its real shape.** It keeps the slug, so a learner's progress on it stays. All four
  kanji of 爿 have the shape ⺦.
- **小, 羊, 忄 and 爪 stay** for the kanji that really contain them.
- 罔, 鼡 and 卂 stay from today's app. 吊 and 臭 are not needed as radicals.
- 走, 足, 才, 尺, 曲, 成 and 屯 are their own radical. No bundled font draws 龰, the base of 走 and 足.
- Separate dots are 丶, shown as often as they appear: 冬 = 夂 + 丶 + 丶, 楽 = 白 + 丶 × 4 + 木.

The preview now has **704 radicals** (142 retire; 爿 is kept as ⺦). The full list of 91 splits is
`SHAPE_PARTS` in `.workbench/level-preview/radical_parts.py` and the table “kanji with corrected parts” on
the page.

**Pace** (30 simulated learners, Steady, before → now): level 10 on day 226 → 222, level 15 on day 367 → 365,
98 reviews a day in both. So the new radicals cost no time.

### 24.3 The check

The build compares each part, as KanjiVG draws it inside the kanji, with the radical's own glyph: the
source name, the stroke count, the stroke types and the place of each stroke. A difference stops the
build and names the kanji, until a review has looked at it. The review then corrects the split or
adds the drawing to `shape_reviewed.json`. That file starts with 484 drawings and 81 hand-made splits,
all compared as pictures by AI review in the app's fonts (Zen Kaku Gothic New, then Noto Sans JP). The operator approved the radicals
and the splits (decision 67), not each drawing.

With the 91 corrections switched off, the check finds all 91 and nothing else.

### 24.4 Small differences that stay

The top stroke of 厂 slants in 盾, 栃, 逓 and 后. 乚 has a hook, and 直, 県, 断 and 継 do not. 艮 and 良 have one
stroke less in 即, 既, 郷, 爵, 郎 and 朗. 者 has one dot more in 箸 and 賭. 鳥 has no feet in 島. The page lists them.

### 24.5 Decisions

67. **A part must look like the shape in the kanji**, with the 91 splits, the 5 new radicals and the check
    (operator, 23 December 2026). The nine splits of 並, 尊, 弟, 猶, 曽, 主, 亡, 延 and 卵 came from the check after
    the first 82. They need no new radical. The operator approved the radicals, with these nine and the five
    names, on 23 December 2026. This does not approve the implementation or new content.
68. **One radical ⺍ for ⺍ and ⺌** (operator, 23 December 2026).

Still open: the mnemonics of the new radicals and the 91 kanji (content work, not approved).

**Names that belong together.** 羊 is “sheep” and ⺷ “sheep (top)”; 爪 “claw” and ⺤ “claw (top)”; 心 “heart”, 忄
“heart (left)” and ⺗ “heart (bottom)”. They are separate radicals, and none of them retires. The answer check
ignores the words in brackets, so “sheep” is a correct answer for both. This is the pattern of today's
手 “hand” and 扌 “hand (left)”.

**24 pairs have exactly the same name**, for example 几 and 枼 “table”, 罒 and 罔 “net”, 戈 and 矛 “halberd”. In 23 of
them both radicals are in today's app. Two radicals may not share a name (`build_decomposition.py`), so
one radical of each pair gets a new name (revision 16, §26).

## 25. Revision 15: basic words first inside a level (23 December 2026)

**Problem.** Inside a level, the order followed the kanji and then the merged frequency. So in level 5, 部下
“subordinate” and 夫人 “Mrs.” came before 大きい and 人.

**Rule** (decision 69, operator, 23 December 2026). From level 4, the N5 words lead their level. Inside the N5 words, and
inside the other words, the old order stays. No word changes its level. Levels 1–3 keep their reviewed
order. The lesson planner still waits until the kanji of a word are at Guru, so another word can come
before an N5 word whose kanji are not ready.

**Result** (20 simulated learners, Steady, levels 4–13). On average a learner meets an N5 word after 46% of its
level (before: 57%). The pace does not change (level 15 on day 356 in both). To move the kanji of
these words first too was tested and rejected: 45%, but level 15 comes 6 days later.

**Spelling.** アウト was shown as ＯＵＴ, because the dictionary puts the letters first. It is now アウト.

## 26. Revision 16: each radical has its own name (23 December 2026)

**Rule** (decision 70, operator, 23 December 2026). No two radicals have the same full name. The words in brackets
are part of the full name, so “heart” and “heart (bottom)” are different. The build stops if two radicals
have the same full name.

In 24 pairs one radical keeps the name and the other gets a new one. The operator approved these names:

| Name today | Keeps it | Changes | New name | Why |
|---|---|---|---|---|
| not | 非 | 勿 | ban | it means “do not” |
| old | 古 | 耂 | old man | the top of 老 |
| net | 罒 | 罔 | fishing net | used in 網 |
| right | 右 | 是 | tick mark | already in its story |
| divination | 卜 | 彖 | boar | an older meaning |
| water | 水 | 氺 | water (bottom) | the same pattern as heart (bottom) |
| table | 几 | 枼 | leaf | used in 葉 |
| sword | 刀 | 戠 | war cry | sound 音 and weapon 戈 |
| roof | 宀 | 屋 | shop | a real meaning |
| put together | 并 | 冓 | scaffold | its shape |
| return | 戻 | 复 | round trip | used in 往復 |
| two hands | 廾 | 𦥑 | grasping hands | a hand on each side |
| three | 三 | 彡 | scratches | its story has claw marks |
| false | 叚 | 辟 | punishment | a real meaning |
| exchange | 兑 | 替 | swap | the same idea |
| halberd | 戈 | 矛 | spear | a real meaning |
| cloud | 云 | 雲 | rain cloud | 雨 “rain” is on top |
| wrap | 勹 | 包 | package | a wrapped thing |
| think | 思 | 侖 | bookshelf | its shape |
| warrior | 武 | 戉 | battle axe | a real meaning |
| wide | 広 | 曼 | mandala | 曼荼羅; also the sound まん |
| dragon | 竜 | 龍 | great dragon | the older form |
| soldier | 兵 | 卆 | ninety | 九 (9) and 十 (10) |
| round | 丸 | 睘 | stare | a real meaning |

**Shorter names** (decision 71, operator, 23 December 2026). For seven radicals the name was a note from the
dictionary. The new names:

| Radical | Name before | New name |
|---|---|---|
| 尢 | crooked-big radical (no. 43) | crooked leg |
| 舛 | dancing radical (no. 136) | dancing feet |
| 廴 | long stride or stretching | long stride |
| 卯 | sign of the hare or rabbit | rabbit |
| 㕣 | a marsh at the foot of the hills | marsh |
| 丩 | to join or connect the vine | vine |
| 禹 | name of a Chinese emperor | emperor Yu |

**What stays.** Only names change. Each radical keeps its slug, its level, its place in the order and the
learner's progress.

**Content work, not approved yet.** Ten of these radicals have a story that says the old name: 勿, 耂, 是, 枼, 复,
彡, 矛, 戉, 卯 and 㕣. The story of 廴 already says “long stride”. Each needs a small text edit. Do not generate these stories again.

**Kanji cards.** 屋, 替, 矛, 雲 and 包 are also kanji. Their kanji cards keep today's meaning (雲 “cloud”), so there the
radical and the kanji have slightly different names.

## 27. Revision 17: the operator's review of the build (24 December 2026)

**Shopping B** (decision 72, operator). The words of levels 1–3 and their order are approved for the content phase. All 205
positions and the shared card fields match the selected preview. This is not the approval for a release:
`beginner_manifest.json` has no release approval, so the release check still stops (§29).

**The four open spellings** (decision 73, operator). No spelling is open now.

| Spelling | First | Later |
|---|---|---|
| 管 | くだ (level 30) | かん (level 31) |
| 位 | くらい (level 29) | い (level 30) |
| 己 | おのれ (level 53) | おら (level 54) |
| うち / 内 | うち “home / house (my own)” (level 4) | 内 うち “inside / within” (level 15) |

**The two meanings of うち.** The level 4 card said “home / inside (group)”, but its mnemonic and its three examples are
only about the home. The build had linked it to the dictionary entry 内 “inside”, and a second card うち “one's house”
came at level 7. Now うち is the home (JLPT N5) and 内 is the inside (JLPT N4), as in the JLPT lists. 内 is a word of the
released app that the list had merged into うち; it stays now, with its id and its progress. The second うち leaves (it was
never released). The list still had 8,994 words then (8,996 after §28), with 60 merges (was 61). Levels 1–3 do not change; 13 words of later levels
move by one or two levels.

**JLPT exceptions** (decision 74, operator). They are reviewed in small batches. The first batch is the 25 exceptions of N5.

## 28. The N5 JLPT exceptions (24 December 2026)

**Decision 75 (operator).** The 25 exceptions of N5 are approved, with changes to some card texts that are still to be entered.

- **14 cards stay as they are.** `jlpt_exceptions.json` holds the decision `card-ok` and the text of the card. A later change of
  that card stops the build.
- **8 cards get a new text:** 嫌, 鳥, 本当, また, 休み, 横, そう and 文章. They keep the decision `pending` until the operator
  confirms the final words, so a release still stops on them.
- **2 words are taught in kana:** あめ “candy” (level 10) and しょうゆ “soy sauce” (level 8). ラジオカセ is left out.

**A word in kana gets a place of its own.** The list has 8,996 words now (was 8,994), and no word leaves for the two new ones. 71 words
move: 67 of them by one or two levels, and the largest move is nine levels. Levels 1–3 and the levels of all kanji do not change.

**あめ and 雨 are one prompt group** (§5.1), with 雨 first (level 9). Each has a review cue: 今日は【雨】です and 【あめ】を食べます. No human has
read these two cues, or any other cue (§37.3).

**A hand decision with no effect stops the build.** A card text for そう(そう) had no effect before, because the build looked for the name in the
whole dictionary. Now each name in `cards`, `labels`, `wait`, `rough`, `keep_counts`, `remove`, `entries`, `pin`, `exact_levels` and
`wait_for_grammar` must have its effect.

## 29. The last N5 cards, and four gaps in the checks (24 December 2026)

**Decision 76 (operator).** The final words of the N5 cards. All 25 exceptions of N5 are decided, and N5 counts 704 of 705.

| Word | Level | Card before | Card now |
|---|---|---|---|
| アパート | 3 | apartment building | apartment / apartment building |
| それでは | 8 | well, ... | well then / in that case |
| ない | 2 | there is no; not | there is no / don't have / not |
| 嫌 | 12 | unpleasant; not wanting | unpleasant / unwilling |
| 本当 | 9 | truth; real | true / real / truth |
| そうです | 1 | that is so | that is so; the answer “it looks to me” is not accepted any more |

The other six cards (鳥, また, 休み, 横, そう, 文章) stay as proposed. The new table `not_accepted` in `word_list_overrides.json` holds the answers that a
card must not accept. The appearance and hearsay meanings of そうです belong to their grammar points.

**Two of these cards are in the reviewed levels 1–3:** ない and アパート. The selection, the order and all other fields stay equal.
`beginner_manifest.json` records both changes with the hash of the text that was approved before.

**Four gaps in the checks are closed.** Each one has tests that failed before the correction.

1. **New items are checked.** They keep the mark `new`, and the report adds every other reason. The release check counts these reasons.
2. **An approval belongs to one list and one text.** `beginner_layer.json` names the selected list (`rampB_shopB`). The manifest names its list and has two
   approvals, `content` and `release`. Each one holds the list and the SHA-256 of the words. The build needs the content approval, and a release
   needs the release approval, which nobody has given. The field `status` is gone. The release check also compares the generated items of levels 1–3
   (form, reading, card, label, level, order, starter place, required kanji) with the manifest, and the counts of each level with the compiled
   database (`--db`; without it, the bundled file that a release publishes).
3. **Passages are checked in both directions.** The report shows three separate lists: above the level, used but not declared, declared but not used. The title, the
   Japanese summary and the questions must also stay at the level. The declarations describe the body only, because the app links only the body.
4. **The build checks the N1 evidence.** `wordlist/build.py` makes the audit from its own list. It checks every decision in `jlpt_n1_pins.json` before it accepts the
   list or selects again with a larger N1 share. A decision that is missing, stale or not needed stops the build. Only the baseline (2,158) selects words. The two
   proposals (2,195, and 2,192 without the decisions on hold) are separate. Studio shows the counts and the evidence.

## 30. The N4 JLPT exceptions, and the answers of a new card (24 December 2026)

**Decision 77 (operator).** The 22 words and the one row of N4 are decided. N4 counts 650 of 651. いくら～ても is left out, because it is a grammar pattern.
ご主人, 泊まる and 入学する keep their cards. The new cards:

| Word | Card |
|---|---|
| 月 | moon / month |
| 通る | to pass by / to go through |
| 起こす | to wake (someone) up / to cause |
| 建て | -story (building) |
| 決して | never / by no means (with a negative) |
| 以下 | … or less / … or fewer |
| 以上 | … or more / that's all |
| 旅館 | Japanese-style inn |
| 連れる | to take (someone) along / to bring (someone) |
| おる | to be (humble form of いる) |
| 部長 | department manager / department head |
| 一杯 | full / one cup (of) |
| 周り | surroundings / around |
| 合う | to fit / to match / to suit |
| 汽車 | steam train |
| 回す | to turn (something) / to spin (something) / to pass around |
| おかげ | thanks to / owing to |
| 番組 | TV or radio program |
| けんか | quarrel / fight |

喧嘩 is taught in kana as けんか (level 9) and gets a place of its own. The list has 8,997 words now (was 8,996), and no word leaves. 33 words move: 30 by one
level, 家事 9 → 11, 遠足 19 → 25 and 特売 26 → 35. No kanji level moves. Levels 1–3 and their approval do not change.

**The earlier answers of a card (decision 78, operator).** A new card text must not lose a right answer without a decision. Each card in `cards` needs a decision for
every earlier answer: it is on the new card, or in `also_accepted`, or in `not_accepted`. The build stops on an answer that nobody decided. The answers that the last N5 batch lost
are back (本当 “reality”, 嫌 “disagreeable”, アパート “apartment block”).

**Content work, not started.** Write two contrasting review cues for 月: one for つき “moon / month” and one for がつ “month (of year)”. Until then the release
check lists both words as words that need a cue.

**N3 is next.** The recommendations for its 74 words and 9 rows are in four batches in `2026-12-24-jlpt-n3-review.md`. None of them is in the build yet.

## 31. The N3 and N2 JLPT exceptions (24 December 2026)

**Decision 79 (made without the operator, with the operator's approval of this way of work).** The 74 words and 9 rows of N3 and the 65 words and 26 rows of N2 are decided. Most
get a card that shows the sense of the row. 16 N2 and 7 N3 words come in, in kana, because their kanji are outside the set. 縒り and 艘 stay out. Grammar rows stay grammar.
The build then counted N3 2,054 of 2,064 and N2 1,679 of 1,701. The audit (§32) made the N3 number smaller again, because it took wrong matches out.

Every decision of §31–§35 is a row in the ledger: `2026-12-24-curriculum-decision-ledger.md` (rules and design decisions) and its `.tsv` file (4,438 rows with a reason).

## 32. The audit of the words (24 December 2026)

Nine independent AI reviewers read the whole list, in parts. A tenth read the kanji and radicals, and an eleventh the build code. No human read it. Each proposal was checked before it went in.

- **Decision 80: cards and answers.** 2,949 words get a better card, more right answers, or both. 211 words have answers that they must not accept.
- **Decision 81: spellings.** 26 words get their normal spelling (`spellings` in `word_list_overrides.json`): full-width digits, old okurigana, kanji for a word that is written in kana.
- **Decision 82: pieces and second forms leave.** 21 pieces of words and 15 second forms (信ずる for 信じる). A learner of the second form keeps the progress on the word that stays.
- **Decision 83: labels.** 54 register labels, for words that can embarrass a learner (お前, 食う, 便所).
- **Decision 84: JLPT matches.** The card of each matched row was compared again. 58 cards teach the sense in other words (`card-ok` keeps the exact card). 6 teach another sense, and
  their row does not count. 4 rows are grammar patterns, and 3 rows had the wrong dictionary entry.
- **Decision 85: words with the same sound.** 18 more kana words share a prompt group with a kanji word (よる and 夜, かける and 賭ける). The pairs with a word of levels 1–3
  (やめる / 辞める, かく / 書く, いる / 要る, かえる / 帰る, つく / 着く) wait for the cue project, because those levels need a cue that the operator has read.

## 33. The build stops on more mistakes (24 December 2026)

1. The app compares a typed answer with each stored text as a whole. The build now stores one answer in each text.
2. The word type comes from the sense on the card: 本 “long objects (counter)” is a counter. A word with no type stops the build, and so does a hand class for a word that left.
3. Each verb pair names two words of the list, and no pair is also in the rejected file.
4. A chosen spelling, a same-spelling row, or a place with no effect stops the build.
5. `ladder.json` is written only when every check passes.
6. A changed card asks for a new story only when the story names no word of the new card.
7. Of the kanji with equal strokes, the ones that `levels.json` pins come first. This holds levels 1–3 while the list grows.
8. `chain.sh` builds everything and stops when a dictionary is another file than the one in `sources.sha256`. `tests.sh` runs every Python test, also in CI. The approved list is in the
   repo (`testdata/approved_list.json.gz`), and the tests name each difference from it.

## 34. Everyday words that films seldom use (24 December 2026)

**Decision 86.** The subtitle counts do not know the words of shops, food, homes and polite daily speech. 106 of them come in (いらっしゃいませ, お帰りなさい, おばあちゃん, 韓国, 豆腐, 返品する), each with
a place, and すし is now in kana. No word leaves for them. The list grows from 8,997 to 9,133 words (8,994 in the approved preview).

**The effect on levels, against the approved list.** Levels 1–3 are equal. Of 8,949 common words, about 7,180 keep their level, about 1,650 move by one or two levels, and 113 move by more. About 40
of the 113 had a level of 19 or 25–26 only because a slot was free there. The longer list fills those slots, and the words go to their natural level, about 35 (歯車, 郵送, 初歩). The intended moves: いいこと
53 → 9, いってらっしゃい 43 → 4, しょうがない 40 → 13, 看護師 55 → 29, ちょうだい 45 → 20. 沈む goes 18 → 35, because its kanji gave its slot to an N5 word. Seven kanji move in levels 1–20 (花 連 現 説 良 沈 鍵).
戴 leaves the 2,050, and 愁 (郷愁) comes in.

## 35. Kanji cards and radicals (24 December 2026)

**Decision 87: kanji cards.** `kanji_cards.json` holds the decisions of the AI review for 595 kanji: the everyday meaning first, more right answers, and a second on'yomi for 31 kanji (人 じん and にん). A
kanji with a reviewed story keeps the word of its story on the card. In levels 1–3 only right answers were added.

**Decision 88: radicals.** 30 radicals get a new name, and 26 kanji get corrected parts, each one drawn and compared. There are 701 radicals (704 before). 112 radicals that few kanji use stay, because
they are also kanji of the course (§5.5).

## 36. The final skeleton (24 December 2026)

| | Before this project | Approved preview | Final skeleton |
|---|---|---|---|
| Words | 9,749 | 8,994 | 9,133 |
| Kanji | 2,000 | 2,050 | 2,050 |
| Radicals | 817 | 704 | 701 |
| Grammar points | 161 | 161 | 161 |
| Passages | 60 | (test passages only) | 58 |

JLPT rows that a card teaches: N5 704 of 705, N4 648 of 649, N3 2,047 of 2,063, N2 1,679 of 1,701, N1 2,173 of 2,665.

| By level | Words in Tatoeba: before | now | Whole sentences: before | now | Top 1,000 anime words: before | now | Top 5,000: before | now |
|---|---|---|---|---|---|---|---|---|
| 5 | 24% | 41% | 1% | 3% | 7.4% | 18.3% | 2.7% | 6.5% |
| 10 | 48% | 62% | 6% | 15% | 20.9% | 42.5% | 6.6% | 16.9% |
| 20 | 61% | 76% | 16% | 32% | 40.8% | 66.7% | 15.6% | 35.1% |
| 30 | 71% | 84% | 23% | 47% | 56.2% | 83.8% | 29.3% | 51.4% |
| 45 | 77% | 90% | 32% | 63% | 64.1% | 92.8% | 43.9% | 68.2% |
| 60 | 81% | 93% | 38% | 71% | 68.8% | 93.9% | 51.9% | 79.6% |

**The learner simulations** (the approved method: 30 learners for a year, 300 learners for the first 90 days, realistic recall). “P” is the approved preview, “F” the final skeleton.

| Pace | Day of level 5, P / F | Level 10 | Level 12 | Level 15 | Reviews a day | Words started in a year |
|---|---|---|---|---|---|---|
| Steady | 99 / 99 | 222 / 227 | 281 / 282 | 365 / 367 | 98 / 97 | 1,774 / 1,768 |
| Relaxed | 109 / 103 | 236 / 240 | 297 / 298 | 379 / 382 | 95 / 94 | 1,757 / 1,693 |
| Light | 129 / 129 | 291 / 295 | 362 / 367 | after a year | 73 / 72 | 1,324 / 1,321 |

The goals of the first month (introduce yourself, ask the price, buy something, tell the time) come on the same day in both lists, or one day earlier.

**Verified:** two full builds give the same files. No id changed, and no id of the released app is lost. The 60 merged words name a word that is in the list. The level counts of the compiled database (a
temporary file) equal the ladder. The bundled database is not replaced.

**Not done, by the operator's decision:** content, review cues, Part B, release.

## 37. Answers against the app, 礻, and who reviewed what (25 December 2026)

### 37.1 Answers against the app

The app compares the typed text with each stored text as a whole (`mobile/src/core/answer/meaningEvaluator.ts`). It ignores case and dots at the
**end** of a text, but not dots at the start or in the middle. The generator counted parts such as “... or more” as taken, and the app did not
take “or more”. All 12,045 cards were compared with the app's own evaluator:

- 29 cards showed a part that the app did not take (11 words, 16 grammar points, and 贯 and 厘, whose numbers are not a fault).
- 7 stored answers were broken pieces (“how !”, “lady (of high social status”).
- About 290 cards have words in brackets at the start or in the middle. The app refused “my father” for “(my) father”.

**The rule now** (`_build/wordlist/answers.py`): the dots at the edge of a part mark a missing word, and nobody types them, so the part is stored without
them. Dots **in the middle** (“either ... or”) stay as they are. No piece of such a pattern becomes an answer by itself; a right short form is a decision
by hand. Words in brackets at the start or in the middle are optional, so the text with them and the text without them are right. 330 words have other
answers now (15,147 → 15,457 stored texts). No word card, level, order or id changed.

| Word | Also right now | Still wrong |
|---|---|---|
| または “or / either ... or” | either or | either |
| 以降 “on and after / from ... onward” | onward, onwards, from then on, and later, and after | from onward, after |
| 並びに “and / both ... and” | and also, as well as | both and, both |

`scripts/meaning-answers.test.ts` runs the app's evaluator on the generated cards in `npm test`. `mobile/` is not changed. Ideas for Part B, not
decided: the evaluator could ignore a first “to”, “the” or “a”, and read a curly apostrophe as a straight one.

### 37.2 礻 is “offering table”

**Decision 89 (operator).** 示 is “altar / show”. 礻 was “cult” and is now “offering table”. The slug (`cult`) and the id stay. The picture shows a thin
offering table with incense and rice, so it stays. These texts name the old word and are `flagged_for_rewrite`: the story and the image prompt of 礻, and
the stories of 社, 祖, 祈, 祝 and 福. 礼, 神, 視, 禅, 祉 and 祥 have no story yet; a new one must use the new name.

**No text keeps “reviewed” when its card or its parts changed.** 11 radicals (勿 礻 ⺦ 是 复 枼 彡 㓁 戉 矛 疋), 43 kanji (the five of 礻 are in this
number) and the word ええ had a story that no longer fits. They are `flagged_for_rewrite` now. `reports/content_marks.py` has a new check for this.

### 37.3 Who reviewed what

| What | Who |
|---|---|
| The design, the choice of Shopping B, ramp B and the radical limit | the operator |
| The words and the order of levels 1–3, and two new card texts, for the content phase (decision 72) | the operator |
| Four spellings, the N5 and N4 exceptions, the rule for earlier answers, the way of work (decisions 73–79) | the operator |
| The radicals, their names and the splits of 23 December (decisions 67–71), and 礻 (decision 89) | the operator |
| Each other row of the decision ledger: N3, N2 and N1 rows, cards, answers, 595 kanji cards, 30 radical names of 24 December | AI review |
| The verdict on each subtitle word (`subtitle_review.json`) | AI review |
| The comparison of each drawing (`shape_reviewed.json`) | AI review |
| **All 32 review cues** | AI review (19) or nobody (13). **No human read a cue** |
| Content with `review_status: reviewed` | the operator, for the batches that `docs/working-history.md` names. The files hold no name (`reviewed_by` is empty) |

Earlier text said that a person read 19 cues. There is no record of that, so it is corrected. Each reviewed cue has a `by` field now, and the release
check counts each cue that the operator did not read (32).

### 37.4 What is next

- The proposed cards of levels 1–3: [`2026-12-25-beginner-card-proposals.md`](2026-12-25-beginner-card-proposals.md). Approved, see §38.
- The content: [`../plans/2026-12-25-content-generation.md`](../plans/2026-12-25-content-generation.md). It also holds the five deferred pairs. The release
  check names them until each pair has a prompt group.

## 38. The content phase starts (25 December 2026)

### 38.1 Decisions

| # | Decision (operator) |
|---|---|
| 90 | The 16 proposed cards of levels 1–3 are approved for the content phase. Words, order, levels, slugs and ids do not change. The release approval stays open |
| 91 | The operator starts each content run |
| 92 | The operator reads every text of levels 1–10. §5.11 does not change. This can be decided again after the pilot |
| 93 | Passages that fit stay, others are repaired, missing ones are written |
| 94 | The two retired passages are repaired and keep their ids |
| 95 | A native speaker should read the pilot; the drafts do not wait for this |

### 38.2 The rules of the tools

- **One work list** (`_build/generate_content/worklist.py`) says what is open for every kind of text, from the content files of now. The lanes select from it.
- **A review belongs to a text, not to an item.** `_build/review_records.json` holds the fingerprint of the text that was read, for the operator and for
  the AI review apart. A change of the text through any path ends the review. The label `review_status: reviewed` has no effect without a human record.
- **Examples obey the level** in words and in grammar. A set that is partly good keeps its good sentences. The ten starter cards use only starter words.
- **Known pool failures** are listed one by one in `_build/known_pool_failures.json`. The build stops for every other failure.
- **A story must land on a word that its card shows, and must not use a name that a card rejects.** New stories are refused, and stored ones are marked.
  A new story must land on the first meaning of the card.
- **No lane accepts the present text of an open item.** So an item that was written is closed, or it is refused before anything is saved.
- **Each text has its own status in Studio:** story and example sentences of a word; lesson, mnemonic and sentences of a grammar point.

The measured state, the tasks and the level 1 checkpoint are in [`../plans/2026-12-25-content-generation.md`](../plans/2026-12-25-content-generation.md).

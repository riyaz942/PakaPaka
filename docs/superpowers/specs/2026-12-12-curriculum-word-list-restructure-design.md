# Curriculum word-list restructure — design

Design date: **2026-12-12**. Revision 3: **2026-12-14**. Status: **approved for implementation
planning** (operator, 2026-12-14). Content regeneration starts only after the operator reviews the
final preview.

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
   level from 4 to 60**. Revision 3 recommends ramp B (115, 125, 135 and 145 in levels 4–7) with
   the same total; the operator confirms it (§6.2).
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

- **No content writing in this project.** Mnemonics, example sentences and passages for new and
  marked items are the next project, in the operator's writing lane. This project ends with the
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
   has 20 such rows (N5 1, N4 1, N2 14, N1 4), for example ラジオカセ, お元気で and 田ぼ.

Two coverage numbers are reported per JLPT level. **Coverage** is words in the list divided by
**all** matched words (also the words whose kanji are outside the set). **Strict coverage** also
counts the unmatched rows as missing. A word that has the same spelling and reading as a list word
counts as covered, because one item holds both senses (有る / 或る, both ある). Revision 1 put about
300 unmatched rows into the list as words that JMdict does not have, and it counted them as
covered. Revision 2's merge target left out the words with kanji outside the set, and stopped at
97%. Revision 3 fixes both.

**Explicit exceptions (revision 3).** The target is every N5–N2 word. The build **fails** when an
N5–N2 word, or an unmatched N5–N2 row, is not in the list and the hand-kept **exception list** does
not name it. An exception holds the word, the reason and the decision:

- teach the word in kana;
- add the kanji to the set;
- leave the word out, with a reason (for example: a grammar point teaches it).

In the preview, 29 N5–N2 words need an exception, all because a kanji is not in the set: 飴 and 醤油
(N5), 喧嘩 (N4), 9 in N3 (頬, 眩しい …) and 17 in N2 (頷く, 絨毯 …). The preview proposes "teach in
kana" for each. The operator decides. Every other N5–N2 word is in the list.

| JLPT | Words matched | In the list | Kanji outside the set | Unmatched rows | Grammar rows |
| --- | ---: | ---: | ---: | ---: | ---: |
| N5 | 704 | 702 | 2 | 1 | 5 |
| N4 | 651 | 650 | 1 | 1 | 7 |
| N3 | 2,056 | 2,047 | 9 | 0 | 2 |
| N2 | 1,681 | 1,664 | 17 | 14 | 7 |
| N1 | 2,653 | 2,111 (80%) | 33 | 4 | 3 |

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
  of the N1 words** (operator, 2026-12-13). In the preview this share is 68% JLPT.
- A word that is in both queues takes its earlier position.
- The share is a setting. The operator can change it and rebuild.

The ~960 subtitle words that the coverage target leaves out are mostly film words (ダンサー, 大砲,
マント). The ~960 N1 words that it adds include 中枢, 介護, 設ける and 柔軟.

**A word is in the list only when:**

- it is a JMdict entry with a JmdictFurigana alignment for its spelling (existing rule);
- every kanji in it is in the kanji set (§5.3);
- it is not a grammar form or a phrase (the grammar-form rules above), and it is not a proper noun
  or a name;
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
ladder design asks), then 150–170 words in each of levels 4–60 (operator, 2026-12-14). Ramp B
(§6.2) makes levels 4–7 hold exactly 115, 125, 135 and 145 words. The sizes are one setting.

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
| 1 | greet people, thank them, say sorry, and answer yes or no | 2 | `GREETINGS_EXPR` | 23 |
| 2 | point at things and places, and ask what and who | 3 | `PRONOUNS_DEMONSTRATIVES` | 29 |
| 3 | ask when, how, why, how many and how much | 4 | `QUESTION_WORDS` | 11 |
| 4 | say numbers, prices and ages | 4 | `NUMBERS` | 27 |
| 5 | say the time, the day and the date | 5 | `TIME_WORDS`, `DATE_COUNTERS` | 39 |
| 6 | introduce themselves and their family | 5 | `FAMILY`, `PEOPLE` | 37 |
| 7 | talk about daily actions | 6 | `VERBS` | 62 |
| 8 | order food and drinks | 6 | `FOOD_DRINK` | 17 |
| 9 | find places and get around town | 7 | `PLACES` | 23 |
| 10 | describe things: size, colour, likes | 8 | `ADJECTIVES_I`, `ADJECTIVES_NA`, `COLORS` | 45 |
| 11 | count things when they shop | 8 | `COUNTERS` | 14 |
| 12 | talk about the body and feeling ill | 9 | `BODY` | 14 |
| 13 | talk about the weather and nature | 9 | `NATURE_WEATHER` | 18 |
| 14 | name things at home, school and work | 10 | `HOME_OBJECTS`, `STUDY_WORK`, `SCHOOL_SUBJECTS` | 51 |
| 15 | say how often, and link ideas | 10 | `ADVERBS_CONNECTORS` | 36 |
| — | textbook pins (`levels.json`: early verbs, days of the month, まだ/もう) | 2–10 | — | 26 |

**Representative sentences (revision 3).** Each objective has 3–5 sentences that a learner at its
last level should read and say. 74 sentences in the draft, for example:

- greet (2): はい、そうです。いいえ、ちがいます。 / はじめまして。よろしくお願いします。
- point (3): それは私の本です。 / トイレはどこですか。
- numbers (4): 三百円です。 / 私は二十五歳です。
- places (7): まっすぐ行って、右に曲がってください。 / 銀行は駅の前にあります。
- body (9): 頭が痛いです。 / かぜをひきました。

The build tokenizes each sentence. A sentence **passes** when every content word in it is taught
by the objective's level, and every grammar point that it lists is at or below that level. The
build fails when a sentence does not pass. The sentence words are the layer's **core**: they pin
first, before the other group words. In the preview, all 74 sentences pass. In revision 2, 40 of
69 failed: はい and いいえ were at level 10, 円 at 11, 歳 at 13, 好き at 10, 右 at 12, 左 at 13,
and 違う, 引く and りんご were not in the list.

**Exact levels for the first words (revision 3).** The level-1 demonstratives spread over levels
1–4, by the grammar of each level (level 1: です, か, は, の):

| Level | Words |
| ---: | --- |
| 1 | これ それ あれ, 何, 私, あなた, だれ, はい, いいえ, 本, 人, numbers 1–10 (三 … 九, 三つ … 九つ) |
| 2 | この その あの どの, ここ そこ あそこ どこ, どれ, そう, 違う |
| 3 | こちら そちら あちら どちら, いつ, いくら, いくつ |
| 4 | こんな そんな あんな どんな, どう, どうして, なぜ, いかが, どなた |

**Which words go in, and at which level** (draft rules, my call):

- **Core first.** Sentence words pin first, at the earlier of two levels: their level today, or
  their objective's level. A word with an exact level (table above) takes that level.
- **Group words.** A group word goes in when it is in today's levels 1–12, or when it is a JLPT N5
  word. It goes to the earlier of its level today and its objective's level.
- **One level per word.** A word in two objectives takes the earlier level (本 "book" at 1, not
  "counter" at 8).
- **Budget.** Pins may use at most **90% of the kanji slots** up to each level, and at most 110
  words in a level (45/70/90 in levels 1–3). The rest is for the rule. A word that does not fit
  stays out of the layer and comes in through the rule. In the preview, 114 group words did not
  fit; no sentence word missed.
- **Phrases.** The layer may hold set phrases (ありがとうございます, 一人で): the operator keeps it,
  so the phrase rule of §5.1 does not apply to it. Grammar forms still never go in.

Preview result: **472 hard-pinned words** in levels 1–10 (446 from objectives, 26 textbook pins).
Level 1 holds 33 layer words and 12 rule words (§5.4 rule 3). The thin objectives are still the
first place to add words: count (14) and ask (11).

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
  Preview: 560 words, none dropped. Today's level 1–20 words that go past level 20: **0**. In
  revision 1 this number was 185.
- **Rule 3 (word level):** each word that is not hard-pinned has a **frequency place**. This is
  its level when the merged order is spread evenly over the slots that the hard pins leave free.
  The build fills the levels from level 1 up:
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

  The build fails when a level in 4–60 holds fewer or more words than its size allows (150–170,
  or the exact ramp B size). It reports the words that come earlier than their place (2,799 in the
  preview, most of them by step 4). The split between `AUTHORED_WORD_LEVELS` and
  `DERIVED_WORD_LEVELS` goes away.
- Rules for radicals, grammar, passages and order inside a level do not change. Passages re-file
  by rule 5 until they are regenerated.

### 5.5 Fewer radicals (`import/build_decomposition.py`)

After the top-level KanjiVG split, the build repeats this step until nothing changes:

- A part that **one or two kanji** use is replaced by its KanjiVG child parts, when all of these
  are true:
  - the part is **not a kanji we teach** (体 stays 亻 + 本, as in WaniKani);
  - every child part has a name (one character with a meaning);
  - the kanji then has **at most 3 parts**, or **4 parts** when the replaced part is used by one
    kanji only (擁 = 扌 亠 乡 隹, as WaniKani does; 雍 goes away).

Other rules for the split:

- `KANJI_OVERRIDES` still win. A repeated child is dropped (existing rule).
- The new parts that this creates need a name (the test found 10–13, such as 㐄 and 舛).
- **A radical that no kanji uses is retired**, not parked at level 60. This retires 巳, ヨ and 曰.
  It also removes the 日/曰 pair from `visually_similar.py`.

Preview: 814 → about 664 radicals, and about 179 radicals retire. 語 becomes 言 + 五 + 口. To get to
WaniKani's 491, we would need its look-alike shortcuts (its "snake" for 危). We keep the true
parts, so we do not copy those shortcuts.

### 5.6 Migration for current learners

**Retired items** (an item that the new build does not produce):

- The item retires through `id-registry.json` (`npm run compile-curriculum -- --update-registry`).
  Its id is never used again. This applies to words, kanji, radicals and passages.
- The learner's rows (SRS state, study status, history) **stay in `user.db`**. They are not
  deleted, so nothing is destroyed. If the item comes back in a later build, its id and its
  progress come back too.
- Retired items leave lessons, reviews, counts and forecasts. §5.11 gate A makes this safe:
  today, old reviews for removed items can block real reviews.
- Backup export and sync already skip ids that the curriculum does not have, so a retired
  item's rows do not travel to other devices. This is accepted.

**Merged items** (two of today's words map to one dictionary entry). Revision 3 merges only the
same word, and keeps different words apart:

- **Merge** when the two differ only by する (電話 / 電話する) or by the kana or kanji spelling of
  one meaning (こと / 事, 入り口 / 入口, メガネ / 眼鏡, ご存知 / ご存じ). The kept word is today's
  earliest item. It keeps its id and its progress. It accepts the other spelling and meaning as
  answers. The other id retires.
- **Keep apart** when a merge would lose a distinction. Each stays its own item, with its id and
  progress, at its word's level or when its kanji come:
  - a different **reading**: 四 し / よん, 七 しち / なな, 九 く / きゅう, 十 とお / じゅう, みな / みんな;
  - different **kanji**: 速い / 早い, 上る / 登る, 始め / 初め, 張る / 貼る;
  - a different **meaning** (a different JMdict sense): 本 "book" / 本 "counter", 上げる "raise" /
    あげる "give", 掛ける "hang" / かける "make a call".
- Preview: 70 pairs, 58 merge and 12 stay apart. In revision 2 every pair merged, and some pairs
  were wrong matches (§5.1).
- **Progress moves when only the retiring word was studied.** The curriculum ships a
  **replacement map** (old id → new id, with its kind: `merge` or `passage`). At the first start
  on the restructured curriculum, the app runs a one-time, repeat-safe step, like the level
  conversion (`convertJlptPreference`):
  - only the retiring word has an SRS row or a study status → the step copies them to the kept
    id;
  - both have rows → the kept word's rows stay as they are;
  - the retiring word's rows stay in `user.db`, as for every retired item.

  The copy is the same on every device, so a sync sees the same row content (no conflict). This
  happens mostly inside the active level (both words at one level, such as 勉強 / 勉強する at level
  9), because the kept word is the earlier one.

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
- **Priority** (revision 3). Inside the day's lessons:
  1. Parts below the level that an active-level kanji or word needs (`lowerLevelPart`, D3) come
     first, as today. They count as active-level work, not as catch-up.
  2. Then, inside the catch-up share: the words of the active level's **test passages** that the
     learner has not started, because a passage can be taken only when all its words are learned
     (`canTakePassageAsTest`), and the radicals and kanji that these words need.
  3. Then the other catch-up items, by level, then by order inside the level.
- **Skip known words.** Browse gets a filter, "Below your level, not started", that lists the
  catch-up items (the app cannot tell an added item from a left-over one, so the label says what
  it shows). Each item page already has the "Known" control (`StudyStatusControl`). Revision 3 adds
  **"Mark all as Known"** on that filtered list: the learner can narrow the list (type, level,
  search) first. A confirm sheet (not a system alert) shows the count. One transaction writes
  `known` for every listed item that is not started. Each item can go back with its own control. A
  known item counts as passed and leaves the lesson pool.

What a learner gets (preview; a learner at level L who has started everything below L):

| Level L | Catch-up items | Days at half of Steady (10.5 a day) | Started items that retire | of which merged | Started items that move to L or later |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 5 | 261 | 25 | 3 | 0 | 54 |
| 10 | 840 | 80 | 20 | 5 | 97 |
| 15 | 1,381 | 132 | 41 | 8 | 210 |
| 20 | 1,750 | 167 | 134 | 11 | 102 |
| 30 | 2,586 | 247 | 650 | 38 | 533 |
| 45 | 3,476 | 332 | 2,437 | 54 | 847 |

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
| Passages | 60 | 11 | 30 move to a later level |
| Grammar example sentences | 1,554 | 61 | 168 |
| Word example sentences (words that stay) | 3,452 | 175 | 1,462 |

Levels 1–10 hold 1,263 words. 338 of them are new, with no content. 644 move down from later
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
- the **beginner layer**, by objective, with its sentences and their pass/fail, where the operator
  can change its words;
- the **N5–N2 exceptions** and the unmatched JLPT rows, with their decisions;
- the **merge table** (§5.6): merged pairs and the pairs that stay apart;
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
| Anime | **Not chosen yet:** a local-only anime word-frequency list (see below) | Per level L: share of anime word use that is taught by L; the most frequent missing words. |
| WaniKani | `.workbench/wanikani-compare/` (local) | Every common WaniKani word that is missing, with its reason. |

**Exposure is not comprehension** (revision 3). The check counts content-word tokens (no
particles, auxiliaries, names or numbers) whose word the app teaches by level L. It ignores
grammar, conjugation, particles and word sense, and it treats every taught word as known. So it
measures what the word list exposes the learner to. It does not say what the learner understands.

Content-word exposure, measured in the preview on 248,773 sentences (now → preview):

| By level | Content-word exposure | Sentences with every content word taught |
| ---: | ---: | ---: |
| 10 | 45% → 64% | 5% → 16% |
| 20 | 58% → 76% | 13% → 32% |
| 30 | 68% → 85% | 19% → 48% |
| 60 | 77% → 93% | 31% → 70% |

The most frequent missing words are mostly grammar (そう, はず, より, らしい). The others are
candidates for the overrides (サッカー, コート, 早起き, 年上, 休日).

**Anime source.** The check uses a word-frequency list from anime subtitles. Like the WaniKani
data, the list stays **local and private**: it is never checked in and never ships, and only the
report numbers are used. Until the operator chooses a source, the anime check does not run.
Nothing is downloaded yet. Facts found on 2026-12-14 (web pages only):

| | jpdb, MarvNC list | jpdb, Kuuuube list (v2.2) | Jiten, Anime list |
| --- | --- | --- | --- |
| Source | most of the jpdb.io corpus, exported through a deck userscript | "scraped from JPDB's enormous corpus of Japanese media" | Japanese subtitles of 3,927 anime (jiten.moe; the site has 20,055 titles) |
| Size | over 470,000 entries; file sizes not shown | entry count not stated; `JPDB_v2.2_Frequency_2024-10-13.zip` (+ kana variants); sizes not shown | entry count and file size not stated; Yomitan or CSV |
| Usage terms | no licence stated; jpdb.io's terms call automated access ("scraping") abuse | no licence stated; built by scraping jpdb | lists are **CC BY-SA 4.0**; commercial use allowed with attribution and share-alike; the site asks for no bulk scraping (the list is a normal download) |
| Anime apart from other media? | no: one mixed list (anime, drama, novels, visual novels) | no: one mixed list | **yes**: anime only; 11 other per-media lists and a global list |
| Ranks or counts? | not documented | values look like ranks; not documented | not stated on the pages |
| Last update | 2022-05 (cannot be updated: jpdb now limits deck size) | 2024-10-13 | site updated 2026-12; list date not stated |

**Recommendation:** the Jiten anime list. It is the only anime-only list, and the only one with a
licence. The jpdb lists mix media, have no licence, and come from scraping that jpdb forbids. The
next step needs the operator's approval: download the Jiten anime CSV into
`.workbench/anime-freq/` (local, not in git), read its header (key, rank or count), and report its
size.

The WaniKani check stays local: `.workbench/wanikani-compare/gen.py` runs again against the new
list. Its page lists every common WaniKani word that is still missing, with its reason. The
reasons stay local, because they come from WaniKani data. The operator may add a word to the
overrides by their own judgement. The overrides never take WaniKani words in bulk.

### 5.11 Release

- **Schema 3** (operator, 2026-12-14). The release raises `CURRICULUM_SCHEMA_VERSION` and
  `REQUIRED_CURRICULUM_SCHEMA_VERSION` to 3. The DDL changes too (revision 3):
  - `curriculum_metadata.schema_version` (new column): the schema of this file;
  - `item_replacements (old_id, new_id, kind)` (new table): the replacement map of §5.6.
  - Reason: an old app does not have the gate A fix, and the new word list would break its review
    queue. An app reads only `s<its schema>/manifest.json` (`docs/curriculum-releases.md`), so
    old apps stay on schema 2 with today's curriculum. They can still get content fixes from
    `main`.
  - The ladder used the same path from schema 1 to 2.
  - The app update bundles the restructured curriculum as its seed and has the gate A fix, the
    catch-up rule and the notice. The web app deploys at the same time.
  - Then the operator signs and publishes the first `s3` release.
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
  backlog count) reads only the rows of items that the installed curriculum has. The query joins
  the attached curriculum `items` table. The rows stay in `user.db` (§5.6). The gate passes when
  these tests pass:
  1. **Retired rows:** 150 due rows of retired ids and 10 live due rows: the session serves the
     10, Home shows 10, and the lesson allowance is not cut.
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
     run changes nothing; two devices that run the step produce the same row content.
  6. **New learner** (revision 3): a first install with the schema-3 seed gets no notice, no
     catch-up and no migration step, and level 1 lessons start as normal.
  7. **Schema-2 installs with an equal or higher version** (revision 3): a device that holds a
     schema-2 curriculum (bundled or OTA) whose version is equal to or higher than the schema-3
     seed's version opens the new app → the app installs the seed, shows the notice once, runs the
     migration step, and later accepts an `s3` release with a higher version. It never requests
     an `s2` manifest. A downloaded file with the wrong `schema_version` is rejected.
  8. **Catch-up rule** (revision 3): with 1,700 catch-up words and an active level with ready
     kanji, catch-up items take at most `CATCH_UP_LESSON_SHARE` of the lesson; the kanji slots
     stay; the active level's test-passage words come first in the catch-up share; with nothing
     ready in the active level, catch-up fills the lesson. "Mark all as Known" on 300 items writes
     300 `known` rows in one transaction, and they leave the lesson pool.
  9. A backup export and restore, and a sync, of the upgrade fixture work with no error.
- **Gate B: link integrity** (mandatory). The build fails when any of these is not zero:
  - word spans, `vocabulary_slugs` and grammar links in passages, grammar examples and word
    examples that point to a missing or retired item (word spans fail today with "Unresolved";
    the build adds the same check for the other links);
  - grammar sentences in levels 1–20 that use a word above their point's level;
  - passages whose level is below one of their words or grammar points;
  - kept words whose displayed spelling has a kanji that their old spelling did not have
    (revision 3: such a word would leave the learner's reviews);
  - beginner-layer sentences that do not pass (§5.2), and N5–N2 words that are missing with no
    exception (§5.1).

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
`LEVEL_SIZES=ramp gen.py`, `LEVEL_SIZES=rampB gen.py`, `gen.py`, then `node sim.mjs`, then
`gen.py` again (with `curriculum/_build/.venv/bin/python`). The scripts build `preview.html`. They
use test code that follows this design:

- the strict JLPT matching and the merged list (§5.1);
- the beginner layer, its sentences (`objective_sentences.py`), and hard and soft pins (§5.2, §5.4);
- the displayed spelling, the grammar-form rules and the merge review (§5.1, §5.6);
- the ladder's own kanji pick, with deadlines (§5.4);
- the radical rule (§5.5).

The page shows:

- totals and JLPT timing;
- items per level (now, preview, WaniKani);
- a level browser with radical / kanji / vocabulary filters and new / moved / same-level marks;
- the retired items and the non-Jōyō kanji that come in;
- the design checks: the beginner layer and its sentences, strict JLPT coverage, the N5–N2
  exceptions and the unmatched rows, migration per learner level, the merges, content links,
  content-word exposure, the workload simulation and the level sizes at equal study days.

Other scripts:

- `count_subs.py` counts the subtitle text.
- `count_tatoeba.py` tokenizes the Tatoeba sentences.
- `sim.mjs` runs the workload simulation with the app's FSRS library and settings.

Key numbers (test numbers, not the real build):

- About 664 radicals, 2,050 kanji and 8,994 words, plus 12 of today's words that stay apart from
  a merge (§5.6). Retired: about 4,890 words (most from levels 21–60), 179 radicals and 53 kanji.
- 90% of **all** the JLPT words of a list are taught by level: N5 20, N4 25, N3 40, N2 43; N1
  never (80% coverage). Today never reaches 90% of any list: it has 593 of 704 N5 words (84%) and
  733 of 1,681 N2 words (44%). Revision 2 printed "now 22" for N5, because it counted only the
  words that the app has.
- Words per level: 45, 70, 90, then 150 in most of levels 4–47, and 150–170 after that.
- Today's level 1–20 kanji: 124 stay at the same level, 231 move earlier, 218 move later but stay
  in levels 1–20, and 7 move past level 20 or retire.

The **content project** starts only after the operator has reviewed this preview, or its Studio
version after the real build.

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
hard pin at its level (0 soft pins missed) and the 8,994-word total. Simulated learner
(`sim.mjs`):

- The learner does every due review each morning, then the day's lessons.
- The recall chance is the FSRS retrievability (retention 0.9, a 10-minute first step, as in the
  app).
- The lesson rules are the app's (kanji wait for their radicals at Guru, words for their kanji;
  type mix 3 : 1.5 : 1).
- Level-up comes at 90% of the level's kanji at Guru, and the level test passes at once.

Results at Steady (21 lessons a day):

| Levels | Day at L10 | L20 | L30 | L60 | Days per level, 4–10 / 11–20 / 21–60 | Reviews a day: month 1 / months 2–3 / 4–6 / 7–12 | Words learned by day 365 |
| --- | ---: | ---: | ---: | ---: | --- | --- | ---: |
| Today | 42 | 96 | 194 | 585 | 5 / 5 / 13 | 36 / 68 / 93 / 127 | 5,592 |
| Approved: 150–170 from level 4 | 72 | 165 | 260 | 545 | 9 / 9 / 9 | 36 / 70 / 94 / 127 | 5,784 |
| Smoother ramp: 100, 110, 120, 130, 140 in levels 4–8 | 65 | 157 | 253 | 555 | 8 / 9 / 10 | 36 / 70 / 94 / 122 | 5,574 |
| **Ramp B: 115, 125, 135, 145 in levels 4–7** | 69 | 161 | 256 | 545 | 9 / 9 / 10 | 36 / 69 / 94 / 127 | 5,766 |

**Equal study days** (Steady; exposure = Tatoeba content-word exposure of the words started by
that day, §5.10):

| Day | Approved: level · words · exposure | Ramp B: level · words · exposure | Today: level · words · exposure |
| ---: | --- | --- | --- |
| 30 | 5 · 389 · 39.7% | 5 · 379 · 40.4% | 7 · 255 · 34.1% |
| 60 | 8 · 864 · 56.0% | 9 · 850 · 57.2% | 13 · 565 · 48.7% |
| 90 | 11 · 1,354 · 65.4% | 12 · 1,332 · 65.9% | 19 · 917 · 56.8% |
| 180 | 21 · 2,812 · 77.0% | 22 · 2,793 · 77.3% | 28 · 2,310 · 66.3% |
| 365 | 41 · 5,784 · 88.8% | 41 · 5,766 · 88.8% | 43 · 5,496 · 72.9% |

The share of all N5 words started is the same in both (about 58–60% by day 60, 93% by day 180,
100% by day 365). Reviews a day are the same at every day.

What this shows:

- **The review workload is the same in all options.** The daily lesson setting sets the workload,
  not the level size. The 95th-percentile day in year 1 is about 145–148 reviews at Steady.
- Level size changes **how often a learner levels up**, not how much they learn by a day. At
  equal study days, ramp B is one level ahead from day 60 to day 180, and its exposure is 0.3–1.2
  points higher up to day 180. Both are the same at day 365.
- Today's list levels up faster, but it teaches fewer words and much less exposure at every day.

**Recommendation: ramp B** (revision 3). It gives one more level-up in the first two months and
slightly more exposure, at no cost in workload or coverage, and it keeps every pin. The operator
confirms it (decision 13). The sizes are one setting (`LEVEL_SIZES`), so the approved flat sizes
stay one line away.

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
   ramps. Decision 13 may replace levels 4–7 with ramp B.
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
13. (pending, operator) Level sizes: ramp B (recommended, §6.2) or the flat sizes of decision 3.
    The plan uses ramp B unless the operator says otherwise.
14. (pending, operator) Anime source: download the Jiten anime list (recommended, §5.10)?
15. (pending, operator) The 29 N5–N2 exceptions (§5.1) and the 20 unmatched rows: one decision
    each. The build fails until each has one.

## 9. Left to the builder

- File names and formats for the new word list, the beginner layer, the overrides and the marks.
- How multi-token words are counted in the subtitles.
- The exact share per level, inside the coverage target (§5.1).
- The exact kanji total inside 2,000–2,100, and the frequency cut for non-Jōyō kanji.
- Names for the new radical parts.
- Studio column and filter layout.
- How the lesson planner applies the catch-up share (§5.6), as long as gate A tests 2 and 8 pass.
- The file format of the beginner layer and its sentences, and of the exception list.

## 10. Not checked yet

- The anime check: no source is chosen yet (§5.10). The Jiten list's key (dictionary form and
  reading?) and its values (rank or count) are not stated on its pages.
- The OPUS v2024 Japanese text beyond the test count (3.1 M lines, 9.5 M content words): duplicate
  subtitles of one film are counted as they are.
- The 92 "wrong part" kanji: how many are real errors, and how many use only another name.
- The beginner layer's objective levels, word choice and sentences are a draft. The operator
  reviews them.
- The preview maps a token to JMdict without its part of speech (§5.1). The real build adds it;
  some frequency ranks will move.
- The merge review decides "same meaning" from today's English meanings and the JMdict senses. One
  pair is doubtful (是非 / ぜひ merged). The operator checks the merge table in Studio.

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

Other fixes found while doing the amendments:

- The new notice cannot reuse `level_change_notice` (a learner who saw it has `seen`); it gets a
  device-only `word_list_notice`, and new installs get no notice (§5.9).
- Today's words were matched to JMdict by spelling and reading alone, so some merges joined
  different words (おす / 押す, わた / 海) (§5.1).
- The subtitle counts need the part of speech (そう) (§5.1).
- The "now" JLPT timing in revision 2 counted only the words that the app has; today never reaches
  90% of any list (§5.12).

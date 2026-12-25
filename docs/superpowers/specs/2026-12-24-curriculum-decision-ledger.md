# Curriculum decision ledger — the final skeleton (24 December 2026)

Every decision that was made without the operator, after the N4 review, with its reason. **AI review (Claude) made all of them. No human read the rows, and no native speaker.** The operator approved this way of work: routine dictionary and
wording decisions are made with judgment, and only a doubtful decision with an effect on the learner goes to the operator.

**The rows are in [`2026-12-24-curriculum-decision-ledger.tsv`](2026-12-24-curriculum-decision-ledger.tsv)** (4,483 rows: batch, item, level, card before, card now,
answers that are also right, answers that are wrong, reason). This file holds the rules and the decisions about the design. The design is in
`2026-12-12-curriculum-word-list-restructure-design.md`, §31–§37.

| Batch | Rows |
|---|---|
| N3 and N2 exceptions | 185 |
| Cards and answers of the audit | 2,949 |
| Everyday words that films seldom use (added, with a place) | 318 |
| N1 rows read by AI review | 187 |
| JLPT rows compared again with the card | 65 |
| Register labels | 54 |
| Spellings and readings, places, word types | 38 |
| Words that leave, duplicates, grammar patterns, corrected matches, words that come in | 46 |
| Kanji cards | 595 |
| Answers against the app, 25 December (words) | 12 |
| Answers against the app, 25 December (grammar points) | 16 |
| Radical name 礻, by the operator | 1 |
| Cards of levels 1–3, by the operator | 16 |

## The rules

1. The card shows the one to three meanings that a person meets most in modern Japanese. It has no dictionary notation, and a bracket only when it tells senses apart.
2. Each other right answer goes to `also_accepted`. An answer that an earlier card accepted stays right, unless it is misleading. Then it goes to `not_accepted`.
3. American spelling is on the card. British spelling is accepted.
4. The app compares a typed answer with each stored text as a whole. So each stored text holds one answer.
5. A transitive verb and its intransitive partner have cards that show the difference (進む "to advance", 進める "to move (something) forward").
6. A word is in kana when its kanji is outside the 2,050, or when modern Japanese writes it in kana.
7. A JLPT row counts only when the card teaches its sense. A wrong dictionary match is corrected, also when the count goes down.
8. A grammar pattern is not a word.
9. Levels 1–3 are approved by the operator. Their cards do not change. Only more right answers were added.

## Decisions about the design

| Decision | Reason |
|---|---|
| 16 N2 words and 7 N3 words are in kana | their kanji are outside the 2,050, and the kana spelling is natural |
| 縒り and 艘 stay out | rare today, and not natural in kana |
| Six JLPT rows do not count (上 じょう, 上 かみ, いずれ, 加味, 得る うる, 判) | the card teaches another sense, which is more useful |
| 106 everyday words come in (いらっしゃいませ, 韓国, 豆腐, 返品する …), each with a place | film subtitles seldom use the words of shops, food and daily life |
| No word left to make room for them | the operator allows a modest growth: 8,997 → 9,133 |
| 21 fragments and 15 second forms leave; 60 merged words keep the progress of the learner (`replacements.json`) | 刑務, 馳走 and し続ける are pieces of words; 信ずる is the old form of 信じる |
| 18 more kana words are in a prompt group with a kanji word that has the same sound (よる, なる, つける, かける, さす …) | the prompt in kana can mean both; the cue project must tell them apart |
| やめる / 辞める, かく / 書く, いる / 要る, かえる / 帰る and つく / 着く are not in a group | one of the two is in levels 1–3, and such a group needs a cue that the operator has read. They are task 5 of the [content plan](../plans/2026-12-25-content-generation.md) |
| 意味 and 椅子 are not pinned by the beginner layer | a kanji slot of level 9 became free, and the layer moved 傘 and 耳. Now each approved word of the layer keeps its level; 花 comes one level earlier, and 鍵 is new at level 10 |
| The kanji 来 後 上 変 are pinned to levels 2–3, 韓 to level 21 | the added words changed their order; the approved levels 1–3 must not change |
| 112 radicals with few kanji stay | the approved rule: a radical that is also a kanji of the course stays |

## Radicals

30 radicals have a new name. The name before was a rare word, a dictionary note, or almost the name of another radical.

| Radical | Before | Now | | Radical | Before | Now |
|---|---|---|---|---|---|---|
| 广 | cliff / shelter | shelter | | 丞 | help | rescue |
| 斗 | dipper / measure | dipper | | 尞 | fuel used for sacrifices | bonfire |
| 㓁 | a net | canopy | | 乃 | from | staircase |
| 尃 | to state to | announcement | | 禹 | emperor Yu | caged insect |
| 支 | branch | support | | 倉 | godown | warehouse |
| 疋 | head | heel | | 耒 | come | plow |
| 申 | have the honor to | say humbly | | 之 | of | zigzag |
| 甫 | for the first time | debut | | 氐 | name of an ancient tribe | foundation |
| 辟 | punishment | banishment | | 戍 | protection | sentry |
| 召 | seduce | summon | | 参 | nonplussed | participate |
| 莫 | must not | sunset | | 戊 | 5th calendar sign | hatchet |
| 蒦 | to measure | grab | | 卂 | to fly rapidly | swoop |
| 必 | invariably | certain | | 亶 | truly | granary |
| 壬 | 9th calendar sign | carrying pole | | 豸 | snake | badger |
| 𢦏 | to cut | chop | | 丘 | hill | hilltop |

26 kanji have corrected parts. AI review drew each one and compared it with the kanji (`shape_reviewed.json`).

| Kanji | Before | Now | | Kanji | Before | Now |
|---|---|---|---|---|---|---|
| 感 | 戍 口 心 | 戌 口 心 | | 舗 | 人 吉 甫 | 舎 甫 |
| 減 | 氵 戍 口 | 氵 戌 口 | | 挿 | 扌 千 十 日 | 扌 千 日 |
| 威 | 戍 女 | 戌 女 | | 互 | 二 彑 | 一 彑 |
| 笑 | 竹 丿 大 | 竹 夭 | | 蒸 | 艹 丞 一 灬 | 艹 丞 灬 |
| 妖 | 女 丿 大 | 女 夭 | | 声 | 士 尸 丿 | 士 尸 丨 |
| 茂 | 艹 丿 戈 | 艹 戊 | | 眉 | 尸 丿 目 | 尸 丨 目 |
| 抑 | 扌 丿 乚 卩 | 扌 卬 | | 繊 | 糸 土 业 戈 | 糸 𢦏 业 |
| 収 | 丨 乚 又 | 丩 又 | | 亀 | 𠂊 电 | 𠂊 日 电 |
| 拳 | 丷 二 人 手 | 𠔉 手 | | 縄, 蝿 | 糸 电, 虫 电 | 糸 日 电, 虫 日 电 |
| 勝 | 月 劵 | 月 𠔉 力 | | 壺 | 士 亞 | 士 冖 亞 |
| 騰 | 月 駦 | 月 𠔉 馬 | | 確, 鶴 | 宀 | 冖 |
| 師 | 師 | 𠂤 一 巾 | | 候 | 候 | 侯 丨 |

劵, 駦, 師 and 候 are no radicals now. 秋 is one again, for 愁 (郷愁).

## Proposals for the operator

- **Cards in levels 1–3.** Decided by the operator on 25 December 2026 (decision 90): the seven word cards and the nine kanji cards of
  [`2026-12-25-beginner-card-proposals.md`](2026-12-25-beginner-card-proposals.md) are in the build.
- **礻 “cult”.** Decided by the operator on 25 December 2026: the name is now “offering table” (design §37.2).

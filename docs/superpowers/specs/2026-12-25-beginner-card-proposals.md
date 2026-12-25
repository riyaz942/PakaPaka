# Cards of levels 1–3: the 16 changes

Status: **approved by the operator for the content phase, and in the build** (25 December 2026). The release approval is still open.
The six steps under “After the approval” are done.

**Correction after the approval.** The proposal said that only the story of 曜 needs a new text. A check of each story against the new first
meaning found more. These are `flagged_for_rewrite` now:

- the kanji 私 (the story leads only to “private”), 君 (only to “mister”) and 曜 (“weekday”);
- the words 私 (it says that the “private” kanji and “I / me” are the same) and 君 (it names the kanji “mister”);
- the seven days of the week, 月曜日 to 日曜日: each story calls 曜 “weekday”, which is a rejected answer now.

The stories of 違, 会, 彼, 変, 帰, 僕 and ズボン lead to the first meaning of the new card, so they stay.

Seven words and nine kanji. The 205 words, their levels, order, ids, spellings and senses do not change. AI review (Claude) wrote the proposals;
no native speaker has read them. The app takes each part of a card between “/” as an answer, so the last column lists only the *other* right answers.

| Level | Item | Card now | Also right now | Proposed card | Also right then | Wrong then | Reason | Effect on the text |
|---|---|---|---|---|---|---|---|---|
| 2 | 違う (ちがう), word | to differ (from) | to be different; to be distinct; to be wrong; to be incorrect; to be mistaken | **to be different / to be wrong** | to differ; to differ from; to be distinct; to be incorrect; to be mistaken | — | “To differ (from)” is a dictionary phrase. In daily speech the word means “that is different” and “that is wrong” (違います). | no story yet |
| 3 | さあ, word | come (on) | come now; come along; come on; well now; now; well; here we go; all right | **come on / well now** | come now; come along; now; well; here we go; all right | come | “Come (on)” looks like the verb 来る. The word is a call to start (“come on”) or a pause (“well now”). “Come” alone is wrong, so it is rejected. | no story yet |
| 3 | ころ, word | (approximate) time | around; about; the time when; approximate time | **around (a time) / about** | the time when; approximate time | time | “(Approximate) time” does not tell how to use the word: 三時ころ is “around three”. “Time” alone is 時, so it is rejected. | no story yet |
| 3 | そば, word | (place) near by | beside; vicinity; place near by | **near / beside** | nearby; near by; place near by; next to; close to; vicinity | — | “(Place) near by” is a dictionary note. ドアのそば is “near the door” or “beside the door”. | no story yet; the cue ドアの【そば】 passes its check with the new card |
| 3 | タバコ, word | tobacco | cigarette; cigar; cigarettes | **cigarette / tobacco** | cigarettes; cigar | — | A learner meets the word as “cigarette” (タバコを吸う). “Tobacco” stays on the card. | no story yet |
| 3 | ズボン, word | trousers | pants | **trousers / pants** | — | — | “Pants” is the American word and is right now, but the card does not show it. | the reviewed story lands on “trousers”: it stays |
| 3 | 着物 (きもの), word | kimono / Japanese traditional clothing (esp. full-length) | traditional Japanese clothing; Japanese clothes | **kimono** | traditional Japanese clothing; Japanese traditional clothing; Japanese clothes | — | The card is long and has a dictionary note. “Kimono” is the English word. | no story yet |
| 1 | 私, kanji | private | I; me | **I / private** | me | — | The first word with this kanji is 私 “I / me” (level 1). “Private” comes with words of later levels (私立). | the story lands on “private”: it needs a new one (see the correction above) |
| 2 | 違, kanji | differ | different; wrong; mistaken | **differ / wrong** | different; mistaken | — | 違う and 間違える are “differ” and “wrong”. The card shows only the first. | the reviewed story lands on “differ”: it stays |
| 3 | 会, kanji | meet | meeting; association; party; gathering | **meet / meeting** | association; party; gathering | — | 会 (level 3), 会社 and 会話 use “meeting”, not “meet”. | the reviewed story lands on “meet”: it stays |
| 3 | 君, kanji | mister | you; ruler; Mr.; lord | **you / mister** | Mr.; ruler; lord | — | The word 君 (きみ, level 3) is “you”. “Mister” is only the suffix くん. | the story lands on “mister”: it needs a new one (see the correction above) |
| 3 | 彼, kanji | he | that; boyfriend; him | **he / boyfriend** | him; that | the | The word 彼 is “he” and also “boyfriend”; its word card shows both. | the reviewed story lands on “he”: it stays |
| 3 | 変, kanji | change | strange; odd; unusual | **change / strange** | odd; unusual | — | 変 (level 3) and 変な are “strange”. The kanji card shows only “change”. | the reviewed story lands on “change”: it stays |
| 3 | 帰, kanji | return | return home; go home; go back | **return / go home** | return home; go back | — | 帰る is “go home”. “Return” alone is also 返 and 戻. | the reviewed story lands on “return”: it stays |
| 3 | 僕, kanji | me | servant; manservant; I | **I / me (male)** | servant; manservant | — | 僕 is the “I” of a male speaker. “Me” alone does not show the difference from 私. | the reviewed story lands on “me”: it stays |
| 3 | 曜, kanji | weekday | day of the week | **day of the week** | — | weekday | In English a weekday is Monday to Friday, but 日曜日 and 土曜日 also have this kanji. So “weekday” is wrong, and it becomes a rejected answer. | **the story says “weekday”: it needs a new one**, and also the seven words with 曜日 |

## What was tested

All 16 changes were built in a throw-away copy of the curriculum (a test approval was in that copy only; the copy is deleted):

- The 205 words are equal but for the card text of the seven words. The ladder and the id registry are equal.
- Only the card and the answers of these 16 items change. No radical, no other kanji, no other word and no grammar point changes.
- The app's own evaluator (`scripts/meaning-answers.test.ts`) takes each answer in the table and does not take “weekday”, “come” or “time”.
- **The build stops without your approval.** `ladder.py` names each changed word card, because the content approval covers the exact card texts.

## After the approval (done)

The approval was for all 16 changes. Kanji cards are not in the approval hash; word cards are.

1. In `curriculum/_build/word_list_overrides.json`, set these entries. Remove an entry of the same word that is there now.

```json
"cards": {"違う(ちがう)": "to be different / to be wrong", "さあ(さあ)": "come on / well now", "ころ(ころ)": "around (a time) / about", "そば(そば)": "near / beside", "タバコ(タバコ)": "cigarette / tobacco", "ズボン(ズボン)": "trousers / pants", "着物(きもの)": "kimono"}
"also_accepted": {"違う(ちがう)": ["to differ", "to differ from", "to be distinct", "to be incorrect", "to be mistaken"], "さあ(さあ)": ["come now", "come along", "now", "well", "here we go", "all right"], "ころ(ころ)": ["the time when", "approximate time"], "そば(そば)": ["nearby", "near by", "place near by", "next to", "close to", "vicinity"], "タバコ(タバコ)": ["cigarettes", "cigar"], "着物(きもの)": ["traditional Japanese clothing", "Japanese traditional clothing", "Japanese clothes"]}
"not_accepted": {"さあ(さあ)": ["come"], "ころ(ころ)": ["time"]}
```

2. In `curriculum/_build/kanji_cards.json`, replace these rows (私 is new):

```json
"私": {"meaning": "I / private", "also": ["me"], "why": "The first word with this kanji is 私 “I / me” (level 1). “Private” comes with words of later levels (私立)."},
"違": {"meaning": "differ / wrong", "also": ["different", "mistaken"], "why": "違う and 間違える are “differ” and “wrong”. The card shows only the first."},
"会": {"meaning": "meet / meeting", "also": ["association", "party", "gathering"], "why": "会 (level 3), 会社 and 会話 use “meeting”, not “meet”."},
"君": {"meaning": "you / mister", "also": ["Mr.", "ruler", "lord"], "why": "The word 君 (きみ, level 3) is “you”. “Mister” is only the suffix くん."},
"彼": {"meaning": "he / boyfriend", "also": ["him", "that"], "not": ["the"], "why": "The word 彼 is “he” and also “boyfriend”; its word card shows both."},
"変": {"meaning": "change / strange", "also": ["odd", "unusual"], "why": "変 (level 3) and 変な are “strange”. The kanji card shows only “change”."},
"帰": {"meaning": "return / go home", "also": ["return home", "go back"], "why": "帰る is “go home”. “Return” alone is also 返 and 戻."},
"僕": {"meaning": "I / me (male)", "also": ["servant", "manservant"], "why": "僕 is the “I” of a male speaker. “Me” alone does not show the difference from 私."},
"曜": {"meaning": "day of the week", "also": [], "not": ["weekday"], "why": "In English a weekday is Monday to Friday, but 日曜日 and 土曜日 also have this kanji. So “weekday” is wrong, and it becomes a rejected answer."},
```

3. Record the approval of the operator, from `curriculum/_build`:

```bash
.venv/bin/python wordlist/build.py
.venv/bin/python -m wordlist.final_checks --propose
```

   With all seven word cards, `items_sha256` in `beginner_manifest.json` is then
   `0d1dad513ba64fb15415a0b6bc4df48339b6110941e3888019e64572b3602d64`. In `approvals.content`, write that hash, the date, the old hash in
   `replaces`, and the seven cards in `changes` (the same form as the two entries of 24 December). `approvals.release` stays `null`.
4. In `curriculum/kanji/mnemonics.json`, set `review_status` of `weekday` (曜) to `flagged_for_rewrite`. The machine does not find this one,
   because “weekday” holds the word “day”.
5. In `scripts/meaning-answers.test.ts`, make `WAITS_FOR_APPROVAL` an empty list.
6. Run `./chain.sh`, `./tests.sh` and `npm test`.

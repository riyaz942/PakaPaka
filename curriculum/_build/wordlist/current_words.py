# curriculum/_build/wordlist/current_words.py
# -*- coding: utf-8 -*-
"""Today's words: the dictionary entry of each one, its spelling, and the pairs that share one entry (spec §5.6)."""
import json
import re
from pathlib import Path
from typing import NamedTuple

from wordlist.index import kanji_of

BUILD = Path(__file__).resolve().parents[1]
STOP = set("to a an the of be in on for with at by or one s etc something someone thing do does get".split())
KATA2HIRA = str.maketrans({chr(c): chr(c - 0x60) for c in range(0x30A1, 0x30F7)})
# (spelling, second reading) of an item that accepts two everyday readings: 四 よん and し
SECOND_READINGS = {(x["form"], r) for x in json.loads((BUILD / "multi_reading.json").read_text(encoding="utf-8")) for r in x["readings"][1:]}


class CurrentWord(NamedTuple):
    slug: str
    form: str
    reading: str
    meaning: str
    level: int
    sort_order: int
    accepted: tuple = ()  # more right answers


class MergePair(NamedTuple):
    kept: str   # the slug that a learner meets first
    other: str
    kind: str   # 'merge', or what a merge would lose: 'reading', 'kanji' or 'meaning'


def load_current(baseline) -> list:
    """Today's words in teaching order. They come from the baseline, because the build overwrites the working files."""
    words = [CurrentWord(i["slug"], i["form"], i["reading"], i["meaning"], i["level"], i["sort_order"], tuple(i["accepted"]))
             for i in baseline.items if i["kind"] == "vocabulary"]
    return sorted(words, key=lambda w: (w.level, w.sort_order))


def _words(text):
    return {w for w in re.findall(r"[a-z]+", text.lower()) if w not in STOP and len(w) > 1}


def _stems(text):
    return {w.rstrip("s") for w in _words(text)}


def match_current(words, index, jlpt_words, use) -> dict:
    """slug -> entry, for each word with an entry: the spelling and reading, then the entry whose glosses share most words
    with today's meaning (おす "male" is 雄, not 押す). 電話する is 電話 only because it has no entry of its own."""
    out = {}
    for w in words:
        found = index.by_key(w.form, w.reading) + index.by_key(w.form, w.form)
        if not found and w.form.endswith("する") and w.reading.endswith("する"):
            found = index.by_key(w.form[:-2], w.reading[:-2])
        want = _words(w.meaning)
        rank = lambda s: (len(want & _words(" ".join(g for gs in index.glosses(s) for g in gs))),  # noqa: E731
                          s in jlpt_words, use.get(s, 0), index.is_common(s), -s)
        if found:
            out[w.slug] = max({e["seq"] for e in found}, key=rank)
    return out


def display_form(word, entry, kanji_set) -> str:
    """The spelling on the card. A kept word keeps the spelling that its content was written for (要る waits for 要)."""
    return word.form if word and all(k in kanji_set for k in kanji_of(word.form)) else entry["form"]


def _same_sense(a, b, senses):
    """The two meanings share a word, or both fit the same dictionary sense best (出来る / できる)."""
    wa, wb = _stems(a.meaning), _stems(b.meaning)
    if wa & wb:
        return True
    words = [_stems(" ".join(gs)) for gs in senses]
    best_a, best_b = (max(range(len(words)), key=lambda i: len(w & words[i])) for w in (wa, wb))
    if not (wa & words[best_a] and wb & words[best_b]):
        return True  # a meaning that fits no sense cannot decide (是非 / ぜひ)
    return best_a == best_b


def merge_kind(a, b, seq, index) -> str:
    """'merge', or the difference that one item would lose."""
    ra, rb = (w.reading.translate(KATA2HIRA).removesuffix("する") for w in (a, b))
    if a.form == b.form and (a.form, ra) in SECOND_READINGS:
        return "merge"
    if ra != rb:
        return "reading"  # 十 とお / じゅう
    ka, kb = set(kanji_of(a.form)), set(kanji_of(b.form))
    if ka and kb and not (ka <= kb or kb <= ka):
        return "kanji"    # 速い / 早い
    if a.form != b.form and a.form.removesuffix("する") == b.form.removesuffix("する"):
        return "merge"    # 電話 / 電話する
    return "merge" if _same_sense(a, b, index.glosses(seq)) else "meaning"  # 本 "book" / 本 "counter"


def review_merges(words, matches, index) -> list:
    """Each later word of an entry against the first one. `words` are in teaching order."""
    first, pairs = {}, []
    for w in words:
        seq = matches.get(w.slug)
        if seq is None:
            continue
        kept = first.setdefault(seq, w)
        if kept is not w:
            pairs.append(MergePair(kept.slug, w.slug, merge_kind(w, kept, seq, index)))
    return pairs

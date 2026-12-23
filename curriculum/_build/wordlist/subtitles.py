# curriculum/_build/wordlist/subtitles.py
# -*- coding: utf-8 -*-
"""How often each dictionary entry occurs in the subtitles (import/count_subtitles.py)."""
import json
from collections import Counter
from pathlib import Path

from wordlist.index import HAS_KANJI

COUNTS = Path(__file__).resolve().parents[1] / "data/subtitle_counts.json"


def token_entry(form, reading, lemma, index):
    """The entry of a counted token. A run of tokens has no lemma, and the reading of its parts is often wrong
    (気に入る is read きにはいる), so its spelling alone also finds it."""
    if not lemma:
        return index.best(form, reading) or index.by_form(form)
    keys = [(form, reading), (lemma, reading)]
    if HAS_KANJI.search(lemma):
        if not HAS_KANJI.search(form):
            keys.reverse()  # a kana token means the word that its lemma names: すごい is 凄い
    else:
        keys.append((form, form))
    return next((s for k in keys if (s := index.best(*k)) is not None), None)


def load_use(index, path=COUNTS) -> Counter:
    """entry -> number of uses, over all parts of speech. Of two entries with equal counts, the one whose word the subtitles
    use first comes first."""
    words, use = Counter(), Counter()
    for form, reading, lemma, _, n in json.loads(Path(path).read_text(encoding="utf-8")):
        words[(form, reading, lemma)] += n
    for word, n in words.most_common():
        seq = token_entry(*word, index)
        if seq:
            use[seq] += n
    return use

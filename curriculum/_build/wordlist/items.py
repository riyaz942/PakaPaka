# curriculum/_build/wordlist/items.py
# -*- coding: utf-8 -*-
"""Every item that the word list can hold, under one key: today's slug, or 'seq:<n>' for a word that is new.

Two of today's items can share one dictionary entry (本 "book" and 本 "counter"), so nothing is keyed by entry alone."""
import re
from typing import NamedTuple

from wordlist.current_words import CurrentWord, display_form, merge_kind
from wordlist.index import kanji_of


class Apart(NamedTuple):
    """An item that shares its entry with an earlier item, but teaches something of its own."""
    word: CurrentWord
    first: CurrentWord
    kind: str
    seq: int


class Items:
    def __init__(self, words, matches, index, kanji_set, in_kana=(), spellings=None):
        """words: today's words in teaching order; matches: slug -> entry; kanji_set: the kanji that a word may use;
        in_kana: entries that the operator teaches in kana; spellings: entry -> (spelling, reading) that a person chose."""
        self.index, self.kanji_set, self.matches, self.in_kana = index, kanji_set, matches, set(in_kana)
        self.spellings = spellings or {}
        self._new, self._new_seq = {}, {}  # entry -> the slug of a new word, and back
        self.first, self.apart = {}, {}  # entry -> today's first word; slug -> Apart
        self._spelling = {}              # (form, reading) or form -> key: the word that a beginner knows
        words = [w for w in words if w.slug in matches]
        for w in words:
            first = self.first.setdefault(matches[w.slug], w)
            for name in ((w.form, w.reading), w.form):
                self._spelling.setdefault(name, first.slug)
        for w in words:
            seq = matches[w.slug]
            first = self.first[seq]
            kind = merge_kind(w, first, seq, index) if w is not first else "merge"
            if kind == "merge" or any(k not in kanji_set for k in kanji_of(w.form)):
                continue
            self.apart[w.slug] = Apart(w, first, kind, seq)
            if w.reading != first.reading:
                self._spelling[(w.form, w.reading)] = w.slug  # 人 にん is its own item
        self._word = {w.slug: w for w in words}

    def name_new(self, slugs):
        """slugs: entry -> the slug of its new word. From now on these words have slugs, not 'seq:<n>' keys."""
        self._new, self._new_seq = dict(slugs), {slug: seq for seq, slug in slugs.items()}

    def key(self, seq):
        """The item of an entry: today's first word for it, else the new word."""
        return self.first[seq].slug if seq in self.first else self._new.get(seq, f"seq:{seq}")

    def seq(self, key):
        return int(key[4:]) if key.startswith("seq:") else self._new_seq.get(key) or self.matches[key]

    def today(self, key):
        """Today's word, or None for a new one."""
        return self._word.get(key)

    def todays_keys(self):
        return [*(w.slug for w in self.first.values()), *self.apart]

    def form(self, key):
        word = self.today(key)
        if key in self.apart:
            return word.form
        if self.seq(key) in self.spellings:
            return self.spellings[self.seq(key)][0]
        return self.reading(key) if self.seq(key) in self.in_kana else display_form(word, self.index.entry(self.seq(key)), self.kanji_set)

    def reading(self, key):
        word = self.today(key)
        if key not in self.apart and self.seq(key) in self.spellings:
            return self.spellings[self.seq(key)][1]
        return word.reading if word else self.index.entry(self.seq(key))["reading"]

    def pos(self, key):
        return self.index.entry(self.seq(key))["pos"]

    def name(self, key):
        """'本(ほん)', as the hand-kept files write a word."""
        return f"{self.form(key)}({self.reading(key)})"

    def kanji(self, key):
        return kanji_of(self.form(key))

    def is_counter(self, key):
        meaning = self.today(key).meaning if key in self.apart else self.index.entry(self.seq(key))["meaning"]
        return bool(re.search("counter", meaning, re.I)) or any(p.startswith("counter") for p in self.pos(key))

    def known(self, form, reading=None):
        """Today's item with this spelling (and reading), or None."""
        return self._spelling.get(form if reading is None else (form, reading))

    def named(self, name):
        """'一日(いちにち)' -> the item with that spelling and reading; '水' -> the word that a beginner knows."""
        form, reading = split_name(name)
        seq = self.index.best(form, reading) if reading else self.index.by_form(form)
        return self.known(form, reading) or (self.key(seq) if seq else None)

    def shown(self, name):
        """The item that the list shows as 'ばつ(ばつ)', and not 罰, which only has this reading; or None."""
        keys = [self.known(*split_name(name)), *(self.key(e["seq"]) for e in self.index.by_key(*split_name(name)))]  # 返品する has the entry 返品
        return next((k for k in keys if k and self.name(k) == name), None)

    def find(self, form, reading, counter=False):
        """The item with this spelling and reading. With `counter`, a counter comes first: the 本 of ペンを二本 is the
        counter, not 本 "book"."""
        found = [self.known(form, reading), *(s for s, a in self.apart.items() if (a.word.form, a.word.reading) == (form, reading))]
        best = self.index.best(form, reading)
        found += [self.key(s) for s in ([best] if best else []) + [e["seq"] for e in self.index.by_key(form, reading)]]
        found = [k for k in dict.fromkeys(found) if k]
        if counter:
            found.sort(key=lambda k: not self.is_counter(k))
        return found[0] if found else None


def split_name(name):
    form, reading = re.fullmatch(r"([^()]+)(?:\(([^()]+)\))?", name).groups()
    return form, reading

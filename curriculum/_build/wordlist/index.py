# curriculum/_build/wordlist/index.py
# -*- coding: utf-8 -*-
"""JMdict by spelling, reading and entry number, as the word-list build reads it."""
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "import"))
import sources  # noqa: E402

HAS_KANJI = re.compile(r"[一-鿿㐀-䶿々]")
BAD_SPELLING = ("search-only", "rarely", "irregular", "out-dated", "outdated")
KANA_SPELLING = {"ＯＵＴ"}  # アウト is the normal spelling; the dictionary puts the letters first


def kanji_of(text):
    """The different kanji of a text, in order; the repeat mark 々 is not one."""
    return [c for c in dict.fromkeys(text) if HAS_KANJI.match(c) and c != "々"]


def _displayed(e):
    """The spelling, the reading, the first meaning and the part of speech that a card shows."""
    first = e["senses"][0] if e["senses"] else {"glosses": [], "pos": [], "misc": []}
    kana = any("usually written using kana" in m for m in first["misc"])
    good = [k["form"] for k in e["kanji"] if not any(b in " ".join(k["inf"]) for b in BAD_SPELLING)]
    reading = e["readings"][0]["form"]
    form = reading if kana or not good or good[0] in KANA_SPELLING else good[0]
    if form != reading:
        reading = next((r["form"] for r in e["readings"] if not r["restr"] or form in r["restr"]), reading)
    return {"form": form, "reading": reading, "meaning": (first["glosses"] or [""])[0], "pos": first["pos"]}


class JmdictIndex:
    def __init__(self, entries=None):
        self._entries, self._keys = {}, defaultdict(list)
        self._best, self._by_form = {}, {}
        self.headwords = set()  # what a run of tokens may form: 日本+語, お+願い+し+ます
        for e in sources.load_jmdict_entries() if entries is None else entries:
            seq = e["seq"]
            self._entries[seq] = {**e, **_displayed(e), "common": any(h["pri"] for h in e["kanji"] + e["readings"])}
            self.headwords.update(k["form"] for k in e["kanji"] if len(k["form"]) >= 2)
            if e["senses"] and any(p.startswith(("expressions", "interjection")) for p in e["senses"][0]["pos"]):
                self.headwords.update(r["form"] for r in e["readings"] if len(r["form"]) >= 3)
            for r in e["readings"]:
                for key in [(k, r["form"]) for k in r["restr"] or [k["form"] for k in e["kanji"]]] + [(r["form"], r["form"])]:
                    self._keys[key].append(seq)
                    if key not in self._best or (self.is_common(seq) and not self.is_common(self._best[key])):
                        self._best[key] = seq
        for (form, _), seq in self._best.items():
            if form not in self._by_form or (self.is_common(seq) and not self.is_common(self._by_form[form])):
                self._by_form[form] = seq

    def by_key(self, form, reading):
        """Every entry with this spelling and reading; a kana word has its reading as its spelling."""
        return [self._entries[s] for s in self._keys.get((form, reading), [])]

    def best(self, form, reading):
        """The entry number for a spelling and a reading, a common entry first; None when there is none."""
        return self._best.get((form, reading))

    def by_form(self, form):
        """The entry number for a spelling alone, a common entry first."""
        return self._by_form.get(form)

    def entry(self, seq):
        return self._entries[seq]

    word = entry  # the entry also holds the displayed form, reading, meaning and pos

    def is_common(self, seq):
        return self._entries[seq]["common"]

    def glosses(self, seq):
        """[[gloss, ...], ...], one list per sense."""
        return [s["glosses"] for s in self._entries[seq]["senses"]]

    def senses(self, seq, reading):
        """[(sense number, 'gloss; gloss')] of the senses that this reading can have; an empty reading means all."""
        return [(i, "; ".join(s["glosses"])) for i, s in enumerate(self._entries[seq]["senses"])
                if not reading or not s["stagr"] or reading in s["stagr"]]

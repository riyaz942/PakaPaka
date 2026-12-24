# curriculum/_build/wordlist/same_spelling.py
# -*- coding: utf-8 -*-
"""Words with one spelling (上 うえ and じょう): which comes first, and which answers they share (spec §5.1, decision 16).

same_spelling.json holds the reviewed spellings. A spelling that is not there gets the default: the later word comes at a
later level, and the words share no answers. `sound` names the words that a prompt in kana can also mean."""
import json
import re
from collections import defaultdict
from pathlib import Path
from typing import NamedTuple

from wordlist.current_words import KATA2HIRA

BUILD = Path(__file__).resolve().parents[1]
DEFAULT = {"placement": "later", "order": [], "shared": [], "meanings": {}}
BOUND_POS = ("suffix", "counter", "prefix")


class Group(NamedTuple):
    spelling: str
    placement: str  # 'later', 'together' (a contrast in one level) or 'open' (the operator decides)
    words: list     # items, the first one to teach first
    shared: list    # the answer types that each word accepts from the others: 'meaning', 'reading'
    names: dict     # item -> what tells it apart: its reading, or a word of its meaning when the readings are equal
    cards: dict     # item -> its card meaning, when the review gave one


def load_decisions():
    return json.loads((BUILD / "same_spelling.json").read_text(encoding="utf-8"))


def spelling_groups(keys, items, jlpt_words, decisions) -> list:
    """The order inside a group: the reviewed order; else a word that stands alone before a suffix or a counter, then the
    JLPT level, then today's level. The subtitle counts never decide: the tokenizer often picks the wrong reading."""
    by_spelling = defaultdict(list)
    for k in keys:
        by_spelling[items.form(k)].append(k)
    hira = lambda k: items.reading(k).translate(KATA2HIRA)  # noqa: E731
    in_kana = {items.form(k): k for k in keys if items.seq(k) in items.in_kana}
    for k in keys:  # あめ "candy" in kana and 雨 あめ "rain": the prompt あめ can mean both
        if (word := in_kana.get(hira(k))) and items.form(k) != items.form(word):
            by_spelling[items.form(word)].append(k)
    names = {items.name(k): k for k in sorted(keys, key=lambda k: k not in items.apart)}  # 本(ほん) is the book, not the counter
    for spelling, d in decisions.items():  # かける "to make a call": 掛ける is often in kana too
        for name in d.get("sound", []):
            if name not in names or spelling not in by_spelling:
                raise ValueError(f"same_spelling.json: {spelling} has the sound of {name}, but the list does not have both")
            by_spelling[spelling].append(names[name])

    def gloss(k):
        return items.today(k).meaning if k in items.apart else items.index.entry(items.seq(k))["meaning"]

    def everyday(k):
        bound = any(p.startswith(BOUND_POS) for p in items.pos(k)) or bool(re.search(r"\(counter\)|^counter|^-|suffix", gloss(k)))
        apart, word = k in items.apart, items.today(k)
        return (bound, 0 if apart else -jlpt_words.get(items.seq(k), 0), word.level if word else 99,
                not apart and not items.index.is_common(items.seq(k)), 0 if apart else items.seq(k))

    out = []
    for spelling, words in by_spelling.items():
        if len(words) < 2:
            continue
        d = decisions.get(spelling, DEFAULT)
        order = [r.translate(KATA2HIRA) for r in d["order"]]
        named = {k: next((r for r in order if r == hira(k) or re.search(rf"\b{r}\b", gloss(k).lower())), None) for k in words}
        words = sorted(words, key=lambda k: (order.index(named[k]) if named[k] else len(order), "sound" in d and items.form(k) != spelling, everyday(k)))
        one_reading = len({hira(k) for k in words}) < len(words)
        names = {k: named[k] or (gloss(k).split()[0].lower() if one_reading else hira(k)) for k in words}
        out.append(Group(spelling, d["placement"], words, d["shared"], names, {k: d["meanings"][n] for k, n in names.items() if n in d["meanings"]}))
    return out


def pull_pins(groups, book) -> list:
    """A pin on a later word pulls the first word to its level (人 にん at 5 needs 人 ひと by 5). -> the conflicts."""
    conflicts = []
    for g in groups:
        if g.placement == "open":
            continue
        first = g.words[0]
        for k in g.words[1:]:
            if k not in book.pins or (first in book.pins and book.pins[first].level <= book.pins[k].level):
                continue
            level = book.pins[k].level
            if first not in book.pins and book.fits(first, level):
                book.pin(first, level, "same spelling")
            else:
                conflicts.append(f"{g.spelling}: {k} is pinned at {level}, but {first} comes first and "
                                 + (f"is pinned at {book.pins[first].level}" if first in book.pins else "does not fit there"))
    return conflicts


def order_ok(placement, first_level, level, pinned) -> bool:
    if placement == "open":
        return True
    return first_level < level or (first_level == level and (placement == "together" or pinned))


def prompt_group(groups) -> dict:
    """item -> its spelling, for the words that a prompt must tell apart. Two groups with a common word (名 な, 名 めい and
    めい "niece" in kana) are one group."""
    out, shared = {}, {}
    for g in groups:
        for k in g.words:
            if shared.setdefault(k, g.shared) != g.shared:
                raise ValueError(f"{k} shares its answers in one of its groups, and not in {g.spelling}")
        joined = {out[k]: None for k in g.words if k in out}
        name = next(iter(joined), g.spelling)
        out.update({k: name for k in [*(k for k, n in out.items() if n in joined), *g.words]})
    return out


def needs_cue(group, items) -> bool:
    """False when every answer is shared, or when the words differ in nothing that a card asks."""
    one_reading = len({items.reading(k) for k in group.words}) == 1
    return not (set(group.shared) >= {"meaning", "reading"} or (one_reading and "meaning" in group.shared))

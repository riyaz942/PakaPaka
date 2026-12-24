# curriculum/_build/wordlist/build.py
# -*- coding: utf-8 -*-
"""Build the word list: the JLPT words and the most used subtitle words, with the beginner layer pinned (spec §5).

    curriculum/_build/.venv/bin/python curriculum/_build/wordlist/build.py

Writes word_list.json (the words in teaching order, before the ladder gives levels), curriculum/replacements.json and
reports/word-list-report.json. Exits 1 when a rule is broken, 2 when the source data is missing."""
import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import NamedTuple, Optional

BUILD = Path(__file__).resolve().parents[1]
sys.path[:0] = [p for p in (str(BUILD), str(BUILD / "import")) if p not in sys.path]

from wordlist import counters, n1_review, register, report  # noqa: E402
from wordlist.beginner import Layer, SentenceReader, layer_pins, load_layer, sentence_words, split_name  # noqa: E402
from wordlist.current_words import KATA2HIRA, display_form, load_current, match_current  # noqa: E402
from wordlist.grammar_forms import grammar_form  # noqa: E402
from wordlist.index import HAS_KANJI, kanji_of  # noqa: E402
from wordlist.items import Items  # noqa: E402
from wordlist.jlpt import audit, card_teaches, entry_status  # noqa: E402
from wordlist.romaji import romaji  # noqa: E402
from wordlist.same_spelling import load_decisions, prompt_group, pull_pins, spelling_groups  # noqa: E402

FREQUENCY_SIZES = [45, 70, 90] + [154] * 46 + [155] * 11  # an even spread; the ladder then smooths the real sizes
LAST_LEVEL = len(FREQUENCY_SIZES)
KANJI_SLOTS = [18, 24, 28] + [30] * 17  # new kanji per level, 1-20
EARLY_LEVELS, EARLY_SHARE = 20, 0.75    # levels 1-20: three of four places go to the JLPT words
LATE_SHARE = 0.70                       # the approved list; a higher share only when the N1 target fails
SOFT_PIN_LEVEL = 20                     # today's words of levels 1-20 stay in levels 1-20
ROUGH_LEVEL = 15
FORMAL_LEVEL = 20                       # a point before this level can teach a formal word: てください teaches ください
NOT_WORDS = ("particle", "auxiliary", "suffix", "prefix", "copula", "counter", "numeric")  # a JLPT row can still name one
CREDITED = ("verified", "equivalent")
MAX_ACCEPTED, MAX_ACCEPTED_LEN = 2, 24


class BuildError(Exception):
    pass


class Sources(NamedTuple):
    index: object
    tagger: object
    words: list        # today's words, in teaching order
    matches: dict      # slug -> entry
    grammar: list      # today's grammar points: (slug, form, level)
    found: object      # the JLPT match
    use: Counter       # entry -> uses in the subtitles
    joyo: set
    todays_kanji: set
    textbook: dict     # slug -> level (levels.json)
    taken: set         # every slug that a word has or had: the id of a slug never goes to another word


class Decisions(NamedTuple):
    """The hand-kept files."""
    layer: Layer
    overrides: dict
    subtitles: dict      # {'out': {name: reason}, 'kept': {name}}
    spelling: dict
    multi_reading: list
    equivalences: dict
    exceptions: dict     # {'words': {name: decision}, 'rows': {...}}
    n1_pins: dict        # entry -> the reviewed N1 decision


class CountWord(NamedTuple):
    number: str
    counter: str
    kind: str
    keep: bool
    why: str


class WordList(NamedTuple):
    words: list          # the rows of word_list.json
    groups: list         # same_spelling.Group
    items: Items
    layer: Layer
    jlpt_words: dict     # entry -> easiest JLPT level
    today: dict          # slug -> CurrentWord
    kanji_set: set
    replacements: dict
    credit: dict         # JLPT level -> (credited, all rows, in the list)
    exceptions: list     # the N5-N2 words and rows that the list does not teach
    missing: list        # those that jlpt_exceptions.json does not name
    audit: list          # one row for each JLPT unit (jlpt.audit)
    report: dict

    def card(self, slug):
        return next(w["meaning"] for w in self.words if w["slug"] == slug)


def merge_queues(jlpt, subtitles, *, sizes, early_share, late_share, same=lambda s: s) -> list:
    """One order from two queues. In each level a fixed share of the places goes to the JLPT queue. `same` names a word: a
    subtitle word with the name of a taken word is skipped, because the counts cannot tell the two apart."""
    queues, at, taken, order = {"j": jlpt, "s": subtitles}, {"j": 0, "s": 0}, set(), []

    def take(q):
        while at[q] < len(queues[q]) and (queues[q][at[q]] in taken or (q == "s" and ("name", same(queues[q][at[q]])) in taken)):
            at[q] += 1
        if at[q] < len(queues[q]):
            s = queues[q][at[q]]
            taken.update((s, ("name", same(s))))
            order.append(s)

    for level, size in enumerate(sizes, 1):
        share = early_share if level <= EARLY_LEVELS else late_share
        for i in range(size):
            take("j" if round((i + 1) * share) > round(i * share) else "s")
    return order


def n1_target(rows) -> int:
    """80% of the rows, never rounded down."""
    return -(-rows * 8 // 10)


def check_exceptions(missing, exceptions):
    """missing: name -> list. -> (the ones without a working decision, the pending ones)."""
    unnamed, pending = [], []
    for name, level in missing.items():
        decision = exceptions.get(name, {}).get("decision")
        if decision == "pending":
            pending.append(f"{level} {name}")
        elif decision in ("kana", "add-kanji"):
            unnamed.append(f"{level} {name}: the decision is {decision}, but the list does not teach it")
        elif decision != "leave-out":
            unnamed.append(f"{level} {name}")
    return unnamed, pending


def count_word(form, reading, *, jlpt, keep) -> Optional[CountWord]:
    """A number + counter word (七時). A regular reading is predictable, so the word leaves; the number words and the counter
    teach it. None when the word is not one."""
    parts = counters.split_count(form)
    if parts is None:
        return None
    checked = counters.check(*parts, reading)
    if not checked.ok:
        return CountWord(*parts, "not a count", True, "the reading is not the count: a word of its own")
    why = ("a word of its own" if checked.kind == "lexical" else "a JLPT word" if jlpt else keep.get(form)
           or ("a month name" if parts[1] == "月" else "an irregular reading, which the reviews practise" if checked.kind == "change" else None))
    return CountWord(*parts, checked.kind, bool(why), why or "predictable from the number words and the counter")


def replacements(merged, path) -> dict:
    """merged: retiring slug -> kept slug. The content project writes `passages`, so they stay."""
    twice = [k for k, n in Counter(merged.values()).items() if n > 1]
    if twice:
        raise BuildError(f"two retiring words give their progress to one word: {', '.join(twice)}")
    before = json.loads(Path(path).read_text(encoding="utf-8")) if Path(path).exists() else {}
    return {"items": {f"vocabulary:{a}": f"vocabulary:{b}" for a, b in sorted(merged.items())}, "passages": before.get("passages", {})}


def _kanji_set(src, exceptions) -> set:
    """The Jōyō kanji, today's kanji, the kanji that the operator adds, and a kanji that the subtitles need: two of the
    15,000 most used words have it as their only other kanji, or one of the 3,000 most used words."""
    base = src.joyo | src.todays_kanji
    today = {}
    for w in src.words:
        today.setdefault(src.matches.get(w.slug), w)
    need = {}
    for rank, (seq, _) in enumerate(src.use.most_common(15000), 1):
        out = [k for k in kanji_of(display_form(today.get(seq), src.index.entry(seq), base)) if k not in base]
        if len(out) == 1:
            need.setdefault(out[0], []).append(rank)
    added = {k for name, d in exceptions.items() if d.get("decision") == "add-kanji" for k in kanji_of(name)}
    return base | added | {k for k, ranks in need.items() if len(ranks) >= 2 or ranks[0] <= 3000}


def _new_slugs(seqs, index, known, taken) -> dict:
    """entry -> 'v-<romaji>'. A slug is an identity, so an entry that has one in the last list keeps it."""
    taken, slugs = set(taken) | set(known.values()), {}
    for seq in seqs:
        slug = known.get(seq)
        if not slug:
            stem = slug = f"v-{romaji(index.entry(seq)['reading'])}"
            if stem == "v-":
                raise BuildError(f"no romaji for {index.entry(seq)['reading']}")
            n = 1
            while slug in taken:
                n += 1
                slug = f"{stem}-{n}"
        taken.add(slug)
        slugs[seq] = slug
    return slugs


class _Rules:
    """Which entries can be a word of the list, and why the others leave."""

    def __init__(self, src, dec, items):
        self.src, self.dec, self.items = src, dec, items
        self.jlpt = src.found.words
        self.out = {name: why for why, names in dec.subtitles["out"].items() for name in names}

    def count(self, key):
        return count_word(self.items.form(key), self.items.reading(key), jlpt=self.items.seq(key) in self.jlpt, keep=self.dec.overrides["keep_counts"])

    def left_out(self, key):
        name, seq = self.items.name(key), self.items.seq(key)
        if seq not in self.jlpt and name in self.out:
            return self.out[name]
        if name in self.dec.overrides["remove"]:
            return self.dec.overrides["remove"][name]
        c = self.count(key)
        return c.why if c and not c.keep else None

    def is_word(self, seq):
        key, listed = self.items.key(seq), seq in self.jlpt
        if seq in self.dec.equivalences or self.left_out(key) or grammar_form(seq, self.src.index, self.src.tagger, listed=listed, named=False):
            return False
        if not listed and any(p.startswith(NOT_WORDS) for p in self.items.pos(key)):
            return False
        return all(k in self.items.kanji_set for k in self.items.kanji(key))


def _names(keys, items) -> dict:
    """'そう(そう)' -> the word of the list with that name. Items.named also knows entries that the list does not teach.
    Today's words have their slug as a second name, because two words can have one name: aru "there is", and ある "a certain"."""
    out = {k: k for k in keys if not k.startswith("seq:")}
    for k in sorted(keys, key=lambda k: k in items.apart):  # 本(ほん) is the book, not the counter
        out.setdefault(items.name(k), k)
    return out


def _check_names(dec, items, book, by_name):
    """A hand decision that names no word has no effect, and nobody sees it. So it stops the build."""
    o, forms = dec.overrides, {name.split("(")[0] for name in by_name}
    wrong = [f"{table}: {name}" for table in ("cards", "labels", "wait", "places", "spellings", "rough", "also_accepted", "not_accepted") for name in o[table] if name not in by_name]
    wrong += [f"keep_counts: {name}" for name in o["keep_counts"] if name not in forms]
    wrong += [f"remove: {name}" for name in o["remove"] if not items.index.by_key(*split_name(name))]
    wrong += [f"entries: {slug}" for slug in o["entries"] if not items.today(slug)]
    wrong += [f"wait_for_grammar: {form}" for form in dec.layer.wait_for_grammar if form not in forms]
    for slug, level in o["pin"].items():
        key = items.key(items.matches[slug]) if slug in items.matches else None
        if key not in book.pins or book.pins[key].level != level:
            wrong.append(f"pin: {slug} at level {level}")
    pinned = defaultdict(set)
    for k, p in book.pins.items():
        pinned[items.form(k)].add((items.reading(k), p.level))
    for name, level in dec.layer.exact.items():
        form, reading = split_name(name)
        if not any(lv == level and reading in (None, r) for r, lv in pinned[form]):
            wrong.append(f"exact_levels: {name} at level {level}")
    if wrong:
        raise BuildError(f"these hand decisions have no effect; correct the name or the level: {'; '.join(wrong)}")


def _check_pins(layer, reader, book, remove):
    """A word that the operator adds must get a place by its level, and no override may remove a word that is pinned."""
    late = [f"{o['id']}: {name} (by level {o['by_level']})" for o in layer.objectives for name in o["add"]
            if (key := reader.items.named(name)) not in book.pins or book.pins[key].level > o["by_level"]]
    if late:
        raise BuildError(f"beginner_layer.json has words with no free place: {', '.join(late)}. Remove another word of that level, or choose a later objective")
    if both := [name for name in remove if (key := reader.items.named(name)) in book.pins and reader.items.name(key) == name]:
        raise BuildError(f"an override removes a beginner or pinned word: {', '.join(both)}")


def _check_decisions(src, dec, items):
    """An override that takes away a beginner word, or an N5-N2 word that jlpt_exceptions.json does not name, is a mistake."""
    if unknown := [f"{o['id']}: {name}" for o in dec.layer.objectives for name in o["add"] if items.named(name) is None]:
        raise BuildError(f"beginner_layer.json has words with no dictionary entry: {', '.join(unknown)}")
    if unknown := [name for name in dec.overrides["add"] if items.shown(name) is None]:
        raise BuildError(f"word_list_overrides.json adds words with no dictionary entry: {', '.join(unknown)}")
    layer = {split for o in dec.layer.objectives for split in o["add"]} | set(dec.layer.exact)
    if bare := [name for name in dec.overrides["remove"] if "(" not in name]:
        raise BuildError(f"word_list_overrides.json removes {', '.join(bare)}: write the reading too, 魚(さかな)")
    second = {f"{x['form']}({r})" for x in dec.multi_reading for r in x["readings"][1:]}
    for name in dec.overrides["remove"]:
        key = items.named(name)
        seq = items.seq(key) if key and items.name(key) == name else None  # なんだ is also an old reading of 涙
        if name in layer or (src.found.words.get(seq, 0) >= 2 and name not in second and seq not in dec.equivalences
                             and name not in dec.exceptions["words"]):
            raise BuildError(f"{name}: an override removes a beginner or N{src.found.words.get(seq)} word")
    both = set(dec.subtitles["kept"]) & {n for names in dec.subtitles["out"].values() for n in names}
    if both:
        raise BuildError(f"subtitle_review.json keeps and removes {', '.join(sorted(both))}")


def _wait(key, items, dec, entry, pinned):
    """Why a word waits for a later level: {'level' or 'grammar', 'why'}; None when it does not wait."""
    if pinned:
        return None
    name, o = items.name(key), dec.overrides
    waits = [o["wait"][name]] if name in o["wait"] else []
    if name in o["rough"] or (key not in items.apart and register.ROUGH & set(register.labels(entry))):
        waits.append({"level": ROUGH_LEVEL, "why": "rough or slang"})
    if items.form(key) in dec.layer.wait_for_grammar:
        waits.append({"grammar": dec.layer.wait_for_grammar[items.form(key)], "why": "its grammar point teaches it"})
    return max(waits, key=lambda w: w.get("level", LAST_LEVEL)) if waits else None


def _jlpt_card(seq, found, index):
    """The card of a new word that comes for a JLPT row: the sense of the row, when the first gloss does not show it."""
    rows = [m for m in found.by_entry.get(seq, []) if m.level == found.words[seq] and m.sense is not None]
    if not rows or all(card_teaches(index.entry(seq)["meaning"], m) for m in rows):
        return None
    senses = sorted({(m.sense, m.gloss) for m in rows})
    return "; ".join(dict.fromkeys(g for _, text in senses for g in text.split("; ")[:3 if len(senses) == 1 else 2]))


def _accepted(card, seq, index):
    """More right answers of a new card: short glosses of the sense on it."""
    glosses = next((g for g in index.glosses(seq) if card.split("; ")[0] in g), [])
    return [g for g in glosses if g not in card.split("; ") and len(g) <= MAX_ACCEPTED_LEN and "(" not in g][:MAX_ACCEPTED]


def _parts(card) -> list:
    """The answers that the app reads from a card, in a form to compare: "to wake (someone) up / well, ..." -> to wake up, well."""
    parts = (re.sub(r"\s+", " ", re.sub(r"\.{3}|…", " ", part)).strip(" ,") for part in re.split("[/;]", re.sub(r"\s*\([^)]*\)", " ", card)))
    return [p for p in dict.fromkeys(parts) if p]


def _answers(card) -> set:
    return set(_parts(card))


def _single(card, accepted) -> list:
    """The app compares an answer with each stored text as a whole. So each text holds one answer, with no brackets, and a verb
    has its "to": the card "to see / watch" also takes "to watch"."""
    texts = [card, *accepted]
    verbs = [f"to {p}" for t in texts if t.startswith("to ") for p in _parts(t) if not p.startswith("to ")]
    return [a for a in dict.fromkeys([*(p for t in accepted for p in _parts(t)), *verbs]) if a not in _answers(card)]


def assemble(src, dec, known_slugs=None) -> WordList:
    """known_slugs: entry -> slug of the new words in the last list."""
    share = LATE_SHARE
    while True:
        got = _assemble(src, dec, known_slugs or {}, share)
        try:  # before a new selection: a larger share must not hide a decision that is missing or stale
            n1 = n1_review.recount(got.audit, dec.n1_pins, src.index.glosses)
        except ValueError as e:
            raise BuildError(f"the reviewed N1 evidence does not fit this list. A person must read this entry again and correct jlpt_n1_pins.json: {e}") from e
        credited, rows, _ = got.credit[1]
        if credited >= n1_target(rows):
            return got._replace(report={"tables": [*got.report["tables"], *report.n1_tables(n1)]})
        share = round(share + 0.01, 2)
        if share > 1:
            raise BuildError(f"{credited} of {rows} N1 rows are taught, and the target is {n1_target(rows)}")


def _assemble(src, dec, known_slugs, late_share) -> WordList:
    index, found = src.index, src.found
    jlpt_words, kanji_set = found.words, _kanji_set(src, dec.exceptions["words"])
    in_kana = [s for s in jlpt_words if dec.exceptions["words"].get(f"{index.entry(s)['form']}({index.entry(s)['reading']})", {}).get("decision") == "kana"]
    spellings = dec.overrides["spellings"]  # 落とし物, where the dictionary shows 落し物 first
    if wrong := [n for n, s in spellings.items() if s not in {e["seq"] for e in index.by_key(*split_name(n))}]:
        raise BuildError(f"spellings: the entry does not have this spelling and reading: {' '.join(wrong)}")
    if wrong := [n for n in spellings if set(kanji_of(split_name(n)[0])) - kanji_set]:
        raise BuildError(f"spellings: the course does not teach a kanji of {' '.join(wrong)}")
    items = Items(src.words, src.matches, index, kanji_set, in_kana, {s: split_name(n) for n, s in spellings.items()})
    rules = _Rules(src, dec, items)
    _check_decisions(src, dec, items)

    jlpt_queue = sorted((s for s in jlpt_words if rules.is_word(s)), key=lambda s: (-jlpt_words[s], -src.use.get(s, 0)))
    subtitle_queue = [s for s, _ in src.use.most_common() if rules.is_word(s)]
    # a word that a person adds (in kana, or with `add`) gets a place of its own: the list grows, and no other word leaves for it
    extra = [items.shown(name) for name in dec.overrides["add"]]
    own = {s for s in jlpt_queue if s in items.in_kana} | {items.seq(k) for k in extra}

    def pick(leave, more=0):
        return merge_queues(*([s for s in q if s not in leave] for q in (jlpt_queue, subtitle_queue)), sizes=[*FREQUENCY_SIZES, more],
                            early_share=EARLY_SHARE, late_share=late_share, same=lambda s: (index.entry(s)["form"], index.entry(s)["reading"]))

    chosen = set(pick(leave=own)) | own
    picked = [s for s in pick(leave=(), more=len(own)) if s in chosen]
    seen = set(picked)
    picked += [s for s in [*pick(leave=own), *sorted(own)] if s not in seen]
    order = [items.key(s) for s in picked]

    def level_of(key):
        return None if key in items.apart else jlpt_words.get(items.seq(key))

    # the beginner layer and the hand pins; the least used rule words give their places to them
    reader = SentenceReader(items, src.tagger, jlpt_words, dec.layer.names, set(order) | set(items.todays_keys()))
    book = layer_pins(dec.layer, reader, KANJI_SLOTS, {**src.textbook, **dec.overrides["pin"]})
    _check_pins(dec.layer, reader, book, dec.overrides["remove"])
    why = {k: p.why for k, p in book.pins.items()}
    in_order = set(order)
    apart = [k for k, a in items.apart.items() if k not in book.pins and (a.first.slug in in_order or a.first.slug in book.pins)]
    free = [k for k in order if k not in book.pins]
    too_many = max(0, len(free) + len(book.pins) + len(apart) - len(own) - sum(FREQUENCY_SIZES))
    last_first = [k for k in reversed(free) if items.seq(k) not in own]
    cut = set(([k for k in last_first if level_of(k) is None] + [k for k in last_first if level_of(k) == 1])[:too_many])
    free = [k for k in free if k not in cut]
    order = free + list(book.pins) + apart
    by_name = _names(order, items)
    _check_names(dec, items, book, by_name)
    unread = [items.name(k) for k in free if level_of(k) is None and k not in extra and items.name(k) not in dec.subtitles["kept"]]
    if unread:
        raise BuildError(f"{len(unread)} words come only from the subtitles, and no person read them. Put each one in subtitle_review.json: {' '.join(unread)}")

    # each word's place: the level that its frequency gives
    slots = [max(0, size - sum(p.level == lv for p in book.pins.values())) for lv, size in enumerate(FREQUENCY_SIZES, 1)]
    levels = [lv for lv, n in enumerate(slots, 1) for _ in range(n)]
    place = {k: levels[i] if i < len(levels) else LAST_LEVEL for i, k in enumerate(free)}
    for k in apart:
        first = items.apart[k].first.slug
        place[k] = book.pins[first].level if first in book.pins else place.get(first, LAST_LEVEL)

    groups = spelling_groups(order, items, jlpt_words, dec.spelling)
    if idle := set(dec.spelling) - {g.spelling for g in groups}:
        raise BuildError(f"same_spelling.json: the list has fewer than two words with this spelling: {' '.join(sorted(idle))}")
    conflicts = pull_pins(groups, book)
    if conflicts:
        raise BuildError("; ".join(conflicts))
    soft = {w.slug for w in src.words if w.slug in place and w.level <= SOFT_PIN_LEVEL}
    for k in soft:
        place[k] = min(place[k], SOFT_PIN_LEVEL)
    for name, p in dec.overrides["places"].items():
        place[by_name[name]] = min(place.get(by_name[name], LAST_LEVEL), p["level"])
    for k in free:  # 七時 しちじ comes with 時 じ, whose lesson shows the change of the reading
        c = rules.count(k)
        counter = items.find(c.counter, counters.COUNTERS[c.counter]["citation"], counter=True) if c and c.kind == "change" else None
        if counter in book.pins and items.seq(k) not in jlpt_words:
            place[k] = min(place[k], book.pins[counter].level)

    hand_cards = {by_name[name]: card for name, card in dec.overrides["cards"].items()}
    fixed = dict(hand_cards)
    fixed.update({items.key(e.target): e.card for e in dec.equivalences.values() if e.card})
    spelled = {k: card for g in groups for k, card in g.cards.items()}

    def card(key, by_hand=True):
        word = items.today(key)
        return by_hand and fixed.get(key) or spelled.get(key) or (word.meaning if word else _jlpt_card(items.seq(key), found, index)
                                                      or index.entry(items.seq(key))["meaning"])

    cards = {k: card(k) for k in order}
    merged = {w.slug: items.key(src.matches[w.slug]) for w in src.words
              if w.slug in src.matches and w.slug not in cards and items.key(src.matches[w.slug]) in cards}
    others, read_before = defaultdict(list), defaultdict(list)  # a kept word also takes the answers of the words that merge into it
    for slug, k in merged.items():
        others[k] += [items.today(slug).meaning, *items.today(slug).accepted]
        if items.today(slug).reading.translate(KATA2HIRA) != items.reading(k).translate(KATA2HIRA):
            read_before[k].append(items.today(slug).reading)  # 旅行 is 旅行する now: りょこう stays right (spec §5.6)

    def accepted(key):
        word, texts = items.today(key), lambda answers: [p for a in answers if "(alt)" not in a for p in _parts(a)]
        own = word.accepted if word and word.meaning == cards[key] else _accepted(cards[key], items.seq(key), index)
        found = texts([*own, *others[key]])
        right, wrong = also_accepted.get(key, []), not_accepted.get(key, [])
        if key in hand_cards:  # no answer comes or goes without a person: each earlier answer is on the card, right or wrong
            before = card(key, by_hand=False)
            found = texts([before, *(word.accepted if word else _accepted(before, items.seq(key), index)), *found])
            decided = _answers(cards[key]) | {p for a in (*right, *wrong) for p in _parts(a)}
            if open_ := [a for a in dict.fromkeys(found) if a not in decided]:
                raise BuildError(f"{items.name(key)}: put these earlier answers in also_accepted or not_accepted (word_list_overrides.json): {'; '.join(open_)}")
        if unknown := [a for a in wrong if not _answers(a) <= {*found, *right}]:
            raise BuildError(f"not_accepted: {items.name(key)} does not accept {'; '.join(unknown)} (word_list_overrides.json)")
        if double := [a for a in right if _answers(a) <= _answers(cards[key])]:
            raise BuildError(f"also_accepted: the card of {items.name(key)} shows {'; '.join(double)} already (word_list_overrides.json)")
        return right if key in hand_cards else [a for a in [*found, *right] if a not in {p for w in wrong for p in _parts(w)}]

    also_accepted, not_accepted = ({by_name[name]: answers for name, answers in dec.overrides[t].items()} for t in ("also_accepted", "not_accepted"))
    also_read = {(x["form"], x["readings"][0]): x["readings"][1:] for x in dec.multi_reading}
    group_of, shared = prompt_group(groups), {k: g.shared for g in groups for k in g.words}
    starter = {items.named(w): i for i, w in enumerate(dec.layer.starter, 1)}
    if not_first := [w for w in dec.layer.starter if (p := book.pins.get(items.named(w))) is None or p.level != 1]:
        raise BuildError(f"a starter word must be a level 1 pin: {' '.join(not_first)}")
    first_sentences = {k for o in dec.layer.objectives if o["by_level"] == 1 for k in sentence_words(o, reader)}
    early_points = [form for _, form, level in src.grammar if level < FORMAL_LEVEL]
    ranks = {s: i for i, (s, _) in enumerate(src.use.most_common(), 1)}
    seqs = [items.seq(k) for k in order if k.startswith("seq:")]
    slugs = _new_slugs(seqs, index, known_slugs, src.taken)
    rows = []
    for k in order:
        seq, form, reading = items.seq(k), items.form(k), items.reading(k)
        entry, new, pinned = index.entry(seq), k.startswith("seq:"), book.pins.get(k)
        plain = k in items.apart  # its entry's label belongs to the first word
        rows.append({
            "slug": slugs[seq] if new else k, "seq": seq, "form": form, "reading": reading, "meaning": cards[k],
            "accepted": _single(cards[k], accepted(k)), "also_read": list(dict.fromkeys([*also_read.get((form, reading), []), *read_before[k]])),
            "jlpt": level_of(k), "sub_rank": ranks.get(seq),
            "source": f"layer:{why[k]}" if k in why else f"apart:{items.apart[k].first.slug}" if plain else
                      "override" if k in extra else "jlpt" if seq in jlpt_words else "subtitles",
            "pin": pinned.level if pinned else None, "soft_pin": k in soft and not pinned, "place": pinned.level if pinned else place[k],
            "wait": _wait(k, items, dec, entry, pinned),
            "formal": not plain and not pinned and register.formal_speech(entry) and not any(form in p or reading in p for p in early_points),
            "kept": None if new else k,
            "register_label": dec.overrides["labels"].get(items.name(k)) or ("" if plain else register.card_label(entry)),
            "register_note": "" if plain else register.note(entry),
            "prompt_group": group_of.get(k), "shared_answers": shared.get(k, []), "starter": starter.get(k),
            "first_sentences": k in first_sentences, "level_today": word.level if (word := items.today(k)) else None,
        })
    if labels := [r["slug"] for r in rows if "(alt)" in r["meaning"]]:
        raise BuildError(f"a card holds a label, not a meaning: {' '.join(labels)}")

    items.name_new(slugs)
    slug_of = {f"seq:{s}": slug for s, slug in slugs.items()}
    rename = lambda k: slug_of.get(k, k)  # noqa: E731
    groups = [g._replace(words=[rename(k) for k in g.words], names={rename(k): n for k, n in g.names.items()},
                         cards={rename(k): c for k, c in g.cards.items()}) for g in groups]
    in_list = {r["slug"]: r for r in rows}
    for r in rows:
        r["after"] = None  # the word with the same spelling that a learner must meet first
    for g in groups:
        for slug in (k for k in g.words[1:] if in_list[k]["form"] == g.spelling):  # 閉じる never waits for とじる "to bind"
            in_list[slug]["after"] = {"slug": g.words[0], "placement": g.placement}
    entry_items = {}
    for r in sorted(rows, key=lambda r: r["slug"] in items.apart):
        entry_items.setdefault(r["seq"], []).append(r["slug"])
    status = entry_status(found, entry_items, lambda slug: in_list[slug]["meaning"], dec.equivalences, index.glosses)
    for name, d in dec.exceptions["words"].items():
        if d["decision"] == "card-ok":  # a person compared this card with the JLPT row
            key = rename(by_name[name]) if name in by_name else None
            if key is None or in_list[key]["meaning"] != d["card"]:
                raise BuildError(f"{name}: the card is not the card \"{d['card']}\" of its review in jlpt_exceptions.json")
            status[in_list[key]["seq"]] = "verified"
    lost = [u for u in found.units if u.status in ("unmatched", "unresolved") and "(て)" not in u.expression]
    credit = {}
    for lv in (5, 4, 3, 2, 1):
        entries = [s for s, level in jlpt_words.items() if level == lv]
        credit[lv] = (sum(status[s] in CREDITED for s in entries), len(entries) + sum(u.level == lv for u in lost), sum(s in entry_items for s in entries))
    exceptions = report.jlpt_exceptions(status, jlpt_words, lost, items, in_list, found)
    missing = []
    for kind in ("word", "row"):
        names = {x["name"]: x["list"] for x in exceptions if x["kind"] == kind}
        missing += check_exceptions(names, dec.exceptions[f"{kind}s"])[0]
    def as_reviewed(slug):  # 給う(たまう)[honorific]; a word in kana has no reading
        r = in_list[slug]
        return r["form"] + (f"({r['reading']})" if HAS_KANJI.search(r["form"]) else "") + (f"[{r['register_label']}]" if r["register_label"] else "")

    rows_audit = audit(found, entry_items, lambda slug: in_list[slug]["meaning"], dec.equivalences, index, status, as_reviewed)
    out = WordList(rows, groups, items, dec.layer, jlpt_words, {w.slug: w for w in src.words}, kanji_set,
                   replacements(merged, BUILD.parent / "replacements.json"), credit, exceptions, missing, rows_audit, {})
    if untaught := report.untaught_readings(dec.overrides["remove"], rows):
        raise BuildError(f"no list word teaches the reading of a removed word: {' '.join(untaught)}")
    return out._replace(report=report.tables(out, src, dec, rules, status))


def load_sources(data) -> Sources:
    import fugashi

    import levels
    import sources
    from wordlist import jlpt
    from wordlist.baseline import load_baseline
    from wordlist.index import JmdictIndex
    from wordlist.subtitles import load_use
    index, tagger, baseline = JmdictIndex(), fugashi.Tagger(), load_baseline()
    found = jlpt.match(jlpt.load_rows(data / "jlpt"), jlpt.lookup(index, tagger), jlpt.load_reviewed())
    return sources_from(index, tagger, found, load_use(index, data / "subtitle_counts.json"), baseline, sources.load_kanjidic2(), levels.load_overrides("vocabulary"))


def sources_from(index, tagger, found, use, baseline, kanjidic, textbook) -> Sources:
    words = load_current(baseline)
    entries = json.loads((BUILD / "word_list_overrides.json").read_text(encoding="utf-8"))["entries"]
    registry = json.loads((BUILD.parent / "id-registry.json").read_text(encoding="utf-8"))["items"]
    return Sources(index, tagger, words, {**match_current(words, index, found.words, use), **entries},
                   [(i["slug"], i["form"], i["level"]) for i in baseline.items if i["kind"] == "grammar"], found, use,
                   {c for c, x in kanjidic.items() if x.get("grade") and int(x["grade"]) <= 8},
                   {i["form"] for i in baseline.items if i["kind"] == "kanji"}, textbook,
                   {name.split(":", 1)[1] for part in ("ids", "retired", "aliases") for name in registry[part] if name.startswith("vocabulary:")})


def load_all_decisions() -> Decisions:
    from wordlist.jlpt import load_equivalences
    read = lambda name: json.loads((BUILD / name).read_text(encoding="utf-8"))  # noqa: E731
    return Decisions(load_layer(), read("word_list_overrides.json"), read("subtitle_review.json"), load_decisions(),
                     read("multi_reading.json"), load_equivalences(), read("jlpt_exceptions.json"), n1_review.load_pins())


def known_slugs(path=BUILD / "word_list.json") -> dict:
    """entry -> the slug that it has, or had before it left the list. Only new words: today's words keep their own."""
    before = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"words": []}
    return {**{int(seq): slug for seq, slug in before.get("left", {}).items()}, **{w["seq"]: w["slug"] for w in before["words"] if not w["kept"]}}


def slugs_that_left(known, words) -> dict:
    now = {w["seq"] for w in words}
    return {seq: slug for seq, slug in sorted(known.items()) if seq not in now}


def build(src) -> WordList:
    return assemble(src, load_all_decisions(), known_slugs())


def _dump(rows):
    return "[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n]"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--data", type=Path, default=BUILD / "data")
    args = ap.parse_args(argv)
    if gone := [p for p in ("JMdict_e.gz", "kanjidic2.xml.gz", "jlpt/n5.csv", "subtitle_counts.json") if not (args.data / p).exists()]:
        steps = ["fetch_sources.sh"] * any(p.endswith(".gz") for p in gone) + ["fetch_sources.sh --wordlist"] * any(not p.endswith(".gz") for p in gone)
        print(f"missing in {args.data}: {', '.join(gone)}\nrun in curriculum/_build/import: {', then '.join(steps)}", file=sys.stderr)
        return 2
    try:
        got = build(load_sources(args.data))
    except BuildError as e:
        print(f"word list: {e}", file=sys.stderr)
        return 1
    if got.missing:
        print("jlpt_exceptions.json does not name these words and rows:\n" + "\n".join(got.missing), file=sys.stderr)
        return 1
    left = json.dumps(slugs_that_left(known_slugs(), got.words))
    (BUILD / "word_list.json").write_text('{"_about": "Generated by wordlist/build.py. Do not edit.",\n"left": ' + left + ',\n"words": ' + _dump(got.words) + "}\n", encoding="utf-8")
    (BUILD.parent / "replacements.json").write_text(json.dumps(got.replacements, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (BUILD / "reports/word-list-report.json").write_text('{"tables": ' + _dump(got.report["tables"]) + "}\n", encoding="utf-8")
    print(f"{len(got.words)} words; " + "; ".join(f"N{lv} {c}/{n}" for lv, (c, n, _) in got.credit.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())

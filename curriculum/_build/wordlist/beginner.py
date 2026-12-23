# curriculum/_build/wordlist/beginner.py
# -*- coding: utf-8 -*-
"""The beginner layer (spec §5.2): what a learner can say by which level, with sentences that prove it.

beginner_layer.json holds the objectives. The words of their sentences are pinned to a level first. A sentence passes
when its level teaches every word, every number and counter, and every grammar point in it."""
import json
import re
import sys
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple, Optional

from wordlist import counters
from wordlist.current_words import KATA2HIRA
from wordlist.grammar_forms import grammar_form
from wordlist.index import HAS_KANJI
from wordlist.items import split_name
from wordlist.subtitles import token_entry

BUILD = Path(__file__).resolve().parents[1]
SKIP_POS1 = {"助詞", "助動詞", "補助記号", "記号", "空白"}
NUMBER_CHAR = re.compile(r"[0-9０-９〇一二三四五六七八九十百千万億]")
NEVER = 99
PIN_KANJI_BUDGET = 0.9        # the pins use at most this part of the kanji slots up to each level
PIN_CAP = {1: 45, 2: 70, 3: 90}
PIN_CAP_LATER = 110


class Layer(NamedTuple):
    names: dict            # sample person names: shown with their reading, never taught
    starter: list          # the first cards, in order
    exact: dict            # '何(なに)' -> its level; without a reading, the beginner word of that spelling
    not_beginner: set
    wait_for_grammar: dict  # word -> the grammar point that teaches it
    objectives: list


class Token(NamedTuple):
    surface: str
    base: str
    reading: str
    base_reading: str
    pos1: str
    pos2: str
    lemma: str


class Unit(NamedTuple):
    """One word that a sentence needs. A whole number word can also pass through its parts (七時: 七 and 時)."""
    at: frozenset          # token positions
    key: Optional[str]     # the item; None when no word has this spelling
    label: str
    parts: list = []
    part_problems: list = []


class SentenceWords(NamedTuple):
    tokens: list
    units: list
    problems: list


class Pin(NamedTuple):
    level: int
    why: str               # 'textbook' or the objective


class PinBook:
    """The pinned items. Pins may use only a part of the kanji slots; the frequency rule needs the rest."""

    def __init__(self, items, kanji_slots):
        """kanji_slots: new kanji per level."""
        self.items, self.pins, self.skipped = items, {}, []
        self._slots_to = [sum(kanji_slots[:n + 1]) for n in range(len(kanji_slots))]
        self._deadline = {}  # kanji -> the first level that needs it

    def fits(self, key, level):
        ks = self.items.kanji(key)
        if any(k not in self.items.kanji_set for k in ks) or \
                sum(p.level == level for p in self.pins.values()) >= PIN_CAP.get(level, PIN_CAP_LATER):
            return False
        need = {**self._deadline, **{k: min(self._deadline.get(k, NEVER), level) for k in ks}}
        return all(sum(d <= lv for d in need.values()) <= PIN_KANJI_BUDGET * self._slots_to[lv - 1]
                   for lv in range(level, len(self._slots_to) + 1))

    def pin(self, key, level, why):
        self.pins[key] = Pin(level, why)
        for k in self.items.kanji(key):
            self._deadline[k] = min(self._deadline.get(k, NEVER), level)


class SentenceResult(NamedTuple):
    objective: str
    level: int
    ja: str
    words_above: str
    grammar_above: str
    to_check: str


def load_layer(path=BUILD / "beginner_layer.json") -> Layer:
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    exact = {w: int(lv) for lv, words in d["exact_levels"].items() for w in words}
    return Layer(d["names"], d["starter"], exact, set(d["not_beginner"]), d["wait_for_grammar"], d["objectives"])


def tokenize(text, tagger) -> list:
    out = []
    for w in tagger(text):
        f = w.feature
        out.append(Token(w.surface, f.orthBase if f.orthBase and f.orthBase != "*" else w.surface, (f.kana or "").translate(KATA2HIRA),
                         (f.kanaBase or "").translate(KATA2HIRA), f.pos1, f.pos2, (f.lemma or "").split("-")[0]))
    return out


def _is_kana(text):
    return all("ぁ" <= c <= "ゟ" for c in text)


def _is_number(t):
    return t.pos2 == "数詞" and not _is_kana(t.surface) and bool(NUMBER_CHAR.search(t.surface))


def _is_helper(tokens, i):
    """A helper after a verb or an adjective (降って+いる, 高く+ない) is grammar, not a word."""
    return tokens[i].pos2 == "非自立可能" and i > 0 and (tokens[i - 1].pos1 in ("動詞", "形容詞") or tokens[i - 1].surface in ("て", "で"))


def _starts(text, tokens):
    out, at = [], 0
    for t in tokens:
        at = text.find(t.surface, at)
        out.append(at)
        at += len(t.surface)
    return out


class SentenceReader:
    """Finds the items that a sentence needs, in the way that a beginner reads it."""

    def __init__(self, items, tagger, jlpt_words, names, in_list):
        """in_list: the items of the word list. A whole number word (七時) is one unit only when the list has it."""
        self.items, self.index, self.tagger, self.jlpt_words, self.names, self.in_list = items, items.index, tagger, jlpt_words, names, in_list
        self.headwords = items.index.headwords | {items.form(k) for k in items.todays_keys()}

    def _token_key(self, form, reading, lemma):
        """The item of a token. A kanji spelling that a beginner word has means that word: the tokenizer reads 私 as
        わたくし, but the learner says わたし."""
        known = self.items.known(form, reading) or (self.items.known(form) if HAS_KANJI.search(form) else None)
        if known:
            return known
        seq = token_entry(form, reading, lemma, self.index) or (self.index.by_form(form) if lemma else None)
        if seq is None:
            return None
        if grammar_form(seq, self.index, self.tagger, listed=False, named=False):  # そう the adverb, not そう the auxiliary
            seq = next((e["seq"] for e in self.index.by_key(form, reading or form) if e["seq"] in self.jlpt_words), seq)
        return self.items.key(seq)

    def _run_key(self, run):
        """The item that a run of tokens spells: 日本+語, or すみ+ませ+ん."""
        head = run[:-1]
        for form, reading in (("".join(t.surface for t in head) + run[-1].base, "".join(t.reading for t in head) + run[-1].base_reading),
                              ("".join(t.surface for t in run), "".join(t.reading for t in run))):
            if form in self.headwords and (key := self._token_key(form, reading, "")):
                return key
        return None

    def _single_key(self, tokens, i):
        """The item of one token. A conjugated form that is an item (ください) is that item only at the end of its phrase:
        in 買いました the 買い is the verb 買う, not the noun 買い."""
        t, after = tokens[i], tokens[i + 1] if i + 1 < len(tokens) else None
        ends = after is None or after.pos1 in ("補助記号", "記号", "空白") or \
            (after.pos1 == "助詞" and after.surface not in ("て", "で", "に", "たり"))
        if t.surface != t.base and ends and self.items.known(t.surface):
            return self.items.known(t.surface)
        return self._token_key(t.base, t.base_reading, t.lemma)

    def _number(self, tokens, i, readings, problems):
        """A number, and its counter, from token i -> (units, the last token)."""
        j = i
        while j + 1 < len(tokens) and _is_number(tokens[j + 1]):
            j += 1
        counter_at = j + 1 if j + 1 < len(tokens) and tokens[j + 1].pos1 not in SKIP_POS1 else None
        end = j if counter_at is None else counter_at
        at, surface = frozenset(range(i, end + 1)), "".join(t.surface for t in tokens[i:end + 1])
        digits = [(p, c) for p in range(i, j + 1) for c in tokens[p].surface if NUMBER_CHAR.match(c)]
        parts = [Unit(frozenset({p}), self.items.known(c) or (self.items.key(s) if (s := self.index.by_form(c)) else None), c) for p, c in digits]
        written = readings.get(surface)
        if written is None:
            word = self._run_key(tokens[i:end + 1]) if end > i else None
            if word and word in self.in_list:
                return [Unit(at, word, surface)], end
            if counter_at is not None:
                c = tokens[counter_at]
                parts.append(Unit(frozenset({counter_at}), self._token_key(c.base, c.base_reading, c.lemma), c.surface))
                problems.append(f"{surface}: number + counter, write its reading or teach the word")
            return parts, end
        reading = written.replace(" ", "")
        if counter_at is None:  # a number alone names one word: 十 とお
            key = self.items.find(surface, reading)
            if key is None:
                problems.append(f"{surface} read {written}: no word has this spelling and reading")
            return [Unit(at, key, f"{surface}({written})")], end
        counter = tokens[counter_at].surface
        checked = counters.check("".join(c for _, c in digits), counter, reading)
        if not checked.ok:
            problems.append(f"{surface} read {reading}: " + (f"the reviewed reading is {'/'.join(checked.expected)}" if checked.expected
                                                              else "no reviewed rule for this number and counter"))
            return [], end
        citation = counters.COUNTERS[counter]["citation"]
        parts.append(Unit(frozenset({counter_at}), self.items.find(counter, citation, counter=True), f"{counter}({citation})"))
        part_problems = [f"{surface} ({reading}) is a word of its own: teach it as a word"] if checked.kind == "lexical" else []
        whole = self.items.find(surface, reading)
        if whole and whole in self.in_list:
            return [Unit(at, whole, surface, parts, part_problems)], end
        problems += part_problems
        return parts, end

    def read(self, text, readings) -> SentenceWords:
        """readings: the written reading of a span (三百円: さんびゃくえん; spaces are ignored)."""
        tokens = tokenize(text, self.tagger)
        starts, units, problems, done = _starts(text, tokens), [], [], set()
        for span, reading in readings.items():  # a reading of a word that is not a number: 何 なに
            a = text.find(span)
            at = [p for p in range(len(tokens)) if a <= starts[p] and starts[p] + len(tokens[p].surface) <= a + len(span)]
            if any(_is_number(tokens[p]) for p in at):
                continue
            if a < 0 or "".join(tokens[p].surface for p in at) != span:
                problems.append(f"{span}: the reading does not match the words of the sentence")
                continue
            key = self.items.find(span, reading)
            if key is None:
                problems.append(f"{span} read {reading}: no word has this spelling and reading")
            units.append(Unit(frozenset(at), key, f"{span}({reading})"))
            done |= set(at)
        i = 0
        while i < len(tokens):
            if i not in done and _is_number(tokens[i]):
                found, end = self._number(tokens, i, readings, problems)
                units += found
                done |= set(range(i, end + 1))
                i = end
            i += 1
        for n in (4, 3, 2):
            for j in range(len(tokens) - n + 1):
                run, at = tokens[j:j + n], frozenset(range(j, j + n))
                if done & at or any(_is_number(t) for t in run) or run[0].pos1 in SKIP_POS1:
                    continue
                surface = "".join(t.surface for t in run)
                # a run with a particle is a word only when it is one of today's items (はじめまして), never これ+は
                key = self.items.known(surface) if any(t.pos1 in SKIP_POS1 - {"助動詞"} for t in run) else self._run_key(run)
                if key:
                    units.append(Unit(at, key, surface))
                    done |= at
        for i, t in enumerate(tokens):
            if i in done or t.pos1 in SKIP_POS1 or not t.base or _is_helper(tokens, i) or (t.pos2 == "固有名詞" and t.surface in self.names):
                continue
            units.append(Unit(frozenset({i}), self._single_key(tokens, i), t.surface))
        return SentenceWords(tokens, units, problems)


def sentence_words(objective, reader) -> list:
    """The items of an objective's sentences, in order."""
    words = []
    for s in objective["sentences"]:
        for u in sorted(reader.read(s["ja"], s.get("readings", {})).units, key=lambda u: min(u.at)):
            words += [p.key for p in u.parts] if u.parts and not u.part_problems else [u.key]
    return [k for k in dict.fromkeys(words) if k]


def objective_words(layer, reader) -> dict:
    """objective -> its items: the words of its sentences in order, then the words that the operator adds. They pin first."""
    return {o["id"]: sentence_words(o, reader) + [reader.items.named(w) for w in o["add"]] for o in layer.objectives}


def layer_pins(layer, reader, kanji_slots, textbook) -> PinBook:
    """The level of each beginner word: the textbook pins, the exact levels, the sentence words, then the topic groups.

    textbook: slug -> level (levels.json)."""
    import n5_vocab  # the hand lists: their groups are the topics of the objectives
    items, index = reader.items, reader.index
    book = PinBook(items, kanji_slots)
    fits, pin, pins, skipped = book.fits, book.pin, book.pins, book.skipped

    for slug, level in textbook.items():
        key = items.key(items.matches[slug]) if slug in items.matches else None
        if key and fits(key, level):
            pin(key, level, "textbook")
        else:
            skipped.append(f"{slug}: textbook pin")

    exact = {split_name(w): lv for w, lv in layer.exact.items()}
    offers = {}  # item -> (priority, level, today's level, objective)

    def offer(key, priority, by_level, objective):
        if key in pins:
            return
        form, reading = items.form(key), items.reading(key)
        if f"{form}({reading})" in layer.not_beginner:
            skipped.append(f"{form}: not a beginner word")
            return
        if grammar_form(items.seq(key), index, reader.tagger, listed=True, named=True):
            skipped.append(f"{form}: grammar form")
            return
        word = items.today(key)
        today = word.level if word else NEVER
        level = exact.get((form, reading)) or (exact.get((form, None)) if (items.known(form) or key) == key else None)
        if key in items.apart and reading == items.apart[key].first.reading:
            level = None  # 本(ほん) names the book, not the counter
        new = (-1 if level else priority, level or min(today, by_level), today, objective)
        if key not in offers or new[:2] < offers[key][:2]:
            offers[key] = new

    words = objective_words(layer, reader)
    for o in layer.objectives:
        for key in words[o["id"]]:
            offer(key, 0, o["by_level"], o["id"])
        for group in o["groups"]:
            for entry in getattr(n5_vocab, group):
                seq = items.matches.get(entry["slug"])
                if seq is None:
                    skipped.append(f"{entry['slug']}: no dictionary entry")
                    continue
                key = entry["slug"] if entry["slug"] in items.apart else items.key(seq)
                if items.today(entry["slug"]).level > 12 and reader.jlpt_words.get(seq) != 5:
                    skipped.append(f"{entry['slug']}: after level 12 today, and not an N5 word")
                    continue
                offer(key, 1, o["by_level"], o["id"])
    kinds = {-1: "exact level", 0: "sentence word", 1: "group word"}
    for key, (priority, target, today, objective) in sorted(offers.items(), key=lambda x: x[1][:3]):
        for level in dict.fromkeys([target] + ([today] if target < today <= 10 else [])):
            if fits(key, level):
                pin(key, level, objective)
                break
        else:
            skipped.append(f"{items.form(key)}: the kanji or size budget is full ({kinds[priority]})")
    return book


@lru_cache(maxsize=None)  # detect() reads the grammar file again on each call
def _grammar(text):
    if str(BUILD / "generate_content") not in sys.path:
        sys.path.insert(0, str(BUILD / "generate_content"))
    import grammar_detect
    return grammar_detect.detect(text, 60)["matches"]


def spans(text, sentence):
    """The (start, end) of each unit."""
    starts = _starts(text, sentence.tokens)
    return [(starts[min(u.at)], starts[max(u.at)] + len(sentence.tokens[max(u.at)].surface)) for u in sentence.units]


def check_text(reader, text, level, item_level, grammar_level, readings=None, grammar=(), skip=None):
    """(words above the level, grammar above the level, matches that the operator must read). Every unit must be taught by
    itself. A grammar match inside a taught set phrase (すみません) is that word; an ambiguous one goes to the third list.
    skip: a (start, end) whose word a person read, because the tokenizer reads it wrongly."""
    sentence = reader.read(text, readings or {})
    units, problems, places = sentence.units, sentence.problems, spans(text, sentence)
    at = lambda key: item_level.get(key, NEVER) if key else NEVER  # noqa: E731
    name = lambda u: f"{reader.items.form(u.key) if u.key else u.label}·{item_level.get(u.key, '—')}"  # noqa: E731
    late = []
    for u, (start, end) in zip(units, places):
        if at(u.key) <= level or (skip and start < skip[1] and skip[0] < end):
            continue
        parts = [name(p) for p in u.parts if at(p.key) > level] + u.part_problems
        if not u.parts:
            late.append(name(u))
        elif parts:
            late.append(f"{name(u)} (parts: {' '.join(parts)})")
    phrases = [place for u, place in zip(units, places) if len(u.at) > 1 and at(u.key) <= level]
    points, unsure = set(grammar), defaultdict(list)
    for m in _grammar(text):
        if any(a <= m["start"] and m["end"] <= b for a, b in phrases):
            continue
        if m["ambiguous"]:
            unsure[(m["start"], m["end"], m["form"])].append(m["slug"])
        else:
            points.add(m["slug"])
    g_at = lambda g: grammar_level.get(g, NEVER)  # noqa: E731
    return (" ".join(dict.fromkeys(late + problems)), " ".join(f"{g}·{grammar_level.get(g, '?')}" for g in sorted(points) if g_at(g) > level),
            " ".join(f"{form}: {'/'.join(slugs)}" for (_, _, form), slugs in unsure.items() if min(map(g_at, slugs)) > level))


def check_sentences(layer, reader, item_level, grammar_level) -> list:
    return [SentenceResult(o["id"], o["by_level"], s["ja"],
                           *check_text(reader, s["ja"], o["by_level"], item_level, grammar_level, s.get("readings"), s["grammar"]))
            for o in layer.objectives for s in o["sentences"]]


# The check's own tests: one change each, and the result that the sentence must give. `late` items move to level 60, `out`
# items leave the list; (spelling, reading, True) names a counter.
_YEN, _SAI, _FOUR, _SEVEN = "三百円です。", "私は二十五歳です。", "家族は四人です。", "七時半です。"
_NINE, _BOOKS, _DOG, _DATE = "九時から五時まで働きます。", "本を二冊買いました。", "犬が一匹います。", "今日は五月三日です。"
NEGATIVE_CASES = [
    {"case": "control: nothing moved", "ja": _YEN, "passes": True},
    {"case": "late counter 円", "ja": _YEN, "late": [("円", "えん", True)]},
    {"case": "late number 百", "ja": _YEN, "late": [("百", "ひゃく")]},
    {"case": "late number 三", "ja": _YEN, "late": [("三", "さん")]},
    {"case": "missing number 三", "ja": _YEN, "out": [("三", "さん")]},
    {"case": "missing counter 歳", "ja": _SAI, "out": [("歳", "さい", True)]},
    {"case": "late counter 歳", "ja": _SAI, "late": [("歳", "さい", True)]},
    {"case": "late counter 人 and the word 四人", "ja": _FOUR, "late": [("人", "にん", True), ("四人", "よにん")]},
    {"case": "control: late counter 人, 四人 is taught", "ja": _FOUR, "late": [("人", "にん", True)], "passes": True},
    {"case": "late number 四 and the word 四人", "ja": _FOUR, "late": [("四", "よん"), ("四人", "よにん")]},
    {"case": "control: late word 四人, its parts are taught", "ja": _FOUR, "late": [("四人", "よにん")], "passes": True},
    {"case": "四人 read しにん", "ja": _FOUR, "readings": {"四人": "しにん"}},
    {"case": "四人 read よんにん", "ja": _FOUR, "readings": {"四人": "よんにん"}},
    {"case": "late counter 時 and the word 七時", "ja": _SEVEN, "late": [("時", "じ", True), ("七時", "しちじ")]},
    {"case": "late number 七 and the word 七時", "ja": _SEVEN, "late": [("七", "なな"), ("七時", "しちじ")]},
    {"case": "七時 read ななじ", "ja": _SEVEN, "readings": {"七時": "ななじ"}},
    {"case": "九時 read きゅうじ", "ja": _NINE, "readings": {"九時": "きゅうじ", "五時": "ごじ"}},
    {"case": "late counter 冊", "ja": _BOOKS, "late": [("冊", "さつ", True)]},
    {"case": "late verb 買う (買いました)", "ja": _BOOKS, "late": [("買う", "かう")]},
    {"case": "control: late noun 買い", "ja": _BOOKS, "late": [("買い", "かい")], "passes": True},
    {"case": "late counter 匹 and the word 一匹", "ja": _DOG, "late": [("匹", "ひき", True), ("一匹", "いっぴき")]},
    {"case": "一匹 read いちひき", "ja": _DOG, "readings": {"一匹": "いちひき"}},
    {"case": "control: late word 一匹, its parts are taught", "ja": _DOG, "late": [("一匹", "いっぴき")], "passes": True},
    {"case": "late counter 月", "ja": _DATE, "late": [("月", "がつ", True)]},
    {"case": "late word 三日", "ja": _DATE, "late": [("三日", "みっか")]},
    {"case": "三百円 read さんひゃくえん", "ja": _YEN, "readings": {"三百円": "さんひゃくえん"}},
    {"case": "三百円 read さんぴゃくえん", "ja": _YEN, "readings": {"三百円": "さんぴゃくえん"}},
    {"case": "百 read もも", "ja": _YEN, "readings": {"三百円": "さんももえん"}},
    {"case": "control: a space in the reading", "ja": _YEN, "readings": {"三百円": "さんびゃく えん"}, "passes": True},
    {"case": "二十五歳 read にじゅうごうさい", "ja": _SAI, "readings": {"二十五歳": "にじゅうごうさい"}},
    {"case": "三日 is missing, 三 and 日 are taught", "ja": _DATE, "out": [("三日", "みっか")]},
    {"case": "no reading for a number + counter", "ja": _BOOKS, "readings": {}},
]


def run_negative_cases(layer, reader, item_level, grammar_level) -> list:
    """The cases whose result differs from the expected one. Empty: the sentence check still finds each fault."""
    sentences = {s["ja"]: (o["by_level"], s) for o in layer.objectives for s in o["sentences"]}
    listed, wrong = reader.in_list, []
    for c in NEGATIVE_CASES:
        level, s = sentences[c["ja"]]
        levels = dict(item_level)
        levels.update({reader.items.find(*x): 60 for x in c.get("late", [])})
        for x in c.get("out", []):
            levels.pop(reader.items.find(*x), None)
        reader.in_list = levels
        words, grammar, _ = check_text(reader, c["ja"], level, levels, grammar_level, c.get("readings", s.get("readings")), s["grammar"])
        if bool(words or grammar) == c.get("passes", False):
            wrong.append(f"{c['case']}: {'fails' if words or grammar else 'passes'} {words} {grammar}".strip())
    reader.in_list = listed
    return wrong


def starter_example_check(text, position, starter) -> str:
    """'ok' when the example on starter card `position` (1 = first) uses only the starter words up to that card."""
    rest, used = re.sub(r"[\s、。？！―—]", "", text), []
    while rest and (word := next((w for w in sorted(starter, key=len, reverse=True) if rest.startswith(w)), None)):
        used.append(word)
        rest = rest[len(word):]
    late = [w for w in used if starter.index(w) >= position]
    found = [f"not a starter word: {rest}"] * bool(rest) + [f"taught later: {' '.join(late)}"] * bool(late)
    return "; ".join(found) or "ok"

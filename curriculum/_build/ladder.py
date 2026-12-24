# -*- coding: utf-8 -*-
"""Give every radical, kanji, word, grammar point and passage a level 1..60.

Writes `_build/ladder.json` (read through `levels.load_ladder()`) and
`reports/ladder-tables.json` (the words that the rules moved). Rules (word-list
restructure design §5.4; level-ladder design §7.2 for 2, 4, 5 and 7):

1. Kanji: the next kanji completes the most still-waiting words; ties: the
   number of waiting words it appears in, then the first word it appears in.
   N5, N4 and pinned words drive the pick first, the other words after them, and
   KANJI_PER_LEVEL cuts the order. A kanji has a deadline when a word that needs
   it has a latest level (its pin; `n5_latest` for an N5 word; level 20 for one
   of today's level 1-20 words). It is placed before the greedy pick when the
   levels left cannot hold it later. When the deadlines do not fit, today's
   least used words that are not N5 or N4 lose their latest level.
2. A radical files at the lowest level of a kanji that uses it.
3. Words: a pinned word sits at its pin. Each level then takes the words whose
   place is reached and whose kanji are taught, up to its size, and below its
   size the next words whose kanji are taught (N5 and N4 first up to level 10).
   A kana word never comes before its place. A word waits for its `wait` level,
   for the first word with the same spelling (`after`), and formal speech comes
   from level 20, FORMAL_PER_LEVEL words a level.
4. Grammar keeps its teaching order: core (N5+N4) over 1-20, N3 over 21-25.
5. A passage files at the highest level of its words and grammar.
6. `levels.json` overrides win for every kind. A kanji before one of its
   radicals, or a word before one of its kanji, is a breach; main() exits 1.
7. Inside a level: radicals by stroke count, ties to the radical that more
   kanji use, then the kanji order; kanji by stroke count, ties by the first
   word that needs them; words by the position, in the level's kanji order, of
   their last kanji at that level (0 when none is), then teaching order; grammar
   in teaching order; passages in dataset order. From level 4 the N5 words lead
   their level. In level 1 the starter words come first, then what the level-1
   sentences need (words, kanji and radicals).

`jlpt_equivalence` is display only: the first level at which 90% of a JLPT
list's kanji, words and grammar (each separately) sit at or below it.

Run (from anywhere), after wordlist/build.py and wordlist/references.py:
    curriculum/_build/.venv/bin/python curriculum/_build/ladder.py
"""

import json
import os
import re
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

BUILD_DIR = os.path.dirname(os.path.abspath(__file__))
CURRICULUM_DIR = os.path.dirname(BUILD_DIR)
sys.path.insert(0, BUILD_DIR)
sys.path.insert(0, os.path.join(BUILD_DIR, "import"))

from levels import KINDS, LADDER_PATH, MAX_LEVEL, load_overrides  # noqa: E402
from wordlist import final_checks  # noqa: E402
from wordlist.build import build, load_sources  # noqa: E402
from wordlist.same_spelling import order_ok  # noqa: E402

#: Kanji per level: 18, 24, 28, then 30 up to level 20, then the rest of the
#: 2,050 kanji over levels 21-60 (1,470 = 30 x 37 + 10 x 36).
KANJI_PER_LEVEL = [18, 24, 28] + [30] * 17 + [37] * 30 + [36] * 10

#: Words per level: exact for levels 1-7, then between LEVEL_MIN and LEVEL_MAX.
LEVEL_SIZES = {1: 45, 2: 70, 3: 90, 4: 115, 5: 125, 6: 135, 7: 145}
LEVEL_MIN, LEVEL_MAX = 150, 170

REVIEWED_LEVELS = 3        # a person read these levels word by word; no rule below moves them
SOFT_PIN_LAST_LEVEL = 20   # today's words of levels 1-20 stay there
N5_COMMON_RANK = 3000      # an N5 word of this subtitle rank comes by N5_COMMON_LEVEL, any other by N5_LEVEL
N5_COMMON_LEVEL, N5_LEVEL = 16, 22
JLPT_FIRST_LEVELS = 10     # up to here a level is filled with N5, then N4 words
FORMAL_SPEECH_LEVEL, FORMAL_PER_LEVEL = 20, 5

#: (first, last) level each spread covers.
GRAMMAR_LEVELS = {"core": (1, 20), "n3": (21, 25)}

TABLES_PATH = os.path.join(BUILD_DIR, "reports", "ladder-tables.json")
KANJIVG_ZIP = os.path.join(BUILD_DIR, "data", "kanjivg-main.zip")

#: Stroke counts of the radical forms that neither KANJIDIC2 nor KanjiVG has a
#: glyph for: the most common path count of the form's component group in
#: KanjiVG's kanji (兑 has no group; its count is 兌's in KANJIDIC2).
RADICAL_STROKES = {
    "㑒": 8, "业": 5, "丷": 2, "乡": 3, "兑": 7, "兹": 9, "夹": 6, "戋": 6, "电": 5,
    "駦": 16, "龶": 4, "龷": 4, "𠂇": 2, "𢆉": 5, "⺷": 6,
}


def spread(n, first, last):
    """Level of each of n items in order: first + floor(i * span / n)."""
    span = last - first + 1
    return [first + i * span // n for i in range(n)]


class LadderError(ValueError):
    """The kanji deadlines of `level` need more slots than the levels have."""

    def __init__(self, level, kanji):
        super().__init__(f"the kanji deadlines do not fit at level {level}: {' '.join(kanji)}")
        self.level, self.kanji = level, kanji


def n5_latest(word):
    """The latest level of an N5 word: today's level up to 20, else by its use. Levels 1-3 are reviewed by hand."""
    latest = N5_COMMON_LEVEL if (word["sub_rank"] or 10 ** 9) <= N5_COMMON_RANK else N5_LEVEL
    if (word["level_today"] or MAX_LEVEL) <= SOFT_PIN_LAST_LEVEL:
        latest = min(latest, word["level_today"])
    return max(REVIEWED_LEVELS + 1, latest)


def kanji_deadlines(words, latest):
    """{kanji: level}: the earliest pin or latest level of a word that needs it."""
    out = {}
    for w in words:
        level = w["pin"] or latest.get(w["slug"])
        for k in w["kanji"] if level else ():
            out[k] = min(out.get(k, MAX_LEVEL), level)
    return out


def order_kanji(kanji, words, overrides, deadlines, fixed=None):
    """{slug: level}, per rule 1. `fixed` holds the kanji of the first levels
    when they are already decided. Counts are kept per phase, keyed (first
    phase, slug)."""
    sizes, fixed = KANJI_PER_LEVEL, {**(fixed or {}), **overrides}
    if sum(sizes) != len(kanji):
        raise ValueError(f"KANJI_PER_LEVEL sums to {sum(sizes)}; the corpus has "
                         f"{len(kanji)} kanji")
    form = {k["slug"]: k["form"] for k in kanji}
    remaining = {}  # word slug -> its kanji not placed yet
    first = {w["slug"]: (w["jlpt"] or 0) >= 4 or bool(w["pin"]) for w in words}
    words_of = defaultdict(list)
    first_rank = {}
    for rank, w in enumerate(words):
        ks = set(w["kanji"])
        if not ks:
            continue
        remaining[w["slug"]] = ks
        for k in ks:
            words_of[k].append(w["slug"])
            first_rank.setdefault(k, rank)
    # A word that waits on k cannot complete before k is placed, so the
    # waiting count of an unplaced kanji never changes; only completes does.
    waiting = defaultdict(int)
    for k, ws in words_of.items():
        for w in ws:
            waiting[(first[w], k)] += 1
    completes = defaultdict(int)
    for w, ks in remaining.items():
        if len(ks) == 1:
            completes[(first[w], next(iter(ks)))] += 1

    unplaced = set(form)
    level_of = {}

    def place(slug, level):
        unplaced.discard(slug)
        level_of[slug] = level
        for w in words_of[slug]:
            ks = remaining[w]
            ks.discard(slug)
            if len(ks) == 1:
                completes[(first[w], next(iter(ks)))] += 1

    for level, size in enumerate(sizes, start=1):
        now = sorted((s for s, lv in fixed.items() if lv == level), key=form.get)
        if len(now) < size:
            due = sorted((deadlines[k], form[k], k) for k in unplaced - set(fixed) if k in deadlines)
            # the slots of the levels after this one, up to each deadline, that a fixed kanji does not hold
            free = [n - sum(lv == i for lv in fixed.values()) for i, n in enumerate(sizes, start=1)]
            forced = max((sum(d <= last for d, _, _ in due) - sum(free[level:last])
                          for last in range(level, len(sizes) + 1)), default=0)
            if forced > size - len(now):
                raise LadderError(level, [f for _, f, _ in due[:forced]])
            now += [k for _, _, k in due[:max(0, forced)]]
        for slug in now:
            place(slug, level)
        for _ in range(size - len(now)):
            pool = unplaced - set(fixed)
            if not pool:
                break
            phase = any(waiting[(True, s)] for s in pool)
            place(min(pool, key=lambda s: (-completes[(phase, s)], -waiting[(phase, s)],
                                           first_rank.get(s, len(words)), form[s])), level)
    return level_of


def place_kanji(kanji, words, overrides):
    """({kanji: level}, {word: latest level}, [the words that lost their latest level])."""
    soft = {w["slug"]: SOFT_PIN_LAST_LEVEL for w in words if w["soft_pin"]}
    n5 = {w["slug"]: n5_latest(w) for w in words if w["jlpt"] == 5 and not w["pin"]}
    # The reviewed levels do not depend on the N5 rule.
    reviewed = {k: lv for k, lv in order_kanji(kanji, words, overrides, kanji_deadlines(words, soft)).items()
                if lv <= REVIEWED_LEVELS}

    def deadlines(soft):
        return kanji_deadlines(words, {**soft, **{s: min(lv, soft.get(s, lv)) for s, lv in n5.items()}})

    def fits(due):
        rest = [lv for k, lv in due.items() if k not in reviewed]
        return all(len(reviewed) + sum(lv <= last for lv in rest) <= sum(KANJI_PER_LEVEL[:last])
                   for last in range(REVIEWED_LEVELS + 1, N5_LEVEL + 1))

    dropped = []
    least_used = sorted((w for w in words if w["slug"] in soft and (w["jlpt"] or 0) < 4),
                        key=lambda w: -(w["sub_rank"] or 10 ** 9))
    for w in least_used:
        due = deadlines(soft)
        if fits(due):
            break
        less = {s: lv for s, lv in soft.items() if s != w["slug"]}
        if len(deadlines(less)) < len(due):  # a word whose kanji other words need frees no slot
            soft = less
            dropped.append(w["slug"])
    latest = {**soft, **{s: min(lv, soft.get(s, lv)) for s, lv in n5.items()}}
    return order_kanji(kanji, words, overrides, deadlines(soft), reviewed), latest, dropped


def place_words(words, kanji_level, latest, grammar_level):
    """{word: level}, per rule 3. The words come in teaching order."""
    level_of = {w["slug"]: w["pin"] for w in words if w["pin"]}
    needs = {w["slug"]: max([kanji_level[k] for k in w["kanji"]], default=1) for w in words}
    place = {w["slug"]: min(w["place"], latest.get(w["slug"], MAX_LEVEL)) for w in words}
    wait = {}
    for w in words:
        if w["wait"]:
            wait[w["slug"]] = w["wait"].get("level") or grammar_level[w["wait"]["grammar"]]
    formal = [w for w in words if w["formal"]]  # stable: teaching order inside a label
    for i, w in enumerate(sorted(formal, key=lambda w: w["register_label"])):
        wait[w["slug"]] = max(wait.get(w["slug"], 0), FORMAL_SPEECH_LEVEL + i // FORMAL_PER_LEVEL)

    def ready(w, level):
        """Its waits are over, and the first word with its spelling is taught."""
        after = w["after"]
        return wait.get(w["slug"], 0) <= level and (not after or order_ok(
            after["placement"], level_of.get(after["slug"], MAX_LEVEL + 1), level, False))

    pinned = Counter(level_of.values())
    left = [w for w in words if not w["pin"]]
    for level in range(1, MAX_LEVEL + 1):
        low, high = (LEVEL_SIZES[level],) * 2 if level in LEVEL_SIZES else (LEVEL_MIN, LEVEL_MAX)
        have = pinned[level]
        if level not in LEVEL_SIZES:  # take more when the levels after this one cannot hold the rest
            room = sum(LEVEL_MAX - pinned[lv] for lv in range(level + 1, MAX_LEVEL + 1))
            low = min(high, max(low, have + len(left) - room))
        can = [w for w in left if ready(w, level) and needs[w["slug"]] <= level and (w["kanji"] or place[w["slug"]] <= level)]
        basic = [w for w in can if level > REVIEWED_LEVELS or (w["jlpt"] or 0) >= 4]
        due = [w for w in basic if place[w["slug"]] <= level][:max(0, high - have)]
        early = [w for w in basic if place[w["slug"]] > level]
        if level <= JLPT_FIRST_LEVELS:
            early.sort(key=lambda w: -w["jlpt"] if (w["jlpt"] or 0) >= 4 else 0)
        take = due + early[:max(0, low - have - len(due))]
        if level <= REVIEWED_LEVELS and have + len(take) < low:
            # First the N5 and N4 kana words before their place (すごい, うん), then any other word.
            taken = {w["slug"] for w in take}
            kana = [w for w in left if w["slug"] not in taken and not w["kanji"] and (w["jlpt"] or 0) >= 4 and ready(w, level)]
            take += sorted(kana, key=lambda w: -w["jlpt"])[:low - have - len(take)]
            taken = {w["slug"] for w in take}
            take += [w for w in can if w["slug"] not in taken][:low - have - len(take)]
        level_of.update({w["slug"]: level for w in take})
        left = [w for w in left if w["slug"] not in level_of]
    level_of.update({w["slug"]: MAX_LEVEL for w in left})  # size_problems reports a last level that is too large
    return level_of


def size_problems(word_level):
    """The levels whose number of words is outside its range."""
    count = Counter(word_level.values())
    out = []
    for level in range(1, MAX_LEVEL + 1):
        low, high = (LEVEL_SIZES[level],) * 2 if level in LEVEL_SIZES else (LEVEL_MIN, LEVEL_MAX)
        if not low <= count[level] <= high:
            out.append(f"level {level} has {count[level]} words, not {low}-{high}")
    return out


def moved_past_20(words, word_level, dropped):
    """(formal words, words that gave their kanji slot to an N5 word, the others): today's words of levels 1-20 that a
    learner now meets later. The third list must be empty."""
    past = [w for w in words if (w["level_today"] or MAX_LEVEL) <= SOFT_PIN_LAST_LEVEL and word_level[w["slug"]] > SOFT_PIN_LAST_LEVEL]
    room = [w for w in past if w["slug"] in dropped]
    formal = [w for w in past if w["formal"] and w["slug"] not in dropped]
    return formal, room, [w for w in past if w not in room and w not in formal]


def build_ladder(kanji, words, grammar, passages, overrides, reference, radicals):
    """The ladder: {kind: {slug: {level, sort_order}}}, jlpt_equivalence and
    breaches, plus `dropped`: the words that lost their latest level.

    `words` are the rows of word_list.json with their kanji slugs, in teaching
    order. `reference` is `jlpt_reference.json`: {"N5"|"N4": {kind: [slug]}}.
    `radicals` is every radical, [{"slug", "strokes"}], in dataset order; each
    kanji carries "strokes" too."""
    for kind, items in (("radical", radicals), ("kanji", kanji), ("vocabulary", words),
                        ("grammar", grammar), ("passage", passages)):
        unknown = sorted(set(overrides.get(kind, {})) - {i["slug"] for i in items})
        if unknown:
            raise ValueError(f"levels.json names unknown {kind}: {', '.join(unknown)}")
    pins = overrides.get("vocabulary", {})
    words = [{**w, "pin": pins.get(w["slug"], w["pin"])} for w in words]
    radical_strokes = {r["slug"]: r["strokes"] for r in radicals}
    radicals_of = {k["slug"]: k["radicals"] for k in kanji}
    kanji_strokes = {k["slug"]: k["strokes"] for k in kanji}
    uses = Counter(r for k in kanji for r in k["radicals"])
    if unused := sorted(set(radical_strokes) - set(uses)):
        raise ValueError(f"no kanji uses these radicals: {', '.join(unused)}")

    # (level, sort key) per slug; sort_order is the rank of the key in its level.
    keyed = {kind: {} for kind in KINDS}
    for tier, (first, last) in GRAMMAR_LEVELS.items():
        points = [(i, g) for i, g in enumerate(grammar) if g["tier"] == tier]
        for (i, g), level in zip(points, spread(len(points), first, last)):
            keyed["grammar"][g["slug"]] = (overrides.get("grammar", {}).get(g["slug"], level), i)
    grammar_level = {slug: level for slug, (level, _) in keyed["grammar"].items()}

    kanji_level, latest, dropped = place_kanji(kanji, words, overrides.get("kanji", {}))
    word_level = place_words(words, kanji_level, latest, grammar_level)

    first_words = {w["slug"] for w in words if w["first_sentences"]}
    first_kanji = {k for w in words if w["slug"] in first_words for k in w["kanji"]}
    first_radicals = {r for k in first_kanji for r in radicals_of[k]}

    def later(slug, level, first):
        """Level 1 starts with what its sentences need."""
        return level == 1 and slug not in first

    # Of the kanji with equal strokes, the ones that levels.json pins come first, then the first use in the words.
    used = {k: i for i, k in enumerate(overrides.get("kanji", {}))}
    for w in words:
        for k in w["kanji"]:
            used.setdefault(k, len(used))
    for k in kanji:  # then the kanji of no word, in dataset order (by frequency)
        used.setdefault(k["slug"], len(used))
    for slug, level in kanji_level.items():
        keyed["kanji"][slug] = (level, (later(slug, level, first_kanji), kanji_strokes[slug], used[slug]))
    picks = sorted(kanji_level, key=keyed["kanji"].get)
    for i, slug in enumerate(picks):
        for j, r in enumerate(radicals_of[slug]):
            if r not in keyed["radical"]:
                level = overrides.get("radical", {}).get(r, kanji_level[slug])
                keyed["radical"][r] = (level, (later(r, level, first_radicals), radical_strokes[r], -uses[r], i, j, r))

    for i, p in enumerate(passages):
        level = max([word_level[s] for s in p["vocabulary"]] + [grammar_level[s] for s in p["grammar"]])
        keyed["passage"][p["slug"]] = (overrides.get("passage", {}).get(p["slug"], level), i)

    breaches = []
    for slug in picks:
        for r in radicals_of[slug]:
            if kanji_level[slug] < keyed["radical"][r][0]:
                breaches.append(f"kanji {slug} (level {kanji_level[slug]}) comes "
                                f"before its radical {r} (level {keyed['radical'][r][0]})")
    for w in words:
        for k in w["kanji"]:
            if word_level[w["slug"]] < kanji_level[k]:
                breaches.append(f"vocabulary {w['slug']} (level "
                                f"{word_level[w['slug']]}) comes before its "
                                f"kanji {k} (level {kanji_level[k]})")

    result = {}

    def rank(kind):
        entries = keyed[kind]
        result[kind] = {}
        count = defaultdict(int)
        for slug in sorted(entries, key=lambda s: entries[s]):
            count[entries[slug][0]] += 1
            result[kind][slug] = {"level": entries[slug][0],
                                  "sort_order": count[entries[slug][0]]}

    rank("radical")
    rank("kanji")
    # The words follow the stroke order of the kanji, also in level 1, where the kanji of the first sentences move up.
    at = {}
    for slug in sorted(kanji_level, key=lambda k: (kanji_level[k], keyed["kanji"][k][1][1:])):
        at[slug] = len(at) + 1
    for i, w in enumerate(words):
        slug, level = w["slug"], word_level[w["slug"]]
        lead = ((0, w["starter"]) if w["starter"] else (1 + later(slug, level, first_words), 0)) if level == 1 else \
            (level > REVIEWED_LEVELS and w["jlpt"] != 5, 0)
        pos = max([0] + [at[k] for k in w["kanji"] if kanji_level[k] == level])
        keyed["vocabulary"][slug] = (level, (*lead, pos, i))
    for kind in ("vocabulary", "grammar", "passage"):
        rank(kind)

    def level_at_90_percent(kind, slugs):
        levels = sorted(result[kind][s]["level"] for s in slugs)
        return levels[-(-len(levels) * 9 // 10) - 1]  # ceil(90%) at or below

    equivalence = []
    first = 1
    for jlpt in ("N5", "N4"):
        last = max(level_at_90_percent(kind, slugs)
                   for kind, slugs in reference[jlpt].items())
        equivalence.append({"jlpt": jlpt, "first_level": first, "last_level": last})
        first = last + 1
    result["jlpt_equivalence"] = equivalence
    result["breaches"] = breaches
    return result, dropped


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_strokes(forms):
    """{form: (strokes, source)}: KANJIDIC2, else the path count of the form's
    own KanjiVG glyph, else RADICAL_STROKES. Build input only."""
    from sources import load_kanjidic2

    kanjidic = load_kanjidic2()
    strokes = {}
    with zipfile.ZipFile(KANJIVG_ZIP) as kanjivg:
        names = set(kanjivg.namelist())
        for form in forms:
            name = f"kanji/{ord(form):05x}.svg"
            if kanjidic.get(form, {}).get("stroke_count"):
                strokes[form] = (int(kanjidic[form]["stroke_count"]), "kanjidic2")
            elif name in names:
                svg = kanjivg.read(name).decode("utf-8")
                strokes[form] = (len(re.findall(r"<path\b", svg)), "kanjivg")
            else:
                strokes[form] = (RADICAL_STROKES[form], "table")
    return strokes


def load_kanji():
    """Every kanji (the N5/N4 datasets, then the derived skeleton) with its
    radical slugs from the KanjiVG decomposition, keyed by form; every radical
    that a kanji uses (N5, N4, then the decomposition's); and how many stroke
    counts came from each source, per kind."""
    from n4_kanji import N4_KANJI
    from n4_radicals import N4_RADICALS
    from n5_kanji import N5_KANJI
    from n5_radicals import N5_RADICALS

    decomposition = load(os.path.join(BUILD_DIR, "decomposition.json"))
    by_form = {r["form"]: r["slug"] for r in decomposition["radicals"]}
    for r in list(N5_RADICALS) + list(N4_RADICALS):
        by_form.setdefault(r["form"], r["slug"])
    skeleton = load(os.path.join(BUILD_DIR, "skeleton.json"))
    kanji_entries = list(N5_KANJI) + list(N4_KANJI) + skeleton["kanji"]
    used = {f for parts in decomposition["decomposition"].values() for f in parts}
    radical_entries = [r for r in [*N5_RADICALS, *N4_RADICALS, *decomposition["radicals"]] if r["form"] in used]
    strokes = load_strokes([k["char"] for k in kanji_entries]
                           + [r["form"] for r in radical_entries])
    kanji = [
        {"slug": k["slug"], "form": k["char"], "strokes": strokes[k["char"]][0],
         "radicals": list(dict.fromkeys(
             by_form[f] for f in decomposition["decomposition"][k["char"]]))}
        for k in kanji_entries
    ]
    radicals = [{"slug": r["slug"], "strokes": strokes[r["form"]][0]}
                for r in radical_entries]
    sources = Counter([("kanji", strokes[k["char"]][1]) for k in kanji_entries]
                      + [("radical", strokes[r["form"]][1]) for r in radical_entries])
    return kanji, radicals, sources


def load_words(kanji):
    """The words of word_list.json in teaching order."""
    from wordlist.entries import load_words as rows

    slug_of = {k["form"]: k["slug"] for k in kanji}
    return [{**w, "kanji": list(dict.fromkeys(slug_of[ch] for ch in w["form"] if ch in slug_of))} for w in rows()]


def main():
    from readings import READINGS
    from wordlist.references import draft_ids

    draft = draft_ids()
    reference = load(os.path.join(BUILD_DIR, "jlpt_reference.json"))
    pool = load(os.path.join(CURRICULUM_DIR, "grammar", "pool.json"))
    grammar = [
        {"slug": slug, "tier": tier,
         "examples": [s["vocabulary_slugs"] for s in pool.get(slug, {}).get("sentences", [])]}
        for tier, lists in (("core", ("N5", "N4")), ("n3", ("N3",)))
        for jlpt in lists for slug in reference[jlpt]["grammar"]
    ]
    passages = [
        {"slug": p["slug"], "vocabulary": p["vocabulary_slugs"], "grammar": p["grammar_slugs"]}
        for p in READINGS if f"passage:{p['slug']}" not in draft
    ]
    kanji, radicals, stroke_sources = load_kanji()
    words = load_words(kanji)
    result, dropped = build_ladder(
        kanji, words, grammar, passages,
        {kind: load_overrides(kind) for kind in KINDS},
        {jlpt: reference[jlpt] for jlpt in ("N5", "N4")},
        radicals,
    )
    level_of = {slug: e["level"] for slug, e in result["vocabulary"].items()}
    formal, room, others = moved_past_20(words, level_of, dropped)

    def table(table_id, title, why, rows):
        return {"id": table_id, "title": title, "cols": ["Word", "Meaning", "Level today", "New level", "Why"],
                "rows": [[f"{w['form']}({w['reading']})", w["meaning"], w["level_today"], level_of[w["slug"]], why] for w in rows]}

    late = [f"{w['form']}({w['reading']}) {level_of[w['slug']]}" for w in words
            if w["jlpt"] == 5 and not w["pin"] and level_of[w["slug"]] > n5_latest(w)]
    print(f"  words per level: {' '.join(str(n) for _, n in sorted(Counter(level_of.values()).items()))}")
    print(f"  today's level 1-20 words past 20: {len(room)} give their place to an N5 word, {len(formal)} are formal speech")
    print(f"  N5 words after their latest level: {', '.join(late) or 'none'}")
    for (kind, source), n in sorted(stroke_sources.items()):
        print(f"  {kind} strokes from {source}: {n}")
    for row in result["jlpt_equivalence"]:
        print(f"  {row['jlpt']}: levels {row['first_level']}-{row['last_level']}")

    src = load_sources(Path(BUILD_DIR, "data"))
    level_of_char = {k["form"]: result["kanji"][k["slug"]]["level"] for k in kanji}
    problems = (result["breaches"] + size_problems(level_of)
                + [f"{w['form']}({w['reading']}) was at level {w['level_today']} and is now at {level_of[w['slug']]}" for w in others]
                + final_checks.problems(build(src), src.tagger, result, level_of_char))
    for problem in problems:
        print(f"  problem: {problem}")
    if problems:
        print("ladder.json is not written: correct these problems first")
        return 1
    with open(LADDER_PATH, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write("\n")
    with open(TABLES_PATH, "w", encoding="utf-8") as f:
        json.dump({"tables": [
            table("formal-past-20", "Today's level 1-20 words that wait as formal speech", "formal speech comes from level 20", formal),
            table("n5-room", "Today's level 1-20 words that give their kanji place to an N5 word", "not N5 or N4, and little used", room),
        ]}, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"Wrote {os.path.relpath(LADDER_PATH, CURRICULUM_DIR)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

# curriculum/_build/test_ladder.py
# -*- coding: utf-8 -*-
import json
import os
import sys
import unittest
from collections import Counter
from pathlib import Path
from unittest import mock

BUILD_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BUILD_DIR)

import ladder  # noqa: E402
from levels import load_ladder  # noqa: E402
from wordlist import final_checks, testing  # noqa: E402


# Equal strokes here, so sort_order shows the order of use; STROKES_* vary them.
KANJI = [
    {"slug": "k1", "form": "一", "radicals": ["r1"], "strokes": 1},
    {"slug": "k2", "form": "二", "radicals": ["r1"], "strokes": 1},
    {"slug": "k3", "form": "三", "radicals": ["r2"], "strokes": 1},
    {"slug": "k4", "form": "四", "radicals": ["r3"], "strokes": 1},
    {"slug": "k5", "form": "五", "radicals": ["r2", "r3"], "strokes": 1},
]
RADICALS = [{"slug": f"r{i}", "strokes": 1} for i in range(1, 4)]
SLUG = {k["form"]: k["slug"] for k in KANJI}


def word(form, name=None, **fields):
    """A row of word_list.json with its kanji slugs."""
    return {"slug": name or form, "form": form, "reading": "", "kanji": [SLUG[c] for c in form if c in SLUG], "jlpt": None, "sub_rank": None,
            "pin": None, "soft_pin": False, "place": 1, "wait": None, "formal": False, "register_label": "", "starter": None,
            "first_sentences": False, "level_today": None, "after": None, **fields}


WORDS = [word("一五", jlpt=5), word("一", jlpt=5), word("一", "一b", jlpt=5), word("三", jlpt=5), word("三", "三b", jlpt=5),
         word("かな", jlpt=5), word("二", jlpt=5), word("四五", jlpt=5)]
GRAMMAR = [{"slug": "g1", "tier": "core"}, {"slug": "g2", "tier": "core"}, {"slug": "g3", "tier": "core"}, {"slug": "g4", "tier": "n3"}]
REFERENCE = {"N5": {"kanji": ["k1"], "vocabulary": ["一"], "grammar": ["g1"]}, "N4": {"kanji": ["k2"], "vocabulary": ["二"], "grammar": ["g2"]}}


def build(words=WORDS, passages=(), overrides=None, reference=REFERENCE, kanji=KANJI, radicals=RADICALS, kanji_per_level=(2, 2, 1),
          sizes=None, low=0, high=9):
    with mock.patch.multiple(ladder, KANJI_PER_LEVEL=list(kanji_per_level), LEVEL_SIZES=sizes or {}, LEVEL_MIN=low, LEVEL_MAX=high,
                             REVIEWED_LEVELS=0):
        return ladder.build_ladder(kanji, words, GRAMMAR, passages, overrides or {}, reference, radicals)[0]


def in_level(result, kind, level):
    entries = result[kind]
    return sorted((s for s in entries if entries[s]["level"] == level), key=lambda s: entries[s]["sort_order"])


def with_strokes(items, strokes):
    return [{**item, "strokes": strokes[item["slug"]]} for item in items]


class KanjiOrderTest(unittest.TestCase):
    def order(self, words, sizes, deadlines=None, overrides=None):
        with mock.patch.object(ladder, "KANJI_PER_LEVEL", sizes):
            return ladder.order_kanji(KANJI, words, overrides or {}, deadlines if deadlines is not None else ladder.kanji_deadlines(words, {}))

    def test_the_kanji_that_completes_most_words_goes_first(self):
        # k5 waits in as many words as k3 but completes none of them.
        self.assertEqual(self.order(WORDS, [2, 2, 1]), {"k1": 1, "k3": 1, "k5": 2, "k2": 2, "k4": 3})

    def test_the_n5_words_drive_the_order_before_the_other_words(self):
        words = [word("五", jlpt=5)] + [word("一", f"d{i}") for i in range(3)]
        self.assertEqual(self.order(words, [1, 1, 3])["k5"], 1)

    def test_a_kanji_comes_by_the_earliest_pin_that_needs_it(self):
        words = [word("一", f"d{i}", jlpt=5) for i in range(3)] + [word("四", pin=9), word("四五", pin=4)]
        self.assertEqual(ladder.kanji_deadlines(words, {}), {"k4": 4, "k5": 4})
        got = self.order(words, [1] * 5)
        self.assertLessEqual(max(got["k4"], got["k5"]), 4)

    def test_deadlines_that_do_not_fit_stop_the_build(self):
        words = [word("一二", pin=1), word("三", pin=2)]
        with self.assertRaises(ladder.LadderError) as raised:
            self.order(words, [1, 1, 3])
        self.assertEqual(raised.exception.level, 1)
        self.assertIn("一", str(raised.exception))

    def test_an_override_takes_its_slot(self):
        self.assertEqual(self.order(WORDS, [2, 2, 1], overrides={"k4": 1})["k4"], 1)


class LatestLevelTest(unittest.TestCase):
    def test_the_latest_level_of_an_n5_word(self):
        for fields, level in (({"level_today": 9, "sub_rank": 5000}, 9), ({"level_today": 2, "sub_rank": 10}, 4), ({"sub_rank": 3000}, 16),
                              ({"sub_rank": 3001}, 22), ({"level_today": 40, "sub_rank": 10}, 16), ({}, 22)):
            self.assertEqual(ladder.n5_latest(word("一", jlpt=5, **fields)), level)

    def test_an_n5_word_takes_the_place_of_a_little_used_word_of_today(self):
        # 3 slots up to level 4: the two N5 words need 一 二 三, and today's words need 四 and 五.
        words = [word("一二", jlpt=5, sub_rank=1, level_today=4), word("三", jlpt=5, sub_rank=2, level_today=4),
                 word("四", soft_pin=True, sub_rank=90), word("五", soft_pin=True, sub_rank=80)]
        with mock.patch.multiple(ladder, KANJI_PER_LEVEL=[0, 0, 0, 3, 1, 1], REVIEWED_LEVELS=3, SOFT_PIN_LAST_LEVEL=5):
            level, latest, dropped = ladder.place_kanji(KANJI, words, {})
        self.assertEqual(dropped, ["四"])
        self.assertLessEqual(max(level[k] for k in ("k1", "k2", "k3")), 4)
        self.assertLessEqual(level["k5"], 5)
        self.assertNotIn("四", latest)


class WordPlacementTest(unittest.TestCase):
    def place(self, words, sizes=None, low=0, high=9, kanji=None, latest=None, grammar=None):
        with mock.patch.multiple(ladder, LEVEL_SIZES=sizes or {}, LEVEL_MIN=low, LEVEL_MAX=high):
            return ladder.place_words(words, kanji or {k["slug"]: 1 for k in KANJI}, latest or {}, grammar or {})

    def test_a_word_never_comes_before_its_kanji(self):
        self.assertEqual(self.place([word("一二")], low=1, kanji={"k1": 1, "k2": 3})["一二"], 3)

    def test_a_kana_word_never_comes_before_its_place(self):
        got = self.place([word("かな", place=5), word("一", place=5)], low=1)
        self.assertEqual(got, {"かな": 5, "一": 1})

    def test_the_early_levels_fill_with_n5_then_n4_words(self):
        words = [word("一", "other", place=9), word("一", "n4", jlpt=4, place=9), word("一", "n5", jlpt=5, place=9)]
        got = self.place(words, sizes={4: 1, 5: 1, 6: 1})
        self.assertEqual(sorted(got, key=got.get)[:2], ["n5", "n4"])

    def test_the_first_levels_have_their_exact_size_and_an_apart_item_counts(self):
        words = [word("一", f"w{i}", jlpt=5, place=1 + i // 300) for i in range(600)] + [word("一", "apart", jlpt=None, place=1)]
        with mock.patch.object(ladder, "LEVEL_MIN", 1):
            count = Counter(ladder.place_words(words, {"k1": 1}, {}, {}).values())
        self.assertEqual([count[i] for i in (1, 2, 3)], [45, 70, 90])

    def test_a_level_outside_its_size_is_a_problem(self):
        sizes = {**{lv: n for lv, n in ladder.LEVEL_SIZES.items()}, **{lv: 150 for lv in range(8, 61)}}
        levels = {f"{lv}-{i}": lv for lv, n in sizes.items() for i in range(n)}
        self.assertEqual(ladder.size_problems(levels), [])
        del levels["9-0"]
        self.assertEqual(ladder.size_problems(levels), ["level 9 has 149 words, not 150-170"])

    def test_formal_speech_comes_from_level_20_five_words_a_level(self):
        got = self.place([word("一", f"w{i}", formal=True) for i in range(7)])
        self.assertEqual(Counter(got.values()), {20: 5, 21: 2})

    def test_a_word_waits_for_the_first_word_with_its_spelling(self):
        words = [word("一", "ichi", place=8), word("一", "itsu", after={"slug": "ichi", "placement": "later"})]
        self.assertEqual(self.place(words), {"ichi": 8, "itsu": 9})

    def test_a_word_waits_for_its_level_and_for_its_grammar_point(self):
        words = [word("よう", wait={"grammar": "youni", "why": ""}), word("一", wait={"level": 6, "why": ""})]
        self.assertEqual(self.place(words, grammar={"youni": 14}), {"よう": 14, "一": 6})


class LadderTest(unittest.TestCase):
    def test_a_radical_comes_with_its_first_kanji(self):
        result = build()
        self.assertEqual(in_level(result, "radical", 1), ["r1", "r2"])
        self.assertEqual(result["radical"]["r3"]["level"], 2)

    def test_a_radical_that_no_kanji_uses_is_an_error(self):
        with self.assertRaisesRegex(ValueError, "r4"):
            build(radicals=RADICALS + [{"slug": "r4", "strokes": 1}])

    def test_radicals_and_kanji_sort_by_strokes(self):
        result = build(kanji=with_strokes(KANJI, {"k1": 3, "k2": 4, "k3": 2, "k4": 1, "k5": 4}),
                       radicals=with_strokes(RADICALS, {"r1": 3, "r2": 1, "r3": 2}))
        self.assertEqual(in_level(result, "radical", 1), ["r2", "r1"])
        self.assertEqual(in_level(result, "kanji", 1), ["k3", "k1"])
        self.assertEqual(in_level(result, "kanji", 2), ["k5", "k2"])  # 4 strokes each: the order of use

    def test_a_radical_tie_goes_to_the_radical_with_more_kanji(self):
        kanji = [{**k, "radicals": ["r2"]} if k["slug"] == "k2" else k for k in KANJI]
        self.assertEqual(in_level(build(kanji=kanji), "radical", 1), ["r2", "r1"])

    def test_level_1_starts_with_the_starter_words_and_the_first_sentences(self):
        words = [word("一"), word("か"), word("三", first_sentences=True), word("き", starter=2), word("く", starter=1)]
        result = build(words=words, reference={lv: {**REFERENCE[lv], "vocabulary": ["一"]} for lv in REFERENCE}, kanji_per_level=(5, 0, 0))
        self.assertEqual(in_level(result, "vocabulary", 1), ["く", "き", "三", "か", "一"])
        self.assertEqual((in_level(result, "kanji", 1)[0], in_level(result, "radical", 1)[0]), ("k3", "r2"))

    def test_from_level_4_the_n5_words_lead_their_level(self):
        words = [word("か", place=4), word("一", place=4, jlpt=5), word("か", "か3", place=3, jlpt=4), word("一", "一3", place=3, jlpt=5)]
        with mock.patch.multiple(ladder, KANJI_PER_LEVEL=[5], LEVEL_SIZES={}, LEVEL_MIN=0, LEVEL_MAX=9):
            result, _ = ladder.build_ladder(KANJI, words, GRAMMAR, [], {}, {lv: {**REFERENCE[lv], "vocabulary": ["一"]} for lv in REFERENCE}, RADICALS)
        self.assertEqual(in_level(result, "vocabulary", 4), ["一", "か"])
        self.assertEqual(in_level(result, "vocabulary", 3), ["か3", "一3"])

    def test_a_word_follows_its_last_kanji_of_the_level(self):
        result = build(overrides={"vocabulary": {"一b": 2, "かな": 2, "二": 2}})
        self.assertEqual(in_level(result, "vocabulary", 2)[:2], ["一b", "かな"])

    def test_grammar_keeps_its_order_and_an_override_wins(self):
        self.assertEqual([build()["grammar"][g["slug"]]["level"] for g in GRAMMAR], [1, 7, 14, 21])
        self.assertEqual(build(overrides={"grammar": {"g3": 2}})["grammar"]["g3"]["level"], 2)

    def test_a_passage_comes_with_its_last_word_or_point(self):
        passage = {"slug": "p1", "vocabulary": ["一五", "一"], "grammar": ["g2"]}
        self.assertEqual(build(passages=[passage])["passage"]["p1"]["level"], 7)

    def test_an_override_wins_and_a_breach_is_reported(self):
        result = build(overrides={"kanji": {"k5": 3}, "radical": {"r1": 3}})
        self.assertEqual(result["radical"]["r1"]["level"], 3)
        self.assertTrue(any("k1" in b and "r1" in b for b in result["breaches"]))
        self.assertEqual(build()["breaches"], [])

    def test_an_override_of_an_unknown_item_is_an_error(self):
        with self.assertRaisesRegex(ValueError, "gone"):
            build(overrides={"vocabulary": {"gone": 1}})

    def test_the_jlpt_equivalence_is_the_level_with_90_percent(self):
        words = [word("か", f"v{i}", jlpt=5, place=1 + 2 * i) for i in range(10)]
        reference = {"N5": {"kanji": ["k1"], "vocabulary": [w["slug"] for w in words], "grammar": ["g1"]},
                     "N4": {"kanji": ["k2"], "vocabulary": ["v9"], "grammar": ["g3"]}}
        with mock.patch.object(ladder, "N5_COMMON_LEVEL", 60), mock.patch.object(ladder, "N5_LEVEL", 60):
            result = build(words=words, reference=reference)
        self.assertEqual(result["jlpt_equivalence"], [{"jlpt": "N5", "first_level": 1, "last_level": 17},
                                                      {"jlpt": "N4", "first_level": 18, "last_level": 19}])

    def test_every_level_has_kanji(self):
        self.assertEqual((len(ladder.KANJI_PER_LEVEL), sum(ladder.KANJI_PER_LEVEL)), (60, 2050))
        self.assertEqual(ladder.KANJI_PER_LEVEL[:20], [18, 24, 28] + [30] * 17)


@unittest.skipUnless(testing.HAS_SOURCES, testing.NEEDS_SOURCES)
class RealLadderTest(unittest.TestCase):
    """ladder.json as ladder.py wrote it."""
    @classmethod
    def setUpClass(cls):
        cls.kanji, _, _ = ladder.load_kanji()
        cls.words, cls.ladder = ladder.load_words(cls.kanji), load_ladder()
        cls.level = {s: e["level"] for s, e in cls.ladder["vocabulary"].items()}

    def test_the_levels_equal_the_approved_list(self):
        golden = testing.golden()
        now = {w["slug"] if w["kept"] else f"seq:{w['seq']}": self.level[w["slug"]] for w in self.words}
        first = lambda levels: {k: lv for k, lv in levels.items() if lv <= 3}  # noqa: E731
        self.assertEqual(first(now), first(golden["w_level"]))
        moves = {k: now[k] - lv for k, lv in golden["w_level"].items() if k not in testing.left() and now[k] != lv}
        # The added words (spec §34) move most of the others by one level or two. The rest were free-slot words of levels 19-27.
        self.assertGreater(sum(n == 0 for n in (now[k] - lv for k, lv in golden["w_level"].items() if k in now)), 7000)
        far = {k for k, n in moves.items() if abs(n) > 2}
        self.assertLessEqual(len(far), 115, sorted(far))
        kanji = {k["form"]: self.ladder["kanji"][k["slug"]]["level"] for k in self.kanji}
        self.assertEqual((set(golden["k_level"]) - set(kanji), set(kanji) - set(golden["k_level"])), ({"戴"}, {"愁"}))
        moved = {c for c, lv in golden["k_level"].items() if c in kanji and kanji[c] != lv}
        self.assertEqual({c for c in moved if min(kanji[c], golden["k_level"][c]) <= 20}, set("花連現説良沈鍵"))
        self.assertEqual({c for c in moved if abs(kanji[c] - golden["k_level"][c]) > 5}, set("井韓販玉賀症肝沈胞粘豆戯雌倣"))

    def test_the_sizes_and_the_basic_words(self):
        self.assertEqual(ladder.size_problems(self.level), [])
        n5 = [self.level[w["slug"]] for w in self.words if w["jlpt"] == 5]
        self.assertEqual([round(100 * sum(lv <= last for lv in n5) / len(n5)) for last in (10, 15, 22)], [75, 93, 100])

    def test_todays_early_words_that_move_past_20_are_named(self):
        tables = {t["id"]: t["rows"] for t in json.loads(Path(ladder.TABLES_PATH).read_text(encoding="utf-8"))["tables"]}
        self.assertEqual((len(tables["n5-room"]), len(tables["formal-past-20"])), (27, 11))
        self.assertEqual(ladder.moved_past_20(self.words, self.level, {w["slug"] for w in self.words if f"{w['form']}({w['reading']})" in
                                                                       {r[0] for r in tables["n5-room"]}})[2], [])

    def test_from_level_4_no_word_comes_before_an_n5_word_of_its_level(self):
        order = sorted(self.words, key=lambda w: (self.level[w["slug"]], self.ladder["vocabulary"][w["slug"]]["sort_order"]))
        for a, b in zip(order, order[1:]):
            if self.level[a["slug"]] == self.level[b["slug"]] > 3:
                self.assertFalse(b["jlpt"] == 5 and a["jlpt"] != 5, (a["slug"], b["slug"]))

    def test_levels_1_to_3_equal_the_reviewed_manifest(self):
        manifest = json.loads(final_checks.MANIFEST.read_text(encoding="utf-8"))
        now = final_checks.manifest_items(self.words, self.ladder, {k["form"]: self.ladder["kanji"][k["slug"]]["level"] for k in self.kanji})
        self.assertEqual((len(now), final_checks.manifest_drift(manifest, now)), (205, []))
        self.assertEqual([w["starter"] for w in now[:10]], list(range(1, 11)))
        now[0] = {**now[0], "card": "hi"}
        self.assertEqual(final_checks.manifest_drift(manifest, now), ["reviewed beginner word こんにちは (konnichiwa): card hello / good afternoon -> hi"])

    def test_the_first_sentences_of_level_1_come_before_the_rest(self):
        form = {k["slug"]: k for k in self.kanji}
        first = {k for w in self.words if w["first_sentences"] for k in w["kanji"]}
        for kind, needed in (("kanji", first), ("radical", {r for k in first for r in form[k]["radicals"]})):
            level1 = sorted((s for s, e in self.ladder[kind].items() if e["level"] == 1), key=lambda s: self.ladder[kind][s]["sort_order"])
            needed = needed & set(level1)
            self.assertEqual(set(level1[:len(needed)]), needed, kind)


if __name__ == "__main__":
    unittest.main()

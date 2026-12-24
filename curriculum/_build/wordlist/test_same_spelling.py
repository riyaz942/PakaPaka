# curriculum/_build/wordlist/test_same_spelling.py
# -*- coding: utf-8 -*-
import json
import unittest

from levels import load_ladder
from wordlist import testing
from wordlist.cues import check_cue, load_cues
from wordlist.same_spelling import Group, order_ok, prompt_group, pull_pins


class Book:
    """A pin book with room for every pin."""
    def __init__(self, pins):
        self.pins = dict(pins)

    def fits(self, key, level):
        return True

    def pin(self, key, level, why):
        self.pins[key] = type("P", (), {"level": level})


def pins(**levels):
    return Book({k: type("P", (), {"level": lv}) for k, lv in levels.items()})


class PinTest(unittest.TestCase):
    group = [Group("一日", "together", ["tsuitachi", "ichinichi"], [], {}, {})]

    def test_a_pin_on_the_later_word_pulls_the_first_word(self):
        book = pins(ichinichi=2)
        self.assertEqual(pull_pins(self.group, book), [])
        self.assertEqual(book.pins["tsuitachi"].level, 2)

    def test_a_first_word_that_is_pinned_later_is_a_conflict(self):
        got = pull_pins(self.group, pins(tsuitachi=5, ichinichi=2))
        self.assertEqual(got, ["一日: ichinichi is pinned at 2, but tsuitachi comes first and is pinned at 5"])

    def test_groups_that_share_a_word_are_one_prompt_group(self):
        name, niece, moon = (Group(sp, "later", words, [], {}, {}) for sp, words in (("名", ["na", "mei"]), ("めい", ["mei", "niece"]), ("月", ["tsuki", "gatsu"])))
        want = {"na": "名", "mei": "名", "niece": "名", "tsuki": "月", "gatsu": "月"}
        self.assertEqual(prompt_group([name, moon, niece]), want)
        self.assertEqual({k: v == "月" for k, v in prompt_group([niece, moon, name]).items()}, {k: v == "月" for k, v in want.items()})
        with self.assertRaisesRegex(ValueError, "mei"):  # its answers are shared in one group only
            prompt_group([name, niece._replace(shared=["meaning"])])

    def test_the_order(self):
        self.assertEqual([order_ok("later", 3, lv, False) for lv in (2, 3, 4)], [False, False, True])
        self.assertEqual([order_ok("together", 3, lv, False) for lv in (2, 3)], [False, True])
        self.assertTrue(order_ok("later", 3, 3, True))
        self.assertTrue(order_ok("open", 3, 1, False))


@unittest.skipUnless(testing.HAS_SOURCES and testing.golden(), "needs the sources and the saved state of the approved list")
class RealGroupTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.list = testing.word_list()
        cls.words = {w["slug"]: w for w in cls.list.words}
        cls.groups = {g.spelling: g for g in cls.list.groups}
        cls.level = {s: e["level"] for s, e in load_ladder()["vocabulary"].items()}
        grammar = json.loads((testing.BUILD.parent / "grammar/items.json").read_text(encoding="utf-8"))["items"]
        cls.grammar_level = {g["slug"]: g["level"] for g in grammar}
        cls.cues = load_cues()

    def readings(self, spelling):
        return [self.words[s]["reading"] for s in self.groups[spelling].words]

    def test_the_everyday_reading_comes_first(self):
        self.assertEqual([self.readings(x)[0] for x in ("上", "家", "車", "人")], ["うえ", "いえ", "くるま", "ひと"])
        self.assertIn("coat", self.words[self.groups["コート"].words[0]]["meaning"])
        self.assertEqual((self.groups["所"].placement, self.groups["所"].shared), ("later", []))

    def test_a_kana_word_never_delays_a_word_with_its_sound(self):
        by_name = {f"{w['form']}({w['reading']})": w for w in self.list.words}
        for kana, kanji in (("とじる(とじる)", "閉じる(とじる)"), ("めい(めい)", "名(めい)"), ("いや(いや)", "嫌(いや)"), ("そる(そる)", "反る(そる)"), ("かける(かける)", "掛ける(かける)")):
            with self.subTest(kana):
                self.assertEqual(by_name[kana]["prompt_group"], by_name[kanji]["prompt_group"])
                self.assertNotEqual((by_name[kanji]["after"] or {}).get("slug"), by_name[kana]["slug"])

    def test_the_order_that_the_operator_chose(self):
        for spelling, order in {"管": ["くだ", "かん"], "位": ["くらい", "い"], "己": ["おのれ", "おら"]}.items():
            self.assertEqual((self.groups[spelling].placement, self.readings(spelling)), ("later", order))

    def test_the_approved_levels_keep_the_order(self):
        for g in self.groups.values():
            first = g.words[0]
            for s in g.words[1:]:
                if self.words[s]["form"] == g.spelling:  # 掛ける does not wait for かける
                    self.assertTrue(order_ok(g.placement, self.level[first], self.level[s], bool(self.words[s]["pin"])), g.spelling)

    def check(self, slug, **change):
        cue = {**self.cues[slug], **change}
        return " ".join(check_cue(cue, slug, self.list, testing.tagger(), self.level, self.grammar_level))

    def test_every_written_cue_passes(self):
        self.assertEqual({s: self.check(s) for s in self.cues if self.check(s)}, {})
        self.assertEqual(len(self.cues), 32)

    def test_every_word_of_levels_1_to_3_in_a_group_has_a_cue(self):
        need = {s for g in self.groups.values() if set(g.shared) != {"meaning", "reading"} for s in g.words if self.level[s] <= 3}
        self.assertEqual(need - set(self.cues), set())

    def test_a_cue_that_fails(self):
        self.assertIn("words above", self.check("hon", text="【本】を読む"))
        cup = next(s for s in self.groups["杯"].words if self.words[s]["reading"] == "はい")
        self.assertIn("sounds ぱい", self.check(cup, text="コーヒーを一【杯】", readings={"一杯": "いっぱい"}))
        later = next(s for s in self.groups["後"].words if self.words[s]["reading"] == "あと")
        self.assertIn("changed after its review", self.check(later, text="【後】五分"))
        self.assertIn("reads as", self.check("hon-counter", text="これは【本】です", readings={}))


if __name__ == "__main__":
    unittest.main()

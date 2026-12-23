# curriculum/_build/wordlist/test_beginner.py
# -*- coding: utf-8 -*-
import copy
import json
import unittest

from wordlist import testing
from wordlist.beginner import (check_sentences, layer_pins, load_layer, objective_words, run_negative_cases, SentenceReader,
                               starter_example_check)

KANJI_SLOTS = [18, 24, 28] + [30] * 17
STARTER_EXAMPLES = ["こんにちは。", "こんにちは。はじめまして。", "はじめまして。よろしく。", "ありがとう。", "すみません。", "はい、ありがとう。",
                    "ありがとう。― いいえ。", "はい、そうです。", "ありがとう。さようなら。", "これ、ありがとう。"]


class LayerDataTest(unittest.TestCase):
    layer = load_layer()

    def test_the_starter_words(self):
        self.assertEqual((len(self.layer.starter), self.layer.starter[0], self.layer.starter[-1]), (10, "こんにちは", "これ"))

    def test_the_exact_levels(self):
        exact = self.layer.exact
        self.assertEqual([exact[w] for w in ("これ", "この", "こちら", "こんな", "何(なに)", "ない", "時(じ)")], [1, 2, 3, 4, 2, 2, 2])
        self.assertEqual([w for w in ("一", "二", "三", "四(よん)") if exact[w] == 1], ["一", "二", "三"])

    def test_sixteen_objectives_with_three_sentences_or_more(self):
        self.assertEqual(len(self.layer.objectives), 16)
        self.assertEqual(sum(len(o["sentences"]) for o in self.layer.objectives), 82)
        self.assertTrue(all(len(o["sentences"]) >= 3 for o in self.layer.objectives))

    def test_a_starter_example_uses_only_the_words_before_it(self):
        starter = self.layer.starter
        self.assertIn("よろしく", starter_example_check("はじめまして。よろしく。", 2, starter))
        self.assertIn("何", starter_example_check("これ、何？", 10, starter))
        self.assertEqual({starter_example_check(x, i, starter) for i, x in enumerate(STARTER_EXAMPLES, 1)}, {"ok"})


@unittest.skipUnless(testing.HAS_SOURCES and testing.golden(), "needs the sources and the saved state of the approved list")
class RealLayerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layer, cls.items, cls.golden = load_layer(), testing.items(), testing.golden()
        cls.level = cls.golden["w_level"]
        cls.reader = cls.make_reader(cls.level)
        grammar = json.loads((testing.BUILD.parent / "grammar/items.json").read_text(encoding="utf-8"))["items"]
        cls.grammar_level = {g["slug"]: g["level"] for g in grammar}

    @classmethod
    def make_reader(cls, in_list):
        return SentenceReader(cls.items, testing.tagger(), testing.jlpt_found().words, cls.layer.names, in_list)

    def read(self, text, readings=None):
        return self.reader.read(text, readings or {})

    def forms(self, text, readings=None):
        return [self.items.form(u.key) for u in self.read(text, readings).units if u.key]

    def test_a_sentence_word_is_the_word_a_beginner_knows(self):
        me = next(u.key for u in self.read("私は学生です。").units if u.label == "私")
        self.assertEqual(self.items.reading(me), "わたし")
        self.assertIn("ください", self.forms("コーヒーをください。"))
        self.assertIn("買う", self.forms("本を二冊買いました。", {"二冊": "にさつ"}))
        self.assertNotIn("買い", self.forms("本を二冊買いました。", {"二冊": "にさつ"}))
        self.assertIn("日本", self.forms("日本へ行きます。"))
        self.assertEqual(self.read("山田さんです。").problems, [])

    def test_a_number_with_a_counter_needs_its_reviewed_reading(self):
        self.assertIn("三百円", " ".join(self.read("三百円です。").problems))
        for reading in ("さんびゃくえん", "さん びゃく えん"):
            got = self.read("三百円です。", {"三百円": reading})
            self.assertEqual((self.forms("三百円です。", {"三百円": reading}), got.problems), (["三", "百", "円"], []))
        for text, span, wrong, right in (("三百円です。", "三百円", "さんひゃくえん", "さんびゃくえん"),
                                         ("犬が一匹います。", "一匹", "いちひき", "いっぴき"), ("家族は四人です。", "四人", "しにん", "よにん")):
            self.assertIn(f"the reviewed reading is {right}", " ".join(self.read(text, {span: wrong}).problems))

    def test_the_words_of_the_objectives_equal_the_approved_list(self):
        reader = self.make_reader(set(self.golden["order_before_layer"]) | set(self.items.todays_keys()))
        self.assertEqual(objective_words(self.layer, reader), self.golden["sent_words"])

    def pins(self, slots=KANJI_SLOTS):
        import levels
        reader = self.make_reader(set(self.golden["order_before_layer"]) | set(self.items.todays_keys()))
        return layer_pins(self.layer, reader, slots, levels.load_overrides("vocabulary"))

    def test_the_pins_equal_the_approved_list(self):
        got = self.pins()
        want = {k: lv for k, lv in self.golden["hard"].items() if self.golden["hard_why"][k] != "same spelling"}
        self.assertEqual({k: p.level for k, p in got.pins.items()}, want)
        self.assertEqual({k: p.why for k, p in got.pins.items()}, {k: self.golden["hard_why"][k] for k in want})
        self.assertEqual([s for s in got.skipped if "sentence word" in s], [])

    def test_the_kanji_budget_holds(self):
        got = self.pins([2] * 20)
        self.assertTrue([s for s in got.skipped if "budget" in s])

    def test_every_sentence_passes(self):
        got = check_sentences(self.layer, self.reader, self.level, self.grammar_level)
        self.assertEqual(len(got), 82)
        self.assertEqual([r for r in got if r.words_above or r.grammar_above], [])

    def test_a_late_part_fails_and_a_late_word_is_named(self):
        late = {**self.level, **{self.items.find(f, r, counter=c): 60 for f, r, c in (("百", "ひゃく", False), ("円", "えん", True))}}
        bad = {r.ja: r.words_above for r in check_sentences(self.layer, self.make_reader(late), late, self.grammar_level) if r.words_above}
        self.assertIn("百", bad["三百円です。"])
        self.assertIn("円", bad["三百円です。"])

    def test_the_negative_cases(self):
        self.assertEqual(run_negative_cases(self.layer, self.reader, self.level, self.grammar_level), [])
        broken = copy.copy(self.reader)
        broken.read = lambda text, readings: self.reader.read("はい。", {})  # a check that sees no words must be found
        self.assertTrue(run_negative_cases(self.layer, broken, self.level, self.grammar_level))


if __name__ == "__main__":
    unittest.main()

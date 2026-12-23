# curriculum/_build/wordlist/test_current_words.py
# -*- coding: utf-8 -*-
import unittest
from collections import Counter

from wordlist import testing
from wordlist.baseline import load_baseline
from wordlist.current_words import CurrentWord, display_form, load_current, match_current, merge_kind, review_merges


def word(form, reading, meaning, slug="x", level=1, order=0):
    return CurrentWord(slug, form, reading, meaning, level, order)


class LoadTest(unittest.TestCase):
    def test_words_come_from_the_baseline_in_teaching_order(self):
        words = load_current(load_baseline())
        self.assertEqual(len(words), 9749)
        self.assertEqual([(w.level, w.sort_order) for w in words], sorted((w.level, w.sort_order) for w in words))


@unittest.skipUnless(testing.HAS_SOURCES, testing.NEEDS_SOURCES)
class RealWordsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = testing.index()
        cls.words = load_current(load_baseline())
        cls.by_slug = {w.slug: w for w in cls.words}
        cls.match = match_current(cls.words, cls.index, testing.jlpt_found().words, testing.subtitle_use())

    def seq(self, form, reading, meaning):
        return match_current([word(form, reading, meaning)], self.index, testing.jlpt_found().words, testing.subtitle_use())["x"]

    def kind(self, a, b):
        a, b = word(*a), word(*b)
        return merge_kind(a, b, self.seq(b.form, b.reading, b.meaning), self.index)

    def test_the_meaning_decides_the_entry(self):
        self.assertNotEqual(self.seq("おす", "おす", "male"), self.index.best("押す", "おす"))
        self.assertEqual(self.seq("わた", "わた", "cotton"), self.index.best("綿", "わた"))

    def test_a_suru_verb_takes_the_noun_only_without_an_entry_of_its_own(self):
        self.assertEqual(self.seq("制する", "せいする", "to control"), 1374630)
        self.assertEqual(self.seq("電話する", "でんわする", "to phone"), self.index.best("電話", "でんわ"))

    def test_pairs_that_become_one_item(self):
        for a, b in ((("電話する", "でんわする", "to phone"), ("電話", "でんわ", "telephone")),
                     (("こと", "こと", "thing / matter"), ("事", "こと", "thing (matter)")),
                     (("メガネ", "メガネ", "glasses / eyeglasses / spectacles"), ("眼鏡", "めがね", "glasses")),
                     (("四", "し", "four (alt)"), ("四", "よん", "four"))):
            self.assertEqual(self.kind(a, b), "merge", a[0])

    def test_pairs_that_stay_two_items(self):
        self.assertEqual(self.kind(("十", "とお", "ten (things)"), ("十", "じゅう", "ten")), "reading")
        self.assertEqual(self.kind(("速い", "はやい", "fast"), ("早い", "はやい", "early")), "kanji")
        self.assertEqual(self.kind(("本", "ほん", "long objects (counter)"), ("本", "ほん", "book")), "meaning")
        self.assertEqual(self.kind(("上げる", "あげる", "to raise"), ("あげる", "あげる", "to give (up/out)")), "meaning")

    def test_two_items_of_one_entry_both_survive(self):
        books = [s for s, w in self.by_slug.items() if w.form == "本"]
        self.assertEqual(len(books), 2)
        self.assertEqual(len({self.match[s] for s in books}), 1)

    def test_the_merges_of_the_real_list(self):
        pairs = review_merges(self.words, self.match, self.index)
        kinds = Counter("merge" if p.kind == "merge" else "apart" for p in pairs)
        self.assertTrue(50 <= kinds["merge"] <= 66, kinds)
        for p in pairs:
            a, b = self.by_slug[p.kept], self.by_slug[p.other]
            self.assertLess((a.level, a.sort_order), (b.level, b.sort_order))
        if testing.preview() is None: self.skipTest("the local preview is not on this machine")
        table = next(t for t in testing.preview()["tables"] if t["id"] == "merges")["rows"]
        label = lambda w: f"{w.form} {w.reading}·{w.level}"  # noqa: E731
        got = {(label(self.by_slug[p.other]), label(self.by_slug[p.kept])): p.kind for p in pairs}
        want = {(r[0], r[2]): r[4].split(" (")[0] for r in table}
        self.assertEqual({k: got.get(k) for k in want}, want)


class DisplayTest(unittest.TestCase):
    ENTRY = {"form": "いる", "reading": "いる"}

    def test_a_kept_word_keeps_its_spelling(self):
        self.assertEqual(display_form(word("要る", "いる", "to need"), self.ENTRY, {"要"}), "要る")

    def test_a_kanji_outside_the_set_gives_the_dictionary_spelling(self):
        self.assertEqual(display_form(word("要る", "いる", "to need"), self.ENTRY, {"一"}), "いる")

    def test_a_new_word_has_the_dictionary_spelling(self):
        self.assertEqual(display_form(None, self.ENTRY, {"要"}), "いる")


if __name__ == "__main__":
    unittest.main()

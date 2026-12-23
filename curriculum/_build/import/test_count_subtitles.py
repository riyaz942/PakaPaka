# curriculum/_build/import/test_count_subtitles.py
# -*- coding: utf-8 -*-
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import fugashi  # noqa: E402
import count_subtitles as cs  # noqa: E402

TAGGER = fugashi.Tagger()


def count(*lines, headwords=()):
    return cs.count_lines(lines, TAGGER, set(headwords))


class CountLinesTest(unittest.TestCase):
    def test_pos_splits_adverb_and_auxiliary(self):
        got = count("そうですね。", "雨が降りそうだ。")
        self.assertEqual({pos for (form, _, _, pos) in got if form == "そう"}, {"adv", "adj-na"})

    def test_a_verb_counts_under_its_dictionary_form(self):
        got = count("覚えました。")
        self.assertEqual(got[("覚える", "おぼえる", "覚える", "v")], 1)

    def test_the_lemma_keeps_the_kanji_of_a_kana_token(self):
        self.assertIn("凄い", {lemma for (form, _, lemma, _) in count("すごい。") if form == "すごい"})

    def test_compound_run_counts_as_one(self):
        got = count("日本語を話します。", headwords=["日本語"])
        self.assertEqual([(lemma, pos, n) for (form, _, lemma, pos), n in got.items() if form == "日本語"], [("", "", 1)])

    def test_a_run_ends_in_its_dictionary_form(self):
        got = count("気に入った。", headwords=["気に入る"])
        self.assertEqual([k[0] for k in got if k[3] == ""], ["気に入る"])  # not 気に入っ; unidic reads the parts きにはいる

    def test_particles_names_and_numbers_are_skipped(self):
        got = count("田中さんは水を三つ飲む。")
        self.assertFalse({"を", "は", "田中", "三", "。"} & {k[0] for k in got})

    def test_parts_give_the_same_counts_as_one_run(self):
        lines = ["覚えました。", "", "日本語を話します。", "覚えた。"]
        parts = sum((count(x, headwords=["日本語"]) for x in lines), cs.Counter())
        self.assertEqual(parts, count(*lines, headwords=["日本語"]))


class RowsTest(unittest.TestCase):
    def test_rows_are_in_a_fixed_order(self):
        a = cs.Counter({("b", "b", "", "n"): 2, ("a", "a", "", "n"): 2, ("c", "c", "", "v"): 5})
        self.assertEqual(cs.rows(a), [["c", "c", "", "v", 5], ["a", "a", "", "n", 2], ["b", "b", "", "n", 2]])


if __name__ == "__main__":
    unittest.main()

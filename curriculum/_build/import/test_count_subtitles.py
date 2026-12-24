# curriculum/_build/import/test_count_subtitles.py
# -*- coding: utf-8 -*-
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import fugashi  # noqa: E402
import count_subtitles as cs  # noqa: E402

TAGGER = fugashi.Tagger()


def count(*lines, headwords=()):
    return cs.count_lines(lines, TAGGER, set(headwords))


class NoDictionaryTest(unittest.TestCase):
    def test_it_stops_at_once_and_names_the_command(self):
        with mock.patch.object(cs.sources, "DATA_DIR", "/no/such"), self.assertRaisesRegex(SystemExit, "JMdict_e.gz.*fetch_sources.sh"):
            cs.main("/no/such/ja.txt.gz", "/no/such/out.json")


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
    def test_rows_are_in_the_order_of_first_use(self):
        lines = ["水を飲む。", "覚えた。", "水。"]
        parts = cs.Counter()
        for x in lines:
            parts.update(count(x))
        self.assertEqual([(r[0], r[-1]) for r in cs.rows(parts)], [("水", 2), ("飲む", 1), ("覚える", 1)])
        self.assertEqual(cs.rows(parts), cs.rows(count(*lines)))


if __name__ == "__main__":
    unittest.main()

# curriculum/_build/reports/test_coverage.py
# -*- coding: utf-8 -*-
import json
import os
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]

import coverage  # noqa: E402
from wordlist import testing  # noqa: E402
from wordlist.index import JmdictIndex  # noqa: E402
from wordlist.items import Items  # noqa: E402


def entry(seq, kanji, reading, meaning, pos="noun (common) (futsuumeishi)"):
    return {"seq": seq, "kanji": [{"form": k, "inf": [], "pri": []} for k in kanji], "readings": [{"form": reading, "restr": [], "inf": [], "pri": []}],
            "senses": [{"glosses": [meaning], "pos": [pos], "misc": [], "stagr": [], "stagk": []}]}


INDEX = JmdictIndex([entry(1, ["水"], "みず", "water"), entry(2, [], "も", "also", "particle"), entry(3, ["藻"], "も", "algae"), entry(4, ["居る"], "いる", "to be"),
                     entry(5, ["射る"], "いる", "to shoot"), entry(6, ["魔王"], "まおう", "demon king"), entry(7, ["猫"], "ねこ", "cat")])
ITEMS = Items([], {}, INDEX, set("水藻居射魔王猫"))
USE = Counter({2: 900, 3: 2, 4: 800, 5: 3, 1: 50, 6: 5, 7: 40})
ROWS = "Word,Form,Rank\n藻,も,1\n射る,いる,2\n水,みず,3\n猫,ねこ,4\n魔王,まおう,5\n水,みず,90\n無,む,91\n"


class ExposureTest(unittest.TestCase):
    def test_words_and_whole_sentences(self):
        self.assertEqual(coverage.exposure([["a", "b"], ["a", "c"]], {"a": 1, "b": 5, "c": 6}, 5), (0.75, 0.5))

    def test_a_word_outside_the_list_is_never_taught(self):
        self.assertEqual(coverage.exposure([["a", None]], {"a": 1}, 60), (0.5, 0.0))

    def test_particles_names_and_numbers_do_not_count(self):
        content, _ = coverage.sentence_words("田中さんは水を三つ飲んだ。", testing.tagger(), set())
        self.assertEqual([key[0] for _, key in content if key[0] in ("田中", "は", "を", "三", "だ", "水", "飲む")], ["水", "飲む"])

    def test_a_token_takes_the_earliest_word_that_covers_it(self):
        sentence = ([(0, "日本"), (1, "語")], [(0, 2, "日本語")])
        self.assertEqual(coverage.taught_words([sentence], {"日本": 9, "日本語": 3}.get), [["日本語", "日本語"]])
        self.assertEqual(coverage.taught_words([sentence], {"日本": 2, "日本語": 3}.get), [["日本", "日本語"]])


class AnimeTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "anime.csv"
        self.path.write_text(ROWS, encoding="utf-8")

    def ranked(self):
        return coverage.load_anime_ranks(self.path, ITEMS, USE, testing.tagger())

    def test_ranks_keep_the_first_place_and_the_common_entry(self):
        # も is a particle, not 藻; いる is 居る, not 射る; the second 水 and the unknown 無 are out
        self.assertEqual(self.ranked(), ["seq:4", "seq:1", "seq:7", "seq:6"])

    def test_share_of_the_top_words(self):
        level = {"seq:4": 1, "seq:1": 5, "seq:7": 9}
        self.assertEqual(coverage.anime_share(self.ranked(), level, 5, 4), 0.5)
        self.assertEqual(coverage.anime_share(self.ranked(), level, 5, 2), 1.0)

    def test_the_checked_in_table_holds_shares_only(self):
        table = coverage.anime_table(self.ranked(), {"seq:4": 1}, {"seq:4": 3})
        self.assertFalse([x for x in ("魔王", "水", "猫", "seq:") if x in json.dumps(table, ensure_ascii=False)])
        self.assertIn("CC BY-SA 4.0", table["note"])

    def test_no_file_no_numbers(self):
        self.assertIn("not run: jiten_anime_freq.csv is missing", coverage.anime_table(None, {}, {})["note"])


class ReportTest(unittest.TestCase):
    def test_a_second_run_replaces_its_tables(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "report.json"
            path.write_text(json.dumps({"tables": [{"id": "merges", "rows": []}, {"id": "exposure", "rows": ["old"]}]}))
            coverage.append_tables([{"id": "exposure", "rows": ["new"]}], path)
            self.assertEqual(json.loads(path.read_text())["tables"], [{"id": "merges", "rows": []}, {"id": "exposure", "rows": ["new"]}])

    def test_the_title_and_the_note(self):
        table = coverage.exposure_table([["a"]], [["a"]], {"a": 1}, {"a": 9})
        self.assertIn("Content-word exposure", table["title"])
        self.assertIn("not comprehension", table["note"])
        self.assertEqual(table["rows"][0], [5, "100%", "0%", "100%", "0%"])


if __name__ == "__main__":
    unittest.main()

# curriculum/_build/wordlist/test_subtitles.py
# -*- coding: utf-8 -*-
import json
import tempfile
import unittest
from pathlib import Path

from wordlist import testing
from wordlist.subtitles import load_use, token_entry


@unittest.skipUnless(testing.HAS_SOURCES, testing.NEEDS_SOURCES)
class SubtitleTest(unittest.TestCase):
    def test_a_kana_token_means_the_word_of_its_lemma(self):
        index = testing.index()
        self.assertEqual(index.entry(token_entry("すごい", "すごい", "凄い", index))["kanji"][0]["form"], "凄い")
        self.assertEqual(index.entry(token_entry("気に入る", "きにはいる", "", index))["form"], "気に入る")

    def test_equal_counts_keep_the_order_of_first_use(self):
        index = testing.index()
        rows = [["魚", "さかな", "魚", "n", 1], ["水", "みず", "水", "n", 1], ["水", "みず", "水", "suf", 2], ["肉", "にく", "肉", "n", 1]]
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "counts.json"
            path.write_text(json.dumps(rows))
            got = [(index.entry(s)["form"], n) for s, n in load_use(index, path).most_common()]
        self.assertEqual(got, [("水", 3), ("魚", 1), ("肉", 1)])


if __name__ == "__main__":
    unittest.main()

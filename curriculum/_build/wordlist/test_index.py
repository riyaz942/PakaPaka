# curriculum/_build/wordlist/test_index.py
# -*- coding: utf-8 -*-
import unittest

from wordlist.index import JmdictIndex


def entry(seq, kanji, readings, senses, pri=True, restr=()):
    return {"seq": seq,
            "kanji": [{"form": k, "pri": ["ichi1"] if pri else [], "inf": []} for k in kanji],
            "readings": [{"form": r, "pri": [], "restr": list(restr), "inf": []} for r in readings],
            "senses": [{"glosses": g, "pos": ["noun"], "misc": m, "stagr": s} for g, m, s in senses]}


KANA = "word usually written using kana alone"
ENTRIES = [
    entry(1, ["十"], ["じゅう", "とお"], [(["ten"], [], []), (["ten years of age"], [], ["とお"])]),
    entry(2, ["蕎麦"], ["そば"], [(["soba"], [KANA], [])], pri=False),
    entry(3, ["側"], ["そば"], [(["near", "beside"], [], [])]),
    entry(4, ["ＯＵＴ"], ["アウト"], [(["out (of a ball)"], [], [])]),
]


class IndexTest(unittest.TestCase):
    def setUp(self):
        self.index = JmdictIndex(ENTRIES)

    def test_a_sense_for_one_reading_only(self):
        self.assertEqual([i for i, _ in self.index.senses(1, "とお")], [0, 1])
        self.assertEqual([i for i, _ in self.index.senses(1, "じゅう")], [0])
        self.assertEqual([i for i, _ in self.index.senses(3, "そば")], [0])

    def test_the_key_finds_each_entry_and_the_common_one_comes_first(self):
        self.assertEqual([e["seq"] for e in self.index.by_key("そば", "そば")], [2, 3])
        self.assertEqual(self.index.best("そば", "そば"), 3)
        self.assertEqual(self.index.by_form("十"), 1)
        self.assertIsNone(self.index.by_form("犬"))

    def test_the_displayed_spelling(self):
        self.assertEqual([self.index.word(s)["form"] for s in (1, 2, 3, 4)], ["十", "そば", "側", "アウト"])


if __name__ == "__main__":
    unittest.main()

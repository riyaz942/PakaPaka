# curriculum/_build/import/test_build_skeleton.py
# -*- coding: utf-8 -*-
import json
import os
import sys
import unittest
from pathlib import Path

IMPORT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [IMPORT_DIR, os.path.dirname(IMPORT_DIR)]

import build_skeleton as bs  # noqa: E402


def kanji(freq=None, grade=None):
    return {"freq": freq, "grade": grade, "meanings": ["x"], "onyomi": [], "kunyomi": [], "jlpt": None}


class SelectCorpusTest(unittest.TestCase):
    KANJIDIC = {"水": kanji(3, 1), "火": kanji(1, 1), "木": kanji(2, 1), "嘘": kanji(), "伊": kanji(1, 9), "璽": kanji(None, 8)}

    def test_a_required_kanji_is_always_in(self):
        self.assertEqual(bs.select_corpus(self.KANJIDIC, {"嘘"}, 3), ["嘘", "火", "木"])

    def test_a_kanji_that_is_not_joyo_comes_only_when_required(self):
        self.assertNotIn("伊", bs.select_corpus(self.KANJIDIC, set(), 4))

    def test_too_many_required_kanji_stop_the_build(self):
        with self.assertRaises(SystemExit):
            bs.select_corpus(self.KANJIDIC, {"嘘", "水"}, 1)


class SkeletonFileTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        read = lambda name: json.loads(Path(bs.BUILD_DIR, name).read_text(encoding="utf-8"))  # noqa: E731
        cls.skeleton, cls.words = read("skeleton.json"), read("word_list.json")["words"]
        cls.kanji = {k["char"] for k in cls.skeleton["kanji"]} | bs.authored_chars()

    def test_every_kanji_of_the_word_list_is_taught(self):
        used = {c for w in self.words for c in w["form"] if bs.is_kanji_char(c)}
        self.assertEqual(used - self.kanji, set())
        self.assertEqual(len(self.kanji), bs.CORPUS_SIZE)

    def test_a_kanji_keeps_its_slug_and_a_new_one_takes_an_unused_slug(self):
        from wordlist.baseline import load_baseline
        today = {i["form"]: i["slug"] for i in load_baseline().items if i["kind"] == "kanji"}
        slugs = {k["char"]: k["slug"] for k in self.skeleton["kanji"]}
        self.assertEqual({c for c, s in slugs.items() if c in today and today[c] != s}, set())
        self.assertFalse({s for c, s in slugs.items() if c not in today} & set(today.values()))
        self.assertEqual((len(set(today) - self.kanji), len(self.kanji - set(today))), (53, 103))


if __name__ == "__main__":
    unittest.main()

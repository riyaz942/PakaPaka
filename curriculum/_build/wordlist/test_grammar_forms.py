# curriculum/_build/wordlist/test_grammar_forms.py
# -*- coding: utf-8 -*-
import unittest
from pathlib import Path

from wordlist.grammar_forms import grammar_form

DATA = Path(__file__).resolve().parents[1] / "data"


@unittest.skipUnless((DATA / "JMdict_e.gz").exists(), "needs fetch_sources.sh")
class GrammarFormTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import fugashi
        from wordlist.index import JmdictIndex
        cls.index, cls.tagger = JmdictIndex(), fugashi.Tagger()

    def form(self, spelling, reading=None, gloss=None, listed=False, named=False):
        found = self.index.by_key(spelling, reading or spelling)
        entry = next(e for e in found if gloss is None or gloss in " ".join(g for _, g in self.index.senses(e["seq"], "")))
        return grammar_form(entry["seq"], self.index, self.tagger, listed=listed, named=named)

    def test_grammar_is_not_a_word(self):
        self.assertEqual(self.form("話せる", "はなせる"), "potential form")
        self.assertEqual(self.form("みたい"), "affix")
        self.assertEqual(self.form("が", gloss="indicates the subject"), "particle or auxiliary")

    def test_a_phrase_stays_only_when_a_list_names_it(self):
        self.assertEqual(self.form("何も", "なにも"), "phrase")
        self.assertIsNone(self.form("何も", "なにも", listed=True))
        self.assertIsNone(self.form("何も", "なにも", named=True))

    def test_words_that_look_like_grammar(self):
        self.assertIsNone(self.form("こんにちは"))  # an interjection
        self.assertIsNone(self.form("そう", gloss="in that way"))


if __name__ == "__main__":
    unittest.main()

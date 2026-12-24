# curriculum/_build/wordlist/test_answers.py
# -*- coding: utf-8 -*-
import unittest

from wordlist.answers import app_takes, more, parts


class PartsTest(unittest.TestCase):
    def test_a_note_in_brackets_is_no_part_of_the_answer(self):
        self.assertEqual(parts("still (not yet) / to look at; to view"), ["still", "to look at", "to view"])
        self.assertEqual(parts("mandarin (esp. the satsuma (Citrus unshiu))"), ["mandarin"])

    def test_a_bracket_with_no_partner_is_not_kept(self):
        self.assertEqual(parts("lady (of high social status; e.g. scholar, artist)"), ["lady"])
        self.assertEqual((parts("lady (of high social status"), parts("e.g. scholar, politician)")), (["lady"], []))

    def test_dots_at_the_edge_mark_another_word(self):
        self.assertEqual(parts("… or more / that's all"), ["or more", "that's all"])
        self.assertEqual(parts("bound for ... / what ...! / well, ..."), ["bound for", "what", "well"])

    def test_dots_in_the_middle_are_never_dropped(self):
        self.assertEqual(parts("from ... onward / both ... and"), ["from ... onward", "both ... and"])
        self.assertEqual(parts("either ... or ..."), ["either ... or"])

    def test_a_fraction_is_one_answer(self):
        self.assertEqual(parts("1/10 sen/bu"), ["1/10 sen", "bu"])


class AppTest(unittest.TestCase):
    """The same results as normalizeMeaning and deriveMeaningCandidates of the app."""

    def test_the_app_reads_the_parts_of_a_card_and_keeps_the_dots(self):
        self.assertEqual(app_takes("to see (a film) / Watch!"), {"to see (a film) / watch", "to see / watch", "to see (a film)", "to see", "watch"})
        self.assertNotIn("bound for", app_takes("the way there / bound for ..."))
        self.assertNotIn("or more", app_takes("… or more"))


class MoreTest(unittest.TestCase):
    def test_each_stored_text_holds_one_answer(self):
        self.assertEqual(more("to see / watch", ["to look at; to view", "to see"]), ["to look at", "to view", "to watch"])
        self.assertEqual(more("still (not yet)", ["still", "yet (with a negative)"]), ["yet"])

    def test_the_text_without_its_edge_dots_is_stored(self):
        self.assertEqual(more("… or less / … or fewer", ["not more than"]), ["not more than", "or less", "or fewer"])

    def test_a_fragment_with_a_gap_is_not_an_answer(self):
        self.assertFalse({"from onward", "both and", "either or"} & {*more("from ... onward / since", []), *more("both ... and", []), *more("or / either ... or ...", [])})

    def test_optional_words_in_brackets_may_be_typed(self):
        self.assertEqual(more("(my) father", []), ["my father"])
        self.assertEqual(more("to wake (someone) up", []), ["to wake someone up"])
        self.assertEqual(more("taking (someone) away (to the police)", []), ["taking someone away"])
        for note in ("to wear (a hat)", "that (+ noun) over there", "(first, second) period"):
            self.assertEqual(more(note, []), [])
        self.assertEqual(more("mandarin (esp. the satsuma (Citrus unshiu))", []), ["mandarin"])

    def test_a_suffix_may_be_typed_without_its_hyphen(self):
        self.assertEqual(more("-th (ordinal number)", ["nth"]), ["nth", "th"])

    def test_a_rejected_answer_never_comes_back(self):
        self.assertEqual(more("a touch of / slightly (suffix)", ["-like", "-looking"], ["looking"]), ["-like", "-looking", "like"])

    def test_an_answer_that_the_app_takes_already_is_not_stored(self):
        self.assertEqual(more("oh!", ["Oh", "ah!", "ah"]), ["ah!"])


if __name__ == "__main__":
    unittest.main()

"""One work list for all lanes. The tests change the real content in memory, so they stay true while the content grows."""
import copy
import unittest
from unittest import mock

from generate_content import generate_examples, generate_mnemonics, generate_pool, lane_remaining, reviews, tatoeba, worklist

REAL = {lane: reviews.entries(lane) for lane in reviews.LANES}
GOOD = {"japanese": "これは本です。", "english": "This is a book.", "vocabulary_slugs": ["kore", "hon"]}
BAD = {"japanese": "毎日本を読みます。", "english": "I read a book every day.", "vocabulary_slugs": ["hon"]}


def story(**more):
    return {"mnemonic_text": "A <radical>x</radical>.", "_meta": {"review_status": "draft"}, **more}


class WorklistTest(unittest.TestCase):
    def setUp(self):
        self.now = copy.deepcopy(REAL)
        self.records = {}
        for patch in (mock.patch.object(reviews, "entries", side_effect=lambda lane: self.now[lane]), mock.patch.object(reviews, "load", side_effect=lambda: self.records),
                      mock.patch.object(tatoeba, "style_anchors", return_value=[])):  # only prompts need them, and the file is large
            patch.start()
            self.addCleanup(patch.stop)

    def why(self, lane, slug, level):
        return worklist.open_items(lane, [level]).get(slug, [])

    def reads(self, who, lane, slug, **more):
        self.records[f"{lane}:{slug}"] = {who: {"by": who, "on": "", "text": reviews.fingerprint(reviews.content(lane, self.now[lane][slug])), **more}}

    def test_a_story_is_missing_flagged_or_done(self):
        for entry, reason in (({}, "no story"), (story(_meta={"review_status": "flagged_for_rewrite"}), "flagged"), (story(), None)):
            self.now["radical"]["hito"] = entry
            got = self.why("radical", "hito", worklist.level_of("radical", "hito"))
            with self.subTest(reason=reason):
                self.assertEqual([r.split(":")[0] for r in got], [reason] if reason else [])

    def test_only_unreviewed_word_drafts_reopen_for_redundant_wording(self):
        lane, slug = "vocab", "watashi"
        self.now[lane][slug] = {"meaning_mnemonic": "They are exactly the same, so they mean the same thing.",
                                "_meta": {"review_status": "draft"}}
        level = worklist.level_of(lane, slug)
        self.assertTrue(any("repeats the same claim" in e for e in self.why(lane, slug, level)))
        for who in ("ai", "human"):
            self.reads(who, lane, slug, errors=[])
            self.assertFalse(any("repeats the same claim" in e for e in self.why(lane, slug, level)))

    def test_an_error_of_the_review_opens_the_item_until_the_text_changes(self):
        self.now["radical"]["hito"], level = story(), worklist.level_of("radical", "hito")
        self.reads("ai", "radical", "hito", errors=[{"code": "M", "quote": "x", "fix": "y"}])
        self.assertIn("M: x -> y", self.why("radical", "hito", level)[0])
        self.now["radical"]["hito"] = story(mnemonic_text="A <radical>better</radical> story.")
        self.assertEqual(self.why("radical", "hito", level), [])

    def test_a_set_with_one_bad_sentence_is_open_and_a_repaired_one_is_not(self):
        self.now["examples"]["hon"] = {"example_sentences": [GOOD, BAD], "_meta": {"review_status": "reviewed"}}
        self.assertEqual(len(self.why("examples", "hon", 1)), 1)
        self.now["examples"]["hon"]["example_sentences"] = [GOOD]
        self.assertEqual(self.why("examples", "hon", 1), [])

    def test_a_run_that_stopped_before_generate_py_is_seen(self):
        """The lanes write the content files; items.json still has the old text. The list reads the content files."""
        self.now["examples"]["hon"] = {"example_sentences": [GOOD, {**GOOD, "japanese": "本ですか。"}], "_meta": {"review_status": "draft"}}
        self.assertNotIn("hon", worklist.open_slugs("examples", [1]))
        kanji, level = "meet", worklist.level_of("kanji", "meet")
        self.now["kanji"][kanji] = {"meaning_mnemonic": "An old <radical>story</radical>.", "_meta": {"review_status": "flagged_for_rewrite"}}
        self.assertIn(kanji, worklist.open_slugs("kanji", [level]))
        parts = worklist.marks_data().parts[kanji]
        self.now["kanji"][kanji] = {"meaning_mnemonic": " ".join(f"<radical>{p['meaning']}</radical>" for p in parts) + f" <kanji>{worklist.item('kanji', kanji)['meaning']}</kanji>",
                                    "_meta": {"review_status": "draft"}}
        self.assertNotIn(kanji, worklist.open_slugs("kanji", [level]))

    def test_the_gate_of_each_lane_refuses_the_text_of_an_open_item(self):
        """Else the lane writes the text, the item stays open, and the runner pays for the same item again and again."""
        gates = {"pool": generate_pool.entry_errors, "examples": lambda slug, e: generate_examples.entry_errors("vocab", slug, e)}
        for lane in ("radical", "kanji", "vocab", "grammar", "examples", "pool"):
            gate = gates.get(lane) or (lambda slug, e, lane=lane: generate_mnemonics.entry_errors(lane, slug, e))
            for slug in worklist.open_slugs(lane, [1, 2]):
                entry = self.now[lane].get(slug)
                if reviews.content(lane, entry):
                    with self.subTest(lane=lane, slug=slug):
                        self.assertTrue(gate(slug, entry))

    def test_a_flagged_text_does_not_pass_the_gate_again(self):
        for lane, slug, gate in (("pool", "wa-topic", generate_pool.entry_errors), ("vocab", "hon", lambda s, e: generate_mnemonics.entry_errors("vocab", s, e)),
                                 ("examples", "sensei", lambda s, e: generate_examples.entry_errors("vocab", s, e))):
            self.now[lane][slug]["_meta"] = {"review_status": "flagged_for_rewrite"}
            with self.subTest(lane=lane):
                self.assertTrue(any("flagged" in e for e in gate(slug, self.now[lane][slug])))

    def test_an_error_and_a_flag_of_a_whole_set_open_every_sentence(self):
        two = {**GOOD, "japanese": "本ですか。", "english": "Is it a book?"}
        self.now["examples"]["hon"] = {"example_sentences": [GOOD, two], "_meta": {"review_status": "flagged_for_rewrite"}}
        self.reads("ai", "examples", "hon", errors=[{"code": "N", "quote": "a book?", "fix": "x"}])
        self.assertEqual(len(self.why("examples", "hon", 1)), 2)
        self.now["examples"]["hon"]["_meta"] = {"review_status": "draft"}
        self.assertEqual(len(self.why("examples", "hon", 1)), 1)

    def test_a_quote_with_other_spaces_still_opens_the_set(self):
        self.now["examples"]["hon"] = {"example_sentences": [GOOD], "_meta": {"review_status": "draft"}}
        for quote in ("This  is a book.", "これは 本です。", "not in the set"):
            self.reads("ai", "examples", "hon", errors=[{"code": "N", "quote": quote, "fix": "x"}])
            with self.subTest(quote=quote):
                self.assertEqual(len(self.why("examples", "hon", 1)), 1)

    def test_the_slugs_come_in_ladder_order(self):
        slugs = worklist.open_slugs("examples", [2, 1])
        self.assertEqual(slugs, sorted(slugs, key=lambda s: (worklist.level_of("examples", s), worklist.item("examples", s)["sort_order"])))

    def test_the_lane_counts_the_same_items(self):
        for workflow, kind, lane in (("radical-kanji-vocab-mnemonic", "kanji", "kanji"), ("radical-kanji-vocab-mnemonic", "vocab", "vocab"),
                                     ("example-sentences", "vocab", "examples"), ("grammar-pool", None, "pool")):
            with self.subTest(lane=lane):
                self.assertEqual(lane_remaining.COUNTERS[workflow](1, kind), len(worklist.open_slugs(lane, [1])))

    def test_reviews_that_are_missing(self):
        self.now["radical"]["hito"], level = story(), worklist.level_of("radical", "hito")
        self.assertIn("hito", worklist.unread("radical", [level]))
        self.assertIn("hito", worklist.unread("radical", [level], human=True))
        self.reads("ai", "radical", "hito")
        self.assertNotIn("hito", worklist.unread("radical", [level]))
        self.assertIn("hito", worklist.unread("radical", [level], human=True))
        self.reads("human", "radical", "hito")
        self.assertNotIn("hito", worklist.unread("radical", [level], human=True))


if __name__ == "__main__":
    unittest.main()

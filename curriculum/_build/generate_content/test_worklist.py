"""One work list for all lanes. The tests change the real content in memory, so they stay true while the content grows."""
import copy
import unittest
from unittest import mock

from generate_content import lane_remaining, reviews, worklist

REAL = {lane: reviews.entries(lane) for lane in reviews.LANES}
GOOD = {"japanese": "これは本です。", "english": "This is a book.", "vocabulary_slugs": ["kore", "hon"]}
BAD = {"japanese": "毎日本を読みます。", "english": "I read a book every day.", "vocabulary_slugs": ["hon"]}


def story(**more):
    return {"mnemonic_text": "A <radical>x</radical>.", "_meta": {"review_status": "draft"}, **more}


class WorklistTest(unittest.TestCase):
    def setUp(self):
        self.now = copy.deepcopy(REAL)
        self.records = {}
        for patch in (mock.patch.object(reviews, "entries", side_effect=lambda lane: self.now[lane]), mock.patch.object(reviews, "load", side_effect=lambda: self.records)):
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
        kanji = next(s for s in worklist.open_slugs("kanji", range(1, 11)) if self.now["kanji"][s].get("meaning_mnemonic"))
        level = worklist.level_of("kanji", kanji)
        parts = worklist.marks_data().parts[kanji]
        self.now["kanji"][kanji] = {"meaning_mnemonic": " ".join(f"<radical>{p['meaning']}</radical>" for p in parts) + f" <kanji>{worklist.item('kanji', kanji)['meaning']}</kanji>",
                                    "_meta": {"review_status": "draft"}}
        self.assertNotIn(kanji, worklist.open_slugs("kanji", [level]))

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

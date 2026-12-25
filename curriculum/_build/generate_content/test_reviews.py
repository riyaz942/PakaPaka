"""Who read which text, and the end of a review when the text changes."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import generate
from generate_content import reviews

STORY = {"meaning_mnemonic": "A <kanji>tree</kanji>.", "reading_mnemonic": "「き」 \"key\"\n", "_meta": {"review_status": "reviewed"}}
#: web/server/curriculum/reviewRecords.test.ts has the same story and the same number.
STORY_FINGERPRINT = "0810f2c4637f9378"
#: The same there, for {"body": "The body.", "caution_notes": ["Say wa, not ha."]}.
LESSON_FINGERPRINT = "c9cec3ca5b261bdd"


class ReviewsTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        patch = mock.patch.object(reviews, "RECORDS", Path(folder.name) / "review_records.json")
        patch.start()
        self.addCleanup(patch.stop)

    def human(self, key, lane, entry):
        reviews.write({**reviews.load(), key: {"human": {"by": "operator", "on": "2026-12-25", "text": reviews.fingerprint(reviews.content(lane, entry))}}})

    def test_the_fingerprint_is_the_one_of_studio(self):
        self.assertEqual(reviews.fingerprint(reviews.content("kanji", STORY)), STORY_FINGERPRINT)

    def test_links_and_meta_are_not_text(self):
        a = [{"japanese": "本です。", "english": "It is a book.", "vocabulary_slugs": ["hon"]}]
        b = [{"japanese": "本です。", "english": "It is a book.", "vocabulary_slugs": ["hon", "desu"]}]
        self.assertEqual(reviews.fingerprint(a), reviews.fingerprint(b))
        self.assertEqual(reviews.content("kanji", STORY), {k: v for k, v in STORY.items() if k != "_meta"})

    def test_reviewed_counts_only_while_the_text_is_the_one_that_a_human_read(self):
        self.assertEqual(reviews.status("kanji", "ki", STORY), "draft")  # no record of a human
        self.human("kanji:ki", "kanji", STORY)
        self.assertEqual(reviews.status("kanji", "ki", STORY), "reviewed")
        self.assertEqual(reviews.status("kanji", "ki", {**STORY, "meaning_mnemonic": "Another <kanji>tree</kanji>."}), "draft")

    def test_an_ai_review_never_makes_a_text_reviewed(self):
        draft = {**STORY, "_meta": {"review_status": "draft"}}
        reviews.record_ai([("kanji", "ki", draft, [])], "claude")
        self.assertEqual(reviews.status("kanji", "ki", draft), "draft")
        self.assertEqual(reviews.status("kanji", "ki", STORY), "draft")
        self.assertTrue(reviews.ai_read("kanji", "ki", draft))
        self.assertFalse(reviews.human_read("kanji", "ki", draft))

    def test_an_error_of_the_ai_review_lasts_until_the_text_changes(self):
        draft, error = {**STORY, "_meta": {"review_status": "draft"}}, {"code": "M", "quote": "A", "fix": "B"}
        reviews.record_ai([("kanji", "ki", draft, [error])], "claude")
        self.assertEqual((reviews.errors("kanji", "ki", draft), reviews.status("kanji", "ki", draft)), ([error], "flagged_for_rewrite"))
        new = {**draft, "meaning_mnemonic": "New."}
        self.assertEqual((reviews.errors("kanji", "ki", new), reviews.status("kanji", "ki", new), reviews.ai_read("kanji", "ki", new)), ([], "draft", False))

    def test_an_ai_error_does_not_overrule_a_human(self):
        self.human("kanji:ki", "kanji", STORY)
        reviews.record_ai([("kanji", "ki", STORY, [{"code": "M", "quote": "A", "fix": "B"}])], "claude")
        self.assertEqual(reviews.status("kanji", "ki", STORY), "reviewed")
        self.assertTrue(reviews.human_read("kanji", "ki", STORY))

    def test_the_notes_of_a_lesson_are_a_part_of_its_text(self):
        lesson = reviews.lesson_entry({"review_status": "reviewed", "caution_notes": ["Say wa, not ha."]}, "\nThe body.\n")
        self.assertEqual(reviews.fingerprint(reviews.content("lesson", lesson)), LESSON_FINGERPRINT)
        self.human("lesson:wa", "lesson", lesson)
        self.assertEqual(reviews.status("lesson", "wa", lesson), "reviewed")
        self.assertEqual(reviews.status("lesson", "wa", {**lesson, "caution_notes": ["Say ha, not wa."]}), "draft")

    def test_the_same_text_is_no_repair_of_a_flag_or_of_an_error(self):
        flagged, new = {**STORY, "_meta": {"review_status": "flagged_for_rewrite"}}, {**STORY, "meaning_mnemonic": "New."}
        same = {k: v for k, v in STORY.items() if k != "_meta"}
        self.assertEqual(len(reviews.unrepaired("kanji", "ki", flagged, same)), 1)
        self.assertEqual(reviews.unrepaired("kanji", "ki", flagged, new), [])
        draft = {**STORY, "_meta": {"review_status": "draft"}}
        reviews.record_ai([("kanji", "ki", draft, [{"code": "M", "quote": "A tree", "fix": "B"}])], "claude")
        self.assertEqual(len(reviews.unrepaired("kanji", "ki", draft, {**same, "reading_mnemonic": "New."})), 1)
        self.assertEqual(reviews.unrepaired("kanji", "ki", draft, new), [])
        self.assertEqual(reviews.unrepaired("kanji", "ki", {**draft, "meaning_mnemonic": "Old."}, same), [])  # no flag and no error

    def test_the_build_writes_the_status_that_counts(self):
        self.assertEqual(generate._sidecar_meta(STORY, "kanji", "ki"), {"review_status": "draft"})
        self.human("kanji:ki", "kanji", STORY)
        self.assertEqual(generate._sidecar_meta(STORY, "kanji", "ki"), {"review_status": "reviewed"})

    def test_the_file_has_one_line_for_each_record(self):
        self.human("kanji:ki", "kanji", STORY)
        text = reviews.RECORDS.read_text(encoding="utf-8")
        self.assertEqual(len(text.splitlines()), 4)  # { _about, the record, }
        self.assertEqual(set(json.loads(text)), {"_about", "kanji:ki"})


class RealRecordsTest(unittest.TestCase):
    def test_no_agent_is_named_as_a_human(self):
        self.assertEqual({r["human"]["by"] for r in reviews.load().values() if "human" in r}, {"operator"})

    def test_every_reviewed_text_has_the_record_of_its_reader(self):
        wrong = [f"{lane}:{slug}" for lane in reviews.LANES for slug, entry in reviews.entries(lane).items()
                 if reviews.stated(lane, entry) == "reviewed" and not reviews.human_read(lane, slug, entry)]
        self.assertEqual(wrong, [])


if __name__ == "__main__":
    unittest.main()

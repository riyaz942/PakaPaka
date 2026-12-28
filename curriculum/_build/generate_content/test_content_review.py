"""The independent review: what it reads, which replies it takes, and what it records."""
import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from generate_content import content_review as cr
from generate_content import lane_remaining, reviews, worklist

REAL = {lane: reviews.entries(lane) for lane in reviews.LANES}


class ContentReviewTest(unittest.TestCase):
    """Level 1 with three radical stories that nobody read; all other texts of the level count as read."""

    def setUp(self):
        self.now, self.records = copy.deepcopy(REAL), {}
        first = [s for s in worklist._items("radical") if worklist.level_of("radical", s) == 1]
        for slug in first:
            self.now["radical"][slug] = {"mnemonic_text": f"A <radical>{slug}</radical> story.", "_meta": {"review_status": "draft"}}
        self.slugs = first[:3]
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        for patch in (mock.patch.object(reviews, "entries", side_effect=lambda lane: self.now[lane]), mock.patch.object(reviews, "load", side_effect=lambda: self.records),
                      mock.patch.object(reviews, "write", side_effect=self.records.update), mock.patch.object(cr, "WEB_DIR", Path(tmp.name)),
                      mock.patch.object(worklist, "open_items", side_effect=lambda lane, _levels: {self.slugs[2]: ["flagged"]} if lane == "radical" else {})):
            patch.start()
            self.addCleanup(patch.stop)
        for lane in reviews.LANES:
            for slug, entry in self.now[lane].items():
                if reviews.content(lane, entry) and slug not in self.slugs:
                    self.records[f"{lane}:{slug}"] = {"human": {"by": "operator", "on": "", "text": reviews.fingerprint(reviews.content(lane, entry))}}

    def reply(self, *rows):
        path = cr.write_prompt([1], None, 20)
        self.assertIsNotNone(path)
        reply = path.with_name(path.name.replace(".prompt.md", ".reply.md"))
        reply.write_text("```json\n" + json.dumps({"items": list(rows)}) + "\n```\n", encoding="utf-8")
        return reply

    def row(self, n, *errors):
        return {"id": f"radical:{self.slugs[n]}", "errors": list(errors)}

    def test_it_reads_the_texts_that_nobody_read_and_that_are_not_open(self):
        self.assertEqual(cr.waiting([1]), [("radical", self.slugs[0]), ("radical", self.slugs[1])])
        self.assertEqual(lane_remaining.COUNTERS["content-review"](1, None), 2)
        self.assertEqual(lane_remaining.COUNTERS["content-review"](1, "kanji"), 0)
        text = cr.write_prompt([1], None, 1).read_text(encoding="utf-8")
        self.assertIn(f"radical:{self.slugs[0]}", text)
        self.assertNotIn(f"radical:{self.slugs[1]}", text)

    def test_a_text_with_no_error_gets_an_ai_record_and_never_a_human_one(self):
        reply = self.reply(self.row(0), self.row(1))
        cr.ingest(reply, "some-model")
        for slug in self.slugs[:2]:
            entry = self.now["radical"][slug]
            self.assertTrue(reviews.ai_read("radical", slug, entry))
            self.assertFalse(reviews.human_read("radical", slug, entry))
            self.assertEqual(reviews.status("radical", slug, entry), "draft")
        self.assertEqual(cr.waiting([1]), [])
        self.assertFalse(reply.exists())

    def test_an_error_opens_the_item_and_goes_into_the_next_prompt(self):
        error = {"code": "M", "quote": "story", "fix": "Say why."}
        cr.ingest(self.reply(self.row(0, error), self.row(1)), "some-model")
        entry = self.now["radical"][self.slugs[0]]
        self.assertEqual(reviews.errors("radical", self.slugs[0], entry), [error])
        self.assertEqual(reviews.status("radical", self.slugs[0], entry), "flagged_for_rewrite")
        self.assertNotIn(("radical", self.slugs[0]), cr.waiting([1]))  # it waits for a new text, not for a second review

    def test_a_wrong_reply_writes_nothing(self):
        good = {"code": "M", "quote": "story", "fix": "Say why."}
        for name, rows in {"an item is missing": [self.row(0)],
                           "an unknown item": [self.row(0), self.row(1), {"id": "radical:x", "errors": []}],
                           "an item twice": [self.row(0), self.row(1), self.row(1)],
                           "an unknown code": [self.row(0, {**good, "code": "Z"}), self.row(1)],
                           "a quote that is not in the text": [self.row(0, {**good, "quote": "nowhere"}), self.row(1)],
                           "an empty quote": [self.row(0, {**good, "quote": ""}), self.row(1)],
                           "no correction": [self.row(0, {**good, "fix": " "}), self.row(1)],
                           "no errors field": [{"id": f"radical:{self.slugs[0]}"}, self.row(1)]}.items():
            before = copy.deepcopy(self.records)
            with self.subTest(name), self.assertRaises(cr.ReplyError):
                cr.ingest(self.reply(*rows), "some-model")
            self.assertEqual(self.records, before)

    def test_a_text_that_changed_after_the_prompt_is_not_recorded(self):
        reply = self.reply(self.row(0), self.row(1))
        self.now["radical"][self.slugs[0]]["mnemonic_text"] = "Another <radical>x</radical> story."
        with self.assertRaisesRegex(cr.ReplyError, "changed"):
            cr.ingest(reply, "some-model")
        self.assertIsNone(self.records.get(f"radical:{self.slugs[1]}"))

    @mock.patch("builtins.print")
    def test_batch_only_records_after_a_successful_session_and_rechecks_the_reply(self, report):
        folder = cr.WEB_DIR / "batch"
        args = (folder, 1, "radical", 2)
        before = copy.deepcopy(self.records)
        cr.review_batch("prepare", *args)
        reply = folder / "review.reply.md"
        error = {"code": "M", "quote": "story", "fix": "Explain the shape."}
        text = "```json\n" + json.dumps({"items": [self.row(0, error), self.row(1)]}) + "\n```"
        reply.write_text(text)
        cr.review_batch("check", *args)
        report.assert_called_once_with("PASS 2 reviews, 1 flagged")
        self.assertEqual(self.records, before)  # A quota stop here leaves both texts waiting.
        reply.write_text(text.replace("Explain the shape.", "Changed."))
        with self.assertRaisesRegex(cr.ReplyError, "changed after check"):
            cr.review_batch("apply", *args, model="test-model")
        self.assertEqual(self.records, before)
        reply.write_text(text)
        cr.review_batch("apply", *args, model="test-model")
        self.assertEqual(cr.waiting([1], "radical"), [])
        self.assertEqual(self.records[self.row(0)["id"]]["ai"]["errors"], [error])
        self.assertEqual(set(self.records[self.row(1)["id"]]), {"ai"})

    def test_batch_refuses_changed_text_or_selection(self):
        args = (cr.WEB_DIR / "session", 1, "radical", 2)
        cr.review_batch("prepare", *args)
        self.now["radical"][self.slugs[0]]["mnemonic_text"] = "Updated."
        with self.assertRaisesRegex(cr.ReplyError, "changed"):
            cr.review_batch("apply", *args, model="test-model")
        with mock.patch.object(cr, "waiting", return_value=[]), self.assertRaisesRegex(cr.ReplyError, "selection"):
            cr.review_batch("apply", *args, model="test-model")

    def test_each_lane_has_a_card_for_the_reviewer(self):
        for lane in reviews.LANES:
            slug = next(s for s, i in worklist._items(worklist.KIND[lane]).items() if reviews.content(lane, REAL[lane].get(s)))
            with self.subTest(lane):
                shown = cr.review_item(lane, slug)
                self.assertEqual(shown["id"], f"{lane}:{slug}")
                self.assertTrue(shown["card"] and shown["text"])
                self.assertNotIn("_meta", json.dumps(shown["text"]))

    def test_the_score_of_the_calibration(self):
        items = cr.calibration_items()
        self.assertEqual((len(items), sum(bool(i["planted"]) for i in items)), (20, 10))
        finds = {i["id"]: [{"code": "N", "quote": i["planted"], "fix": "x"}] if i["planted"] else [] for i in items}
        self.assertEqual(cr.score(items, finds), ([], []))
        wrong, clean = next(i for i in items if i["planted"]), next(i for i in items if not i["planted"])
        missed, alarms = cr.score(items, {**finds, wrong["id"]: [], clean["id"]: [{"code": "N", "quote": "x", "fix": "x"}]})
        self.assertEqual((missed, alarms), ([wrong["id"]], [clean["id"]]))
        prompt = cr.build_prompt(items)
        self.assertNotIn("planted", prompt)
        for i in items:  # each planted quote is in its text, so that a correct reviewer can find it
            self.assertIn(i["planted"] or "", json.dumps(i["text"], ensure_ascii=False))


if __name__ == "__main__":
    unittest.main()

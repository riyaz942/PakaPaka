# curriculum/_build/wordlist/test_final_checks.py
# -*- coding: utf-8 -*-
import copy
import json
import unittest
from unittest import mock

from levels import load_ladder
from wordlist import final_checks as fc
from wordlist import testing


@unittest.skipUnless(testing.golden(), "needs the archives and the saved state of the approved list")
class ProblemsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from ladder import load_kanji
        cls.list, cls.ladder = testing.word_list(), load_ladder()
        cls.kanji = {k["form"]: cls.ladder["kanji"][k["slug"]]["level"] for k in load_kanji()[0]}

    def problems(self, **levels):
        ladder = copy.copy(self.ladder)
        ladder["vocabulary"] = {**ladder["vocabulary"], **{s: {**ladder["vocabulary"][s], "level": lv} for s, lv in levels.items()}}
        return fc.problems(self.list, testing.tagger(), ladder, self.kanji)

    def manifest(self, **change):
        return {**json.loads(fc.MANIFEST.read_text(encoding="utf-8")), **change}

    def test_the_real_ladder_has_no_problem(self):
        self.assertEqual(self.problems(), [])

    def test_a_late_sentence_word_names_the_sentence(self):
        got = "\n".join(self.problems(**{"kau-v": 30}))
        self.assertIn("beginner sentence 本を二冊買いました。", got)

    def test_a_first_reading_after_its_later_reading_is_a_problem(self):
        later = next(w for w in self.list.words if w["after"] and w["after"]["placement"] == "later" and not w["pin"])
        got = self.problems(**{later["after"]["slug"]: 60})
        self.assertTrue(any(f"{later['form']} {later['reading']} (level" in p and "comes before" in p for p in got), got[:3])

    def test_a_cue_with_a_late_word_is_a_problem(self):
        self.assertTrue(any(p.startswith("review cue 【何】を食べますか") for p in self.problems(taberu=30)))

    def test_a_manifest_that_a_person_edited_by_hand_is_not_valid(self):
        self.assertEqual(fc.manifest_drift({"items": [{"slug": "a"}], "items_sha256": "x"}, []),
                         ["beginner_manifest.json was edited by hand: its hash is wrong"])

    def test_a_list_with_no_content_approval_is_a_problem(self):
        self.assertEqual(fc.approval_problems(self.manifest(), "content"), [])
        for change in ({"approvals": {"content": None, "release": None}}, {"list": "another-list"}):
            with self.subTest(change), mock.patch.object(fc, "load_manifest", lambda: self.manifest(**change)):
                self.assertTrue([p for p in self.problems() if "beginner_manifest.json" in p])


class ManifestTest(unittest.TestCase):
    def setUp(self):
        self.manifest = fc.load_manifest()

    def test_the_content_approval_is_not_a_release_approval(self):
        self.assertEqual(fc.approval_problems(self.manifest, "content"), [])
        self.assertEqual(fc.approval_problems(self.manifest, "release"), ["beginner_manifest.json has no release approval"])

    def test_an_approval_of_another_text_does_not_count(self):
        items = [{**self.manifest["items"][0], "card": "hi"}, *self.manifest["items"][1:]]
        changed = {**self.manifest, "items": items, "items_sha256": fc.items_hash(items)}
        self.assertEqual(len(fc.approval_problems(changed, "content")), 1)

    def test_the_recorded_changes_lead_from_the_text_that_was_approved_before(self):
        approval = self.manifest["approvals"]["content"]
        before = {(c["slug"], c["field"]): c["from"] for c in approval["changes"]}
        now = {(c["slug"], c["field"]): c["to"] for c in approval["changes"]}
        old = [{f: before.get((x["slug"], f), v) for f, v in x.items()} for x in self.manifest["items"]]
        self.assertEqual({(x["slug"], f): x[f] for x in self.manifest["items"] for f in x if (x["slug"], f) in now}, now)
        self.assertEqual(fc.items_hash(old), approval["replaces"])


if __name__ == "__main__":
    unittest.main()

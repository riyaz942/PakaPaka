"""The compact lane must deliver the same per-card rules and keep validation independent."""
import contextlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from generate_content import repair_batch, vocab_batch as batch
from generate_content.test_examples_level import draft, sentence
from wordlist import references

ge, gm = batch.examples, batch.stories


class BatchTest(unittest.TestCase):
    def setUp(self):
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.folder = self.root / "session"
        self.replies = self.folder / "replies.json"
        self.history = self.folder / "checks.json"

    def test_every_shared_range_reconstructs_the_individual_prompt_list(self):
        # Include gaps in the worklist, a change in recent grammar and a short lookahead.
        slugs = ge.ec.all_slugs(13, "vocab")
        contexts = [ge.ec.vocab_context(slugs[i], include_anchors=False) for i in (0, 8, 70, -1)]
        original = [ge.prompt_values(c) for c in contexts]
        cards = [dict(c) for c in original]
        batch.references(contexts, cards, self.root)
        for before, card in zip(original, cards):
            for key, value in card.items():
                if " rows " in value and value.startswith(("vocabulary.md ", "grammar.md ")):
                    file, _, bounds = value.split()
                    start, end = map(int, bounds.split("-"))
                    rows = (self.root / file).read_text().splitlines()[start - 1:end]
                    value = "\n".join(line.split(" ", 1)[1] for line in rows)
                self.assertEqual(before[key], value, key)
        original[0]["{{LATER_VOCAB}}"] = "drift"
        with self.assertRaisesRegex(ValueError, "different later"):
            batch.references(contexts, original, self.root)

    def test_story_prompt_includes_per_word_rules_and_checks_kanji_first(self):
        slugs = ["watashi", "kinou"]
        with mock.patch.object(batch.worklist, "open_slugs", return_value=slugs), \
                mock.patch.object(gm, "require_ready_parts") as ready, \
                mock.patch.object(gm, "_text_of_today", return_value="repair the quote"):
            batch.prepare(self.folder, "vocab", 1, 2)
            ready.assert_called_once_with("vocab", slugs)
            text = (self.folder / "brief.md").read_text()
            self.assertEqual(text.count(gm._read_prompt("persona.md")), 1)
            self.assertNotIn(gm.WEB_TOOL_LINE["vocab"], text)
            for slug in slugs:
                for field, value in gm.prompt_values("vocab", gm._context_for("vocab", slug)).items():
                    if value:
                        self.assertIn(f"{field} = {value}", text)

    def test_real_story_gate_rejects_invalid_text_and_forbidden_metadata(self):
        for reply in ({"meaning_mnemonic": "no"}, {"meaning_mnemonic": "ok", "_meta": {"review_status": "reviewed"}}):
            self.assertTrue(batch.validate("vocab", "watashi", reply, {})[1])

    def test_kept_examples_stay_in_place_and_a_later_word_fails(self):
        a, b = sentence("これは本です。", "kore", "hon"), sentence("本ですか。", "hon")
        old = draft(a, sentence("本を買います。", "hon"), b)
        good = sentence("私の本です。", "watashi", "hon")
        merged, errors = batch.validate("examples", "hon", draft(good), old)
        self.assertEqual(errors, [])
        self.assertEqual(merged, draft(a, good, b))
        for invalid in (draft(a), draft(good, good), draft(sentence("彼女の本です。", "hon")),
                        draft(sentence("私の本です。", "watashi")), draft(sentence("私の本です。", "hon", "invalid"))):
            with self.subTest(reply=invalid):
                self.assertTrue(batch.validate("examples", "hon", invalid, old)[1])

    def job(self, slugs):
        self.folder.mkdir()
        batch.write(self.folder / "selection.json", dict(lane="examples", level=1, limit=len(slugs), slugs=slugs))

    def test_rejects_missing_extra_and_duplicate_entries(self):
        self.job(["hon"])
        for raw in ('{}', '{"hon": {}, "extra": {}}', '{"hon": {}, "hon": {}}'):
            self.replies.write_text(raw)
            with self.assertRaises(ValueError):
                batch.check(self.folder)
        self.assertFalse(self.history.exists())

    def repair_job(self):
        self.job(["hon", "watashi"])
        self.enterContext(mock.patch.object(batch, "selected", return_value=["hon", "watashi"]))
        self.enterContext(mock.patch.object(batch.reviews, "entries", return_value={}))
        self.good = draft(sentence("これは本です。", "kore", "hon"), sentence("本ですか。", "hon"),
                          sentence("私の本です。", "watashi", "hon"))
        self.fix = draft(sentence("これは私の本です。", "kore", "watashi", "hon"), sentence("私です。", "watashi"),
                         sentence("私の本ですか。", "watashi", "hon"))
        batch.write(self.replies, {"hon": self.good, "watashi": {}})
        with self.assertRaisesRegex(ValueError, "1 items need repair"):
            batch.check(self.folder)
        (self.folder / "brief.md").write_text(
            "rules\n# Cards in teaching order\n\n## hon\npassing card\n\n## watashi\nfailed card\n"
            "## The set of today\nkeep these\n\n# Grammar reference\npatterns")
        (self.folder / "vocabulary.md").write_text("words")
        return ("examples", 1, 2)

    def test_fresh_session_only_repairs_the_failed_card(self):
        spec = self.repair_job()
        repair_batch.prepare(self.folder, spec)
        prompt = (self.folder / "repair.prompt.md").read_text()
        self.assertNotIn("passing card", prompt)
        for fragment in ("rules", "failed card", "keep these", "patterns", "words", "example_sentences"):
            self.assertIn(fragment, prompt)
        original = self.replies.read_bytes()
        repair_batch.merge(self.folder, spec, json.dumps({"watashi": self.fix}))
        repaired = self.folder / "repaired"
        self.assertEqual(self.replies.read_bytes(), original)
        self.assertEqual(batch.read(repaired / "replies.json"), {"hon": self.good, "watashi": self.fix})
        self.assertEqual(len(batch.read(repaired / "checks.json")["watashi"]), 2)
        with self.assertRaises(FileExistsError):
            repair_batch.merge(self.folder, spec, json.dumps({"watashi": self.fix}))

    def test_repair_refuses_extras_bad_drafts_and_stale_checks(self):
        spec = self.repair_job()
        for result in ("BLOCKED", "{}", '{"watashi": {}, "watashi": {}}',
                       json.dumps({"watashi": self.fix, "hon": self.good})):
            with self.subTest(result=result), self.assertRaises(ValueError):
                repair_batch.merge(self.folder, spec, result)
        with self.assertRaisesRegex(ValueError, "need repair"):
            repair_batch.merge(self.folder, spec, '{"watashi": {}}')
        batch.write(self.replies, {"hon": self.good, "watashi": self.fix})
        with self.assertRaisesRegex(ValueError, "stale"):
            repair_batch.prepare(self.folder, spec)

    def test_grammar_hold_keeps_only_checked_siblings_and_leaves_the_worklist_open(self):
        spec = self.repair_job()
        failure = {"errors": ["example_sentences[1] (私ですか。): grammar above level 1: test"]}
        job = batch.read(self.folder / "selection.json")
        self.enterContext(mock.patch.dict(os.environ, PAKA_GRAMMAR_HOLDS=str(self.root / "holds")))
        self.enterContext(mock.patch.object(batch.worklist, "open_slugs", return_value=job["slugs"]))
        with mock.patch.object(repair_batch, "inspect", return_value=(
                job, batch.read(self.replies), batch.read(self.history), {"watashi": failure})):
            repair_batch.merge(self.folder, spec, "BLOCKED: no natural repair")
        candidate = self.folder / "repaired"
        self.assertEqual(batch.read(candidate / "replies.json"), {"hon": self.good})
        self.assertEqual(batch.read(candidate / "selection.json")["limit"], 1)
        self.assertEqual(batch.pending("examples", 1), ["hon"])
        self.assertEqual(batch.pending("vocab", 1), job["slugs"])
        self.assertEqual(batch.pending("examples", 2), job["slugs"])
        self.assertEqual(batch.worklist.open_slugs("examples", [1]), job["slugs"])
        with mock.patch.dict(os.environ, PAKA_GRAMMAR_HOLDS=""):
            self.assertEqual(batch.pending("examples", 1), job["slugs"])

    def test_grammar_hold_refuses_other_errors_and_multiple_cards(self):
        spec = self.repair_job()
        self.enterContext(mock.patch.dict(os.environ, PAKA_GRAMMAR_HOLDS=str(self.root / "holds")))
        with self.assertRaisesRegex(ValueError, "cannot defer"):
            repair_batch.merge(self.folder, spec, "BLOCKED")
        for lane, failed in [("vocab", {"hon": {}}), ("examples", {"hon": {}, "watashi": {}})]:
            with self.assertRaisesRegex(ValueError, "could not resolve"):
                repair_batch.defer_grammar(self.folder, dict(level=1, lane=lane), {}, {}, failed)
        self.assertFalse(batch.hold_file(1).exists())

    def test_retries_count_only_changed_answers_and_stop_at_four(self):
        self.job(["hon", "watashi"])
        for i in range(5):
            batch.write(self.replies, {"hon": {}, "watashi": {"bad": i}})
            with self.assertRaisesRegex(ValueError, "exhausted" if i == 4 else "need repair"):
                batch.check(self.folder)
        log = batch.read(self.history)
        self.assertEqual([len(log[s]) for s in ("hon", "watashi")], [1, 4])

    def test_publish_rechecks_selection_and_links_and_preserves_other_cards(self):
        self.job(["hon"])
        target = self.root / "examples.json"
        report = self.root / "reference-draft.json"
        old = {"id": "vocabulary:hon#0", "old_slug": "gone"}
        other = {"id": "vocabulary:hon-other#0", "old_slug": "gone"}
        batch.write(report, {"references": [old, other]})
        self.enterContext(mock.patch.object(references, "DRAFT", report))
        untouched = {"_meta": {"review_status": "reviewed"}}
        batch.write(target, {"other": untouched})
        good = draft(sentence("これは本です。", "kore", "hon"), sentence("本ですか。", "hon"),
                     sentence("私の本です。", "watashi", "hon"))
        publish = dict(publish_as="test-model", expected=("examples", 1, 1))
        with mock.patch.object(ge, "DRAFTS_DIR", str(self.root / "drafts")), \
                mock.patch.object(ge, "sidecar_path", return_value=str(target)), \
                mock.patch.object(batch.reviews, "entries", return_value={}), \
                mock.patch.object(batch, "selected", return_value=["hon"]) as selected:
            batch.write(self.replies, {"hon": good})
            with self.assertRaisesRegex(ValueError, "changed since check"):
                batch.check(self.folder, **publish)
            batch.check(self.folder)
            selected.return_value = ["watashi"]
            with self.assertRaisesRegex(ValueError, "selection changed"):
                batch.check(self.folder, **publish)
            selected.return_value = ["hon"]
            changed = json.loads(json.dumps(good))
            changed["example_sentences"][0]["vocabulary_slugs"].reverse()
            batch.write(self.replies, {"hon": changed})
            with self.assertRaisesRegex(ValueError, "changed since check"):
                batch.check(self.folder, **publish)
            self.assertEqual(batch.read(target), {"other": untouched})
            self.assertEqual(batch.read(report)["references"], [old, other])
            batch.write(self.replies, {"hon": good})
            batch.check(self.folder, **publish)
            self.assertEqual(batch.read(report)["references"], [other])
            saved = batch.read(target)
            self.assertEqual(saved["other"], untouched)
            self.assertEqual(saved["hon"]["_meta"], dict(review_status="draft", prompt_version=str(ge.PROMPT_VERSION),
                                                        generator_model="test-model"))
            self.assertEqual(saved["hon"]["example_sentences"], good["example_sentences"])

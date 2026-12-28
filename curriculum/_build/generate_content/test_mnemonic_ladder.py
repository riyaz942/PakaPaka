# curriculum/_build/generate_content/test_mnemonic_ladder.py
# -*- coding: utf-8 -*-
"""The mnemonic lane reads ladder levels (level-ladder plan, Task 6a).

Real slugs: pain (痛) is a level 6 kanji and inside (尗) a level 6 radical
(they had no mnemonic when this was written; no test depends on that — the
selection and sidecar tests use patched data, so they stay green as Task 8
fills the sidecars); kinou (昨日) is a word whose 昨 was banded after the word
under JLPT and now sits at or below it."""
import argparse
import io
import json
import os
import sys
import tempfile
import types
import unittest
from unittest import mock

BUILD_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BUILD_DIR)

from generate_content import context  # noqa: E402
from generate_content import generate_mnemonics as gm  # noqa: E402
from generate_content import mnemonic_context as mc  # noqa: E402
from generate_content import reviews, worklist  # noqa: E402
from generate_content import validate_mnemonics as vm  # noqa: E402
from generate_content.validate_mnemonics import validate_draft  # noqa: E402

PAIN_DRAFT = {
    "meaning_mnemonic": (
        "Your <radical form=\"疒\">sickness</radical> sends you down a long "
        "<radical form=\"甬\">walled path</radical> with no way out, and every step "
        "on it is <kanji form=\"痛\">pain</kanji>."
    ),
    "reading_mnemonic": (
        "Each step makes you shout <reading>つう</reading>, like \"too!\", because "
        "this is far too much <kanji form=\"痛\">pain</kanji> for one person to bear."
    ),
}

INSIDE_DRAFT = {
    "mnemonic_text": (
        "A <part form=\"人\">person</part> squeezes into a <part form=\"冂\">wide box</part>, "
        "warm and dry <radical form=\"内\">inside</radical> at last."
    ),
    "image_prompt": (
        "A tall open door frame with a small person stepping through the middle of it, "
        "their head just poking out above the top bar."
    ),
}


class LevelNamesTest(unittest.TestCase):
    def test_level_folder_is_level_and_two_digits(self):
        self.assertEqual(context.level_dir(4), "level-04")
        self.assertEqual(context.level_dir(60), "level-60")

    def test_levels_arg_takes_one_level_or_a_range(self):
        self.assertEqual(gm.parse_levels("4"), [4])
        self.assertEqual(gm.parse_levels("1-3"), [1, 2, 3])
        for bad in ("0", "61", "3-1", "n5", "1-"):
            with self.assertRaises(SystemExit):
                gm.parse_levels(bad)


class ContextTest(unittest.TestCase):
    def test_load_items_is_every_level_in_ladder_order(self):
        kanji = mc.load_items("kanji")
        self.assertTrue(kanji)
        self.assertTrue(all(isinstance(k["level"], int) for k in kanji))
        self.assertEqual([k["level"] for k in kanji], sorted(k["level"] for k in kanji))

    def test_all_slugs_is_one_level(self):
        items = [{"slug": "a", "level": 1}, {"slug": "b", "level": 2}, {"slug": "c", "level": 1}]
        with mock.patch.object(mc, "load_items", return_value=items):
            self.assertEqual(mc.all_slugs("kanji", 1), ["a", "c"])

    def test_kanji_context_takes_a_slug_and_carries_its_level(self):
        ctx = mc.kanji_context("pain")
        self.assertEqual((ctx["char"], ctx["level"]), ("痛", 6))
        self.assertTrue(ctx["components"])

    def test_radical_context_takes_a_slug_and_carries_its_level(self):
        ctx = mc.radical_context("inside")
        self.assertEqual((ctx["form"], ctx["level"]), ("内", 6))

    def test_radical_context_names_no_part_taught_later(self):
        """寺 sits at level 1; its parts 土 and 寸 sit at levels 3 and 9."""
        self.assertEqual(mc.radical_context("buddhist-temple")["components"], [])
        levels = {r["slug"]: r["level"] for r in mc.load_items("radicals")}
        for slug, level in levels.items():
            for part in mc.radical_context(slug)["components"]:
                self.assertLessEqual(levels[part["slug"]], level, slug)

    def test_unknown_slug_raises(self):
        with self.assertRaises(KeyError):
            mc.kanji_context("zz-no-such-kanji")

    def test_vocab_story_names_every_kanji_at_or_below_the_word_level(self):
        ctx = mc.vocab_context("kinou")
        self.assertEqual(ctx["form"], "昨日")
        self.assertIn("昨", [c["char"] for c in ctx["components"]])
        self.assertEqual(ctx["untaught_components"], [])


class LaneTest(unittest.TestCase):
    @staticmethod
    def selection(kind, sidecar, by_level):
        items = {slug: {"slug": slug, "level": level, "sort_order": n} for level in sorted(by_level) for n, slug in enumerate(by_level[level])}
        with mock.patch.object(reviews, "entries", return_value=sidecar), mock.patch.object(worklist, "_items", return_value=items), \
                mock.patch.object(worklist.cm, "content_marks", return_value={}):
            return gm.default_slugs(kind, sorted(by_level))

    def test_default_slugs_are_the_level_items_with_no_mnemonic(self):
        sidecar = {"done": {"meaning_mnemonic": "x"}}
        self.assertEqual(self.selection("kanji", sidecar, {6: ["done", "new"], 7: ["later"]}),
                         ["new", "later"])

    def test_an_empty_sidecar_entry_is_no_mnemonic(self):
        # radicals/mnemonics.json holds `{}` entries (leather, ...): no mnemonic.
        sidecar = {"empty": {}, "done": {"mnemonic_text": "x"}}
        self.assertEqual(self.selection("radical", sidecar, {6: ["empty", "done", "new"]}),
                         ["empty", "new"])

    def test_a_grammar_mnemonic_whose_example_uses_a_later_word_is_selected(self):
        sidecar = {"later": {"mnemonic_text": "x"}, "ok": {"mnemonic_text": "y"}}
        later = {"later": ["病院"]}
        with mock.patch.object(worklist, "grammar_example_violations",
                               side_effect=lambda slug, _text: later.get(slug, [])):
            self.assertEqual(self.selection("grammar", sidecar, {6: ["later", "ok", "new"]}),
                             ["later", "new"])

    def test_grammar_selection_leaves_out_the_read_once_primer(self):
        with mock.patch.object(reviews, "entries", return_value={}):
            slugs = gm.default_slugs("grammar", [2])
        self.assertTrue(slugs)
        self.assertNotIn("conjugation-primer", slugs)

    def test_other_kinds_do_not_run_the_grammar_example_check(self):
        sidecar = {"done": {"meaning_mnemonic": "x"}}
        with mock.patch.object(worklist, "grammar_example_violations") as check:
            self.assertEqual(self.selection("kanji", sidecar, {6: ["done"]}), [])
        check.assert_not_called()

    def test_a_story_waits_for_the_stories_of_its_parts(self):
        """The prompt continues the story of each part, so a part that is still to rewrite comes first."""
        self.assertIn(("kanji", "company"), {(k, s) for k in ("kanji",) for s in mc.all_slugs("kanji", 4)})
        with mock.patch.object(worklist, "open_slugs", side_effect=lambda lane, _levels: ["cult"] if lane == "radical" else []):
            with self.assertRaisesRegex(SystemExit, "社.*礻"):
                gm.require_ready_parts("kanji", ["company"])
        with mock.patch.object(worklist, "open_slugs", return_value=[]):
            gm.require_ready_parts("kanji", ["company"])

    def test_a_part_brings_its_story_of_now(self):
        """A run can stop after the kanji and before generate.py; the word must not continue the old story."""
        real = reviews.entries
        for lane, slug, context_of, item, field in (("radical", "kuchi", mc.kanji_context, "language", "image"), ("kanji", "weekday", mc.vocab_context, "getsuyoubi", "meaning_mnemonic")):
            new = {**real(lane), slug: {reviews.STORY_FIELD[lane]: "The story of now."}}
            with self.subTest(lane=lane), mock.patch.object(reviews, "entries", side_effect=lambda name, lane=lane, new=new: new if name == lane else real(name)):
                self.assertEqual([c[field] for c in context_of(item)["components"] if c["slug"] == slug], ["The story of now."])

    def test_a_story_may_land_on_every_first_meaning(self):
        """"I" has one letter, "2nd" a number, "a.m." only short parts. No card may have a meaning that the gate refuses."""
        for kind, folder in (("radical", "radicals"), ("kanji", "kanji"), ("vocab", "vocabulary")):
            tag = "vocabulary" if kind == "vocab" else kind
            for i in mc.load_items(folder):
                first = vm.senses(i["meaning"])[0]
                story = {"mnemonic_text" if kind == "radical" else "meaning_mnemonic": f"It is <{tag}>{first}</{tag}>."}
                errors = vm._card_errors(kind, story, {"form": i["primary_form"], "char": i["primary_form"], "meaning": i["meaning"]})
                self.assertEqual(errors, [], (kind, i["slug"]))

    def test_a_story_that_lands_only_on_a_second_meaning_is_refused(self):
        ctx = {"char": "私", "form": "私", "meaning": "I / private"}
        self.assertTrue(vm._card_errors("kanji", {"meaning_mnemonic": "It is <kanji>private</kanji>."}, ctx))
        self.assertEqual(vm._card_errors("kanji", {"meaning_mnemonic": "<kanji>I</kanji> am <kanji>private</kanji>."}, ctx), [])
        self.assertTrue(vm._card_errors("kanji", {"meaning_mnemonic": "It is <kanji>important</kanji>."}, ctx))  # no "I" at the start of a word

    def test_the_own_meaning_can_be_one_letter(self):
        ctx = {"meaning": "I", "meaning_synonyms": ["I"]}
        self.assertEqual(vm._own_meaning_tag_errors("meaning_mnemonic", "It is <vocabulary>I</vocabulary>.", ctx, required=True, tag="vocabulary"), [])
        self.assertTrue(vm._own_meaning_tag_errors("meaning_mnemonic", "It is <vocabulary>important</vocabulary>.", ctx, required=True, tag="vocabulary"))

    def test_the_prompt_of_a_rewrite_shows_the_text_of_today_and_what_is_wrong(self):
        entry = {"meaning_mnemonic": "An old story.", "reading_mnemonic": "A good hook.", "_meta": {}}
        real = reviews.entries
        with mock.patch.object(reviews, "entries", side_effect=lambda lane: {"company": entry} if lane == "kanji" else real(lane)), mock.patch.object(worklist, "open_items", return_value={"company": ["flagged: x"]}):
            prompt = gm._web_prompt_text("kanji", gm._context_for("kanji", "company"))
        for text in ("An old story.", "A good hook.", "flagged: x"):
            self.assertIn(text, prompt)
        self.assertNotIn("An old story.", gm._web_prompt_text("kanji", mc.kanji_context("company")))

    def test_draft_and_staging_paths_use_the_level_folder(self):
        self.assertEqual(
            os.path.relpath(gm._draft_path(6, "kanji", "pain"), gm.DRAFTS_DIR),
            os.path.join("level-06", "kanji", "pain.json"))
        self.assertEqual(
            os.path.relpath(gm.staging_path(6, "radical", "inside", "reply"), gm.WEB_DIR),
            os.path.join("level-06", "radical", "inside.reply.md"))

    def test_kanji_request_for_a_new_level_6_kanji(self):
        req = gm.build_request("kanji", "pain", 1, mc.kanji_context("pain"))
        self.assertEqual(req["custom_id"], "level-06--kanji--pain--attempt1")
        prompt = req["params"]["messages"][0]["content"]
        self.assertTrue(prompt.startswith("# Write the mnemonics for one level 6 kanji"))
        self.assertIn("痛", prompt)

    def test_radical_web_prompt_for_a_new_level_6_radical(self):
        text = gm._web_prompt_text("radical", mc.radical_context("inside"))
        self.assertIn("web/mnemonics/level-06/radical/inside.reply.md", text)
        self.assertIn("ingest \\\n         --type radical --slug inside", text)
        self.assertIn("# Write the mnemonic for one level 6 radical", text)

    def test_custom_id_round_trips(self):
        self.assertEqual(gm._split_custom_id("level-06--kanji--pain--attempt2"),
                         (6, "kanji", "pain", 2))

    def test_new_word_rejects_the_redundant_identity_template(self):
        draft = {"meaning_mnemonic": 'The <kanji form="並">line up</kanji> kanji and the '
                 '<vocabulary form="並ぶ">to line up</vocabulary> word are exactly the same, so they mean the same thing.'}
        errors = validate_draft("vocab", "v-narabu", draft, enforce_readability=True)
        self.assertTrue(any("repeats the same claim" in e for e in errors), errors)
        self.assertFalse(any("repeats the same claim" in e for e in validate_draft("vocab", "v-narabu", draft)))

    def test_gate_accepts_a_valid_fresh_kanji_draft(self):
        self.assertEqual(validate_draft("kanji", "pain", PAIN_DRAFT, enforce_readability=True), [])

    def test_gate_rejects_a_radical_tag_that_names_no_part(self):
        draft = {**PAIN_DRAFT, "meaning_mnemonic": PAIN_DRAFT["meaning_mnemonic"].replace(
            "every step", "every <radical form=\"疒\">waterfall</radical> step")}
        self.assertTrue(any("waterfall" in e and "is not a part" in e for e in validate_draft("kanji", "pain", draft)))

    def test_gate_accepts_a_valid_fresh_radical_draft(self):
        self.assertEqual(
            validate_draft("radical", "inside", INSIDE_DRAFT, enforce_readability=True), [])


class SidecarMergeTest(unittest.TestCase):
    """`run` and `collect` merge only the slugs they handled, so a stale draft
    file never overwrites a sidecar entry reviewed since."""

    REVIEWED = {"meaning_mnemonic": "reviewed", "_meta": {"review_status": "reviewed"}}

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.drafts = os.path.join(tmp.name, "drafts")
        self.sidecar = os.path.join(tmp.name, "mnemonics.json")
        with open(self.sidecar, "w", encoding="utf-8") as f:
            json.dump({"x": self.REVIEWED}, f)
        # x: reviewed in the sidecar, an older passing draft on disk.
        # z: a passing draft on disk that never reached the sidecar.
        for slug in ("x", "z"):
            self.draft(slug, {"meaning_mnemonic": f"stale {slug}"})
        fake = types.ModuleType("anthropic")
        ended = types.SimpleNamespace(processing_status="ended")
        fake.Anthropic = lambda: types.SimpleNamespace(messages=types.SimpleNamespace(
            batches=types.SimpleNamespace(retrieve=lambda _id: ended)))
        for patcher in (
            mock.patch.dict(sys.modules, {"anthropic": fake}),
            mock.patch.object(gm, "DRAFTS_DIR", self.drafts),
            mock.patch.object(gm, "sidecar_path", lambda _kind: self.sidecar),
            mock.patch.object(gm, "_context_for", lambda _kind, slug: {"level": 6, "slug": slug}),
            mock.patch.object(gm, "validate_draft", lambda *a, **k: []),
            mock.patch.object(gm, "build_request", lambda kind, slug, attempt, ctx, errors=None: {
                "custom_id": f"level-06--{kind}--{slug}--attempt{attempt}"}),
        ):
            patcher.start()
            self.addCleanup(patcher.stop)

    def draft(self, slug, tool_input):
        path = os.path.join(self.drafts, "level-06", "kanji", f"{slug}.json")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"slug": slug, "level": 6, "kind": "kanji", "attempts": [],
                       "status": "draft", "tool_input": tool_input,
                       "prompt_version": gm.PROMPT_VERSION["kanji"]}, f)

    def entries(self):
        with open(self.sidecar, encoding="utf-8") as f:
            return json.load(f)

    @staticmethod
    def answers(slugs):
        return {f"level-06--kanji--{s}--attempt1": {"tool_input": {"meaning_mnemonic": f"new {s}"}}
                for s in slugs}

    def test_run_keeps_a_reviewed_entry_and_merges_what_it_handled(self):
        with mock.patch.object(gm, "_submit_and_collect",
                               lambda _c, requests, _t: self.answers(
                                   r["custom_id"].split("--")[2] for r in requests)), \
                mock.patch("sys.stdout", io.StringIO()):
            gm.cmd_run(argparse.Namespace(kind="kanji", slugs=["x", "y", "z"]))
        entries = self.entries()
        self.assertEqual(entries["x"], self.REVIEWED)
        self.assertEqual(entries["y"]["meaning_mnemonic"], "new y")
        self.assertEqual(entries["z"]["meaning_mnemonic"], "stale z")

    def test_collect_merges_only_the_batch_slugs(self):
        with mock.patch.object(gm, "_batch_outcomes", lambda *_a: self.answers(["y"])), \
                mock.patch("sys.stdout", io.StringIO()):
            gm.cmd_collect(argparse.Namespace(kind="kanji", batch_id="msgbatch_1"))
        entries = self.entries()
        self.assertEqual(set(entries), {"x", "y"})
        self.assertEqual(entries["x"], self.REVIEWED)


class NothingToDoTest(unittest.TestCase):
    def run_main(self, *argv):
        out = io.StringIO()
        with mock.patch.object(sys, "argv", ["generate_mnemonics", *argv]), \
                mock.patch.object(gm, "default_slugs", return_value=[]), \
                mock.patch.object(gm, "cmd_run") as run, \
                mock.patch.object(gm, "cmd_webprompts") as webprompts, \
                mock.patch("sys.stdout", out):
            gm.main()
        self.assertFalse(run.called or webprompts.called)
        return out.getvalue().strip()

    def test_run_with_an_empty_level_says_so(self):
        self.assertEqual(self.run_main("run", "--type", "kanji", "--level", "6"),
                         "nothing to do: no items without content at level 6")

    def test_webprompts_with_an_empty_range_says_so(self):
        self.assertEqual(self.run_main("webprompts", "--type", "radical", "--levels", "1-20"),
                         "nothing to do: no items without content at levels 1-20")


if __name__ == "__main__":
    unittest.main()

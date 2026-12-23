# curriculum/_build/wordlist/test_baseline.py
# -*- coding: utf-8 -*-
import contextlib
import io
import json
import os
import subprocess
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from wordlist import baseline

REPO = Path(__file__).resolve().parents[3]
PREVIEW = REPO / ".workbench/level-preview/preview.html"


def word(slug, form, reading, meaning, level, examples=()):
    return {"slug": slug, "primary_form": form, "meaning": meaning, "level": level, "sort_order": 0,
            "accepted_answers": [{"answer_type": "meaning", "answer_text": meaning},
                                 {"answer_type": "reading", "answer_text": reading}],
            "example_sentences": list(examples)}


def files(words, note=""):
    """The files of a very small curriculum, as the baseline reads them."""
    ids = {"radical:ichi": 1, "kanji:one": 2, "grammar:desu": 3}
    ids.update({f"vocabulary:{w['slug']}": 10 + i for i, w in enumerate(words)})
    span = {"vocabulary_slug": words[0]["slug"], "start": 0, "end": len(words[0]["primary_form"])}
    sentence = {"japanese": words[0]["primary_form"] + "です。", "vocabulary_slugs": [words[0]["slug"]], "word_spans": [span]}
    return {
        "id-registry.json": {"items": {"ids": ids}, "passages": {"ids": {"passage:p1": 7}},
                             "passage_questions": {"ids": {"p1#0": 70, "p1#1": 71}}},
        "vocabulary/items.json": {"items": words},
        "kanji/items.json": {"items": [{"slug": "one", "primary_form": "一", "meaning": "one", "level": 1, "sort_order": 0,
                                        "readings": [{"reading_type": "onyomi", "reading": "いち"}], "accepted_answers": []}]},
        "radicals/items.json": {"items": [{"slug": "ichi", "primary_form": "一", "meaning": "ground", "level": 1, "sort_order": 0}]},
        "grammar/items.json": {"items": [{"slug": "desu", "primary_form": "です", "meaning": "is", "level": 1, "sort_order": 0,
                                          "example_sentences": [sentence]}]},
        "readings/items.json": {"passages": [{"slug": "p1", "level": 2, "body": sentence["japanese"], "questions": [{}, {}],
                                              "vocabulary_slugs": [words[0]["slug"]], "word_spans": [span]}]},
        "dependencies/graph.json": {"edges": [
            {"from_slug": "ichi", "from_type": "radical", "to_slug": "one", "to_type": "kanji", "relationship_type": "builds_on"},
            {"from_slug": "one", "from_type": "kanji", "to_slug": words[0]["slug"], "to_type": "vocabulary", "relationship_type": "requires"},
            {"from_slug": "desu", "from_type": "grammar", "to_slug": words[0]["slug"], "to_type": "vocabulary", "relationship_type": "reinforces"}]},
        "_build/jlpt_reference.json": {"N5": {"vocabulary": [words[0]["slug"]]}, "note": note},
    }


class TempRepo:
    """A git repo with two commits. The second commit is also the working tree."""

    def __init__(self, first, second):
        self.dir = tempfile.TemporaryDirectory()
        self.root = Path(self.dir.name)
        self.git("init", "-q")
        self.first, self.second = self.commit(first), self.commit(second)

    def git(self, *args):
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *args],
                              cwd=self.root, check=True, capture_output=True, text=True).stdout.strip()

    def commit(self, tree):
        for name, data in tree.items():
            path = self.root / "curriculum" / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "c")
        return self.git("rev-parse", "HEAD")


class CaptureTest(unittest.TestCase):
    def setUp(self):
        example = {"japanese": "一つと本。", "vocabulary_slugs": ["hitotsu", "hon"],
                   "word_spans": [{"vocabulary_slug": "hitotsu", "start": 0, "end": 2}]}
        one = word("hitotsu", "一つ", "ひとつ", "one thing", 2, [example])
        one["accepted_answers"].append({"answer_type": "meaning", "answer_text": "one item"})
        self.repo = TempRepo(files([one]),
                             files([word("futatsu", "二つ", "ふたつ", "two things", 3)]))
        self.addCleanup(self.repo.dir.cleanup)

    def test_reads_the_commit_not_the_working_tree(self):
        got = baseline.capture(self.repo.first, self.repo.root)
        self.assertEqual(got["source_commit"], self.repo.first)
        words = [i for i in got["items"] if i["kind"] == "vocabulary"]
        self.assertEqual(words, [{"id": 10, "slug": "hitotsu", "kind": "vocabulary", "level": 2, "sort_order": 0, "form": "一つ",
                                  "reading": "ひとつ", "meaning": "one thing", "accepted": ["one item"], "deps": ["kanji:one"]}])

    def test_items_are_sorted_by_kind_then_slug_and_keep_their_parts(self):
        got = baseline.capture(self.repo.first, self.repo.root)
        self.assertEqual([(i["kind"], i["slug"]) for i in got["items"]],
                         [("grammar", "desu"), ("kanji", "one"), ("radical", "ichi"), ("vocabulary", "hitotsu")])
        self.assertEqual(got["items"][1]["deps"], ["radical:ichi"])

    def test_passages_keep_their_question_ids(self):
        self.assertEqual(baseline.capture(self.repo.first, self.repo.root)["passages"],
                         [{"id": 7, "slug": "p1", "level": 2, "question_ids": [70, 71], "vocabulary_slugs": ["hitotsu"]}])

    def test_links_hold_the_text_of_the_word_in_the_sentence(self):
        got = baseline.capture(self.repo.first, self.repo.root)["links"]
        self.assertEqual(got, [
            {"where": "grammar:desu#0", "slug": "hitotsu", "text": "一つ"},
            {"where": "passage:p1", "slug": "hitotsu", "text": "一つ"},
            {"where": "vocabulary:hitotsu#0", "slug": "hitotsu", "text": "一つ"},
            {"where": "vocabulary:hitotsu#0", "slug": "hon", "text": ""}])  # linked, but the sentence marks no place

    def test_an_item_without_an_id_stops_the_capture(self):
        tree = files([word("hitotsu", "一つ", "ひとつ", "one thing", 2)])
        del tree["id-registry.json"]["items"]["ids"]["vocabulary:hitotsu"]
        with self.assertRaisesRegex(KeyError, "vocabulary:hitotsu"):
            baseline.capture(self.repo.commit(tree), self.repo.root)


class CliTest(unittest.TestCase):
    def setUp(self):
        self.repo = TempRepo(files([word("hitotsu", "一つ", "ひとつ", "one thing", 2)]),
                             files([word("futatsu", "二つ", "ふたつ", "two things", 3)]))
        self.addCleanup(self.repo.dir.cleanup)
        self.out = self.repo.root / "out" / "b.json"

    def run_cli(self, *args):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as err:
            code = baseline.main([*args, "--out", str(self.out), "--repo", str(self.repo.root)])
        return code, err.getvalue()

    def test_two_captures_of_one_commit_are_byte_identical(self):
        self.assertEqual(self.run_cli("--commit", self.repo.first)[0], 0)
        before = self.out.read_bytes()
        self.assertEqual(self.run_cli("--commit", self.repo.first)[0], 0)
        self.assertEqual(self.out.read_bytes(), before)

    def test_another_commit_needs_replace(self):
        self.run_cli("--commit", self.repo.first)
        before = self.out.read_bytes()
        code, err = self.run_cli("--commit", self.repo.second)
        self.assertEqual(code, 1)
        self.assertIn(self.repo.first, err)
        self.assertEqual(self.out.read_bytes(), before)
        self.assertEqual(self.run_cli("--commit", self.repo.second, "--replace")[0], 0)
        self.assertEqual(baseline.load_baseline(self.out).source_commit, self.repo.second)


@unittest.skipUnless(baseline.PATH.exists(), "the baseline is not captured yet")
class RealBaselineTest(unittest.TestCase):
    def test_counts_of_todays_curriculum(self):
        kinds = Counter(i["kind"] for i in baseline.load_baseline().items)
        self.assertEqual(kinds, {"vocabulary": 9749, "kanji": 2000, "radical": 817, "grammar": 161})

    @unittest.skipUnless(PREVIEW.exists(), "the local preview is not on this machine")
    def test_each_retiring_word_matches_one_row(self):
        data = json.loads(PREVIEW.read_text(encoding="utf-8").split("const D = ")[1].split(";\n")[0])
        rows = Counter((i["form"], i["meaning"], i["level"]) for i in baseline.load_baseline().items if i["kind"] == "vocabulary")
        retiring = [tuple(r[1:4]) for r in data["retired"] if r[0] == "v"]
        self.assertEqual(len(retiring), 4820)
        self.assertEqual([r for r in retiring if rows[r] != 1], [])


if __name__ == "__main__":
    unittest.main()

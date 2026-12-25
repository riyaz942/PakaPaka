# curriculum/_build/wordlist/test_references.py
# -*- coding: utf-8 -*-
import json
import subprocess
import unittest

from wordlist import references as refs
from wordlist.current_words import CurrentWord

BUILD = refs.BUILD
TODAY = [CurrentWord("megane-kanji", "眼鏡", "めがね", "glasses", 5, 1), CurrentWord("megane", "メガネ", "メガネ", "glasses", 9, 1),
         CurrentWord("denwa", "電話", "でんわ", "telephone", 3, 1), CurrentWord("denwa-suru", "電話する", "でんわする", "to phone", 6, 1),
         CurrentWord("ryokou", "旅行", "りょこう", "trip", 6, 2), CurrentWord("ryokou-suru", "旅行する", "りょこうする", "to travel", 5, 2),
         CurrentWord("issho-ni", "一緒に", "いっしょに", "together", 4, 1), CurrentWord("raamen", "ラーメン", "ラーメン", "ramen", 4, 2)]
WORDS = [{"slug": s, "form": f, "reading": r, "also_read": []} for s, f, r in
         (("megane-kanji", "眼鏡", "めがね"), ("denwa", "電話", "でんわ"), ("ryokou-suru", "旅行する", "りょこうする"), ("v-issho", "一緒", "いっしょ"))]
MERGED = {"megane": "megane-kanji", "denwa-suru": "denwa", "ryokou": "ryokou-suru"}


def resolve(*links):
    return refs.resolve(TODAY, WORDS, MERGED, links)


def link(text, slug, where="vocabulary:x#0"):
    return refs.Link(where, slug, text)


class ResolveTest(unittest.TestCase):
    def test_a_merged_word_goes_to_the_word_that_keeps_it(self):
        got = resolve(link("メガネ", "megane"), link("電話して", "denwa-suru"), link("旅行", "ryokou"), link("", "megane"))
        self.assertEqual((got.remap, got.draft), (MERGED, []))

    def test_a_text_that_is_not_a_form_of_the_kept_word_goes_to_the_draft(self):
        got = resolve(link("サングラス", "megane", "grammar:p#3"))
        self.assertEqual([(d["where"], d["id"], d["old_slug"], d["text"]) for d in got.draft], [("grammar", "grammar:p#3", "megane", "サングラス")])

    def test_the_word_with_ni_or_desu_goes_to_the_word(self):
        self.assertEqual(resolve(link("一緒に", "issho-ni")).remap["issho-ni"], "v-issho")

    def test_a_word_with_no_equivalent_goes_to_the_draft(self):
        got = resolve(link("ラーメン", "raamen", "passage:p"), link("電話", "denwa"))
        self.assertEqual([(d["id"], d["old_slug"]) for d in got.draft], [("passage:p", "raamen")])


class ApplyTest(unittest.TestCase):
    def test_a_sentence_with_denwa_suru_links_denwa_and_suru(self):
        sources = refs.Sources({"p": {"sentences": [{"japanese": "旅行の電話をします。", "vocabulary_slugs": ["denwa-suru", "ryokou"]}]}}, {}, [
            {"slug": "a", "body": "電話します", "vocabulary_slugs": ["denwa-suru"], "word_spans": [{"vocabulary_slug": "denwa-suru", "start": 0, "end": 5}]}])
        words = [*WORDS, {"slug": "suru", "form": "する", "reading": "する", "also_read": []}]
        refs.apply(sources, refs.resolve(TODAY, words, MERGED, refs.links(sources, set())), words)
        self.assertEqual(sources.pool["p"]["sentences"][0]["vocabulary_slugs"], ["denwa", "suru", "ryokou-suru"])
        self.assertEqual((sources.passages[0]["vocabulary_slugs"], sources.passages[0]["word_spans"]),
                         (["denwa", "suru"], [{"vocabulary_slug": "denwa", "start": 0, "end": 2}]))

    def test_a_sentence_drops_suru_when_the_kept_word_holds_it(self):
        def linked(japanese):
            sources = refs.Sources({"p": {"sentences": [{"japanese": japanese, "vocabulary_slugs": ["ryokou", "suru"]}]}}, {}, [])
            words = [*WORDS, {"slug": "suru", "form": "する", "reading": "する", "also_read": []}]
            refs.apply(sources, resolve(link("旅行", "ryokou")), words)
            return sources.pool["p"]["sentences"][0]["vocabulary_slugs"]

        self.assertEqual(linked("旅行しません。"), ["ryokou-suru"])
        self.assertEqual(linked("旅行をします。"), ["ryokou-suru", "suru"])


class SpanTest(unittest.TestCase):
    def test_a_span_holds_a_form_of_its_word(self):
        word = {w["slug"]: w for w in WORDS}
        old = lambda text, **more: {"vocabulary_slug": "old", "start": 2, "end": 2 + len(text), **more}  # noqa: E731
        self.assertEqual(refs.span_for(word["denwa"], old("電話して", surface_form="電話して", inflection="te"), "電話して"),
                         {"vocabulary_slug": "denwa", "start": 2, "end": 4})
        self.assertEqual(refs.span_for(word["ryokou-suru"], old("旅行"), "旅行"),
                         {"vocabulary_slug": "ryokou-suru", "start": 2, "end": 4, "surface_form": "旅行", "inflection": "stem"})
        self.assertIsNone(refs.span_for(word["megane-kanji"], old("メガネ"), "メガネ"))


class DraftOfTodayTest(unittest.TestCase):
    """The draft file is older than a lane run. A sentence waits only while it still links the word that left."""
    ROWS = [{"where": "vocabulary", "id": "vocabulary:x#1", "old_slug": "gone", "text": "", "reason": ""}, {"where": "passage", "id": "passage:p", "old_slug": "gone", "text": "", "reason": ""}]

    def rows(self, *linked, passage=("gone",)):
        sources = refs.Sources({}, {"x": {"example_sentences": [{"japanese": "あ", "english": "a", "vocabulary_slugs": s} for s in linked]}},
                               [{"slug": "p", "body": "", "vocabulary_slugs": list(passage), "word_spans": []}])
        return [d["id"] for d in refs.still_waiting(self.ROWS, sources)]

    def test_a_sentence_that_still_links_the_word_waits(self):
        self.assertEqual(self.rows(["a"], ["gone"]), ["vocabulary:x#1", "passage:p"])

    def test_a_new_sentence_at_the_same_place_does_not_wait(self):
        self.assertEqual(self.rows(["a"], ["b"], passage=()), [])

    def test_the_place_follows_the_sentence(self):
        self.assertEqual(self.rows(["gone"], ["a"], passage=()), ["vocabulary:x#0"])


class SourceFilesTest(unittest.TestCase):
    """The files after `python -m wordlist.references`."""
    @classmethod
    def setUpClass(cls):
        cls.live = {w["slug"] for w in json.loads((BUILD / "word_list.json").read_text(encoding="utf-8"))["words"]}
        cls.draft = json.loads(refs.DRAFT.read_text(encoding="utf-8"))["references"]

    def test_each_link_is_live_or_in_the_draft(self):
        waiting = {d["id"] for d in self.draft}
        dead = {k.where for k in refs.links(refs.load_sources(), self.live) if k.slug not in self.live}
        self.assertEqual(dead, waiting)

    def test_a_second_run_changes_nothing(self):
        sources = refs.load_sources()
        before = json.dumps(sources._asdict(), ensure_ascii=False)
        got = refs.resolve_files(sources)
        self.assertEqual(json.dumps(sources._asdict(), ensure_ascii=False), before)
        self.assertEqual(got.draft, self.draft)

    def test_the_jlpt_reference_names_live_words(self):
        reference = json.loads((BUILD / "jlpt_reference.json").read_text(encoding="utf-8"))
        for level in ("N5", "N4"):
            self.assertGreater(len(reference[level]["vocabulary"]), 600)
            self.assertLessEqual(set(reference[level]["vocabulary"]), self.live)

    def test_no_file_reads_the_old_skeleton(self):
        found = subprocess.run(["git", "grep", "-l", "vocab_skeleton.json", "--", "*.py", "*.ts", "*.tsx", "*.mjs", "*.sh", "*.yml"],
                               cwd=BUILD.parents[1], capture_output=True, text=True).stdout.split()
        self.assertEqual([f for f in found if not f.endswith("test_references.py")], [])


if __name__ == "__main__":
    unittest.main()

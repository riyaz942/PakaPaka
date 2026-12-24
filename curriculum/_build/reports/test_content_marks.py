# curriculum/_build/reports/test_content_marks.py
# -*- coding: utf-8 -*-
import contextlib
import io
import os
import sys
import unittest

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]

import content_marks as cm  # noqa: E402
from levels import load_ladder  # noqa: E402
from wordlist import testing  # noqa: E402
from wordlist.beginner import NEGATIVE_CASES  # noqa: E402
from wordlist.cues import load_cues  # noqa: E402


def item(slug, form, level, **more):
    return {"slug": slug, "primary_form": form, "level": level, "sort_order": level * 10, "meaning": slug, "accepted_answers": [], **more}


def reading(text):
    return [{"answer_type": "reading", "answer_text": text}]


def example(text, *slugs):
    return {"japanese": text, "vocabulary_slugs": list(slugs)}


SPEECH, FIVE, MOUTH, SELF = (item(s, f, 1) for s, f in (("speech", "言"), ("five", "五"), ("mouth", "口"), ("oneself", "吾")))


def data(**change):
    """One kept item of each kind, all correct, and `change` on top of it."""
    items = {"radical": [SPEECH, SELF], "kanji": [item("language", "語", 3, meaning_mnemonic="<radical>speech</radical> by <radical>oneself</radical>")],
             "vocabulary": [item("mizu", "水", 5, example_sentences=[example("水です。", "mizu")])], "grammar": [item("desu", "です", 1, example_sentences=[])]}
    old = {("kanji", "language"): {"form": "語", "meaning": "language", "deps": ["radical:speech", "radical:oneself"]},
           ("radical", "speech"): {"form": "言", "meaning": "speech", "deps": []}, ("radical", "oneself"): {"form": "吾", "meaning": "oneself", "deps": []},
           ("vocabulary", "mizu"): {"form": "水", "meaning": "mizu", "deps": []}, ("grammar", "desu"): {"form": "です", "meaning": "desu", "deps": []}}
    base = {"items": items, "passages": [], "old": old, "parts": {"language": [SPEECH, SELF]}, "draft": [], "counters": {}}
    return cm.Data(**{**base, **change})


def words(*new, old=()):
    """`data()` with these words; those in `old` are kept words with an unchanged card."""
    d = data()
    kept = {("vocabulary", w["slug"]): {"form": w["primary_form"], "meaning": w["meaning"], "deps": []} for w in new if w["slug"] in old}
    return d._replace(items={**d.items, "vocabulary": list(new)}, old={**d.old, **kept})


def mark(d, key):
    return cm.content_marks(d)[key]["mark"]


class MarkTest(unittest.TestCase):
    def test_keep_new_and_no_content(self):
        got = cm.content_marks(words(item("mizu", "水", 5, meaning_mnemonic="x"), item("v-shin", "新", 5), item("ame", "雨", 5), old=("mizu", "ame")))
        self.assertEqual((got["vocabulary:mizu"], got["vocabulary:v-shin"]["mark"]), ({"mark": "keep", "reasons": []}, "new"))
        self.assertNotIn("vocabulary:ame", got)  # a kept word with no content has nothing to mark
        self.assertEqual(got["kanji:language"]["mark"], "keep")

    def test_changed_parts(self):
        d = data(parts={"language": [SPEECH, FIVE, MOUTH]})
        self.assertEqual(mark(d, "kanji:language"), "regenerate-parts")
        self.assertIn("言 吾 -> 言 五 口", cm.content_marks(d)["kanji:language"]["reasons"][0])

    def test_a_tag_that_names_no_part(self):
        kanji = item("language", "語", 3, meaning_mnemonic="<radical>speech</radical> of <radical>five</radical>")
        d = data()
        self.assertEqual(mark(d._replace(items={**d.items, "kanji": [kanji]}), "kanji:language"), "regenerate-wrong-part")

    def test_a_changed_card_meaning(self):
        d = data()
        d.old[("vocabulary", "mizu")] = {"form": "水", "meaning": "cold water", "deps": []}
        self.assertEqual(mark(d, "vocabulary:mizu"), "regenerate-meaning")

    def test_an_example_with_a_later_word(self):
        d = words(item("pan", "パン", 5, example_sentences=[example("牛乳とパン", "pan", "gyuunyuu")]), item("gyuunyuu", "牛乳", 12), old=("pan",))
        self.assertEqual(cm.content_marks(d)["vocabulary:pan"],
                         {"mark": "regenerate-later-word", "reasons": ["regenerate-later-word: example 1 uses 牛乳 (level 12)"]})

    def test_a_pointer_to_a_later_word_and_to_a_word_that_left(self):
        note = "You already know this reading of 渡 from 渡る, so it is <reading>わたす</reading>."
        hand = item("watasu", "渡す", 7, reading_mnemonic=note)
        self.assertEqual(mark(words(hand, item("wataru", "渡る", 8), old=("watasu", "wataru")), "vocabulary:watasu"), "regenerate-later-pointer")
        self.assertEqual(mark(words(hand, item("wataru", "渡る", 6), old=("watasu", "wataru")), "vocabulary:watasu"), "keep")
        gone = words(hand, old=("watasu",))
        gone.old[("vocabulary", "wataru")] = {"form": "渡る", "meaning": "x", "deps": []}
        self.assertEqual(mark(gone, "vocabulary:watasu"), "regenerate-later-pointer")

    def test_a_pointer_takes_the_earliest_word_of_its_spelling(self):
        we = item("watashitachi", "私たち", 3, reading_mnemonic="You already know 私 reads わたし.")
        d = words(we, item("v-watakushi", "私", 20), item("watashi", "私", 1), old=("watashitachi",))
        self.assertEqual(mark(d, "vocabulary:watashitachi"), "keep")

    def test_references_that_wait_in_the_draft(self):
        d = data(draft=[{"id": "passage:kagi", "old_slug": "kagi", "text": "鍵"}, {"id": "grammar:desu#2", "old_slug": "kagi", "text": "鍵"}])
        got = cm.content_marks(d)
        self.assertEqual((got["passage:kagi"]["mark"], got["grammar:desu"]["mark"]), ("regenerate-retired-link",) * 2)

    def test_a_passage_with_a_retired_or_a_later_word(self):
        passage = {"slug": "p", "level": 4, "vocabulary_slugs": ["mizu"], "word_spans": [], "grammar_slugs": ["desu"]}
        self.assertEqual(mark(data(passages=[passage]), "passage:p"), "regenerate-later-word")
        self.assertEqual(mark(data(passages=[{**passage, "level": 5, "vocabulary_slugs": ["kagi"]}]), "passage:p"), "regenerate-retired-link")
        self.assertEqual(mark(data(passages=[{**passage, "level": 5}]), "passage:p"), "keep")

    def test_a_starter_example(self):
        hello = item("konnichiwa", "こんにちは", 1, starter_order=1)
        first = item("hajimemashite", "はじめまして", 1, starter_order=2, example_sentences=[example("はじめまして。よろしく。")])
        nice = item("yoroshiku", "よろしく", 1, starter_order=3, example_sentences=[example("はじめまして。よろしく。")])
        got = words(hello, first, nice, old=("hajimemashite", "yoroshiku"))
        self.assertEqual((mark(got, "vocabulary:hajimemashite"), mark(got, "vocabulary:yoroshiku")), ("regenerate-starter-example", "keep"))

    def test_a_counter_needs_its_counting_table(self):
        counters = {"匹": {"citation": "ひき", "readings": {"1": {"kind": "change", "read": ["いっぴき"]}, "2": {"kind": "regular", "read": ["にひき"]}}}}
        hiki = item("hiki", "匹", 6, mnemonic_text="x", accepted_answers=reading("ひき"))
        self.assertEqual(mark(words(hiki, old=("hiki",))._replace(counters=counters), "vocabulary:hiki"), "needs-counting-table")
        shown = {**hiki, "description": "一匹 いっぴき, 二匹 にひき"}
        self.assertEqual(mark(words(shown, old=("hiki",))._replace(counters=counters), "vocabulary:hiki"), "keep")

    def test_a_book_is_not_the_counter(self):
        counters = {"本": {"citation": "ほん", "readings": {"1": {"kind": "change", "read": ["いっぽん"]}}}}
        book, long = item("hon", "本", 1, mnemonic_text="x", accepted_answers=reading("ほん")), item("hon-counter", "本", 2, mnemonic_text="x", accepted_answers=reading("ほん"))
        long["meaning"] = "long objects (counter)"
        d = words(book, long, old=("hon", "hon-counter"))._replace(counters=counters)
        self.assertEqual((mark(d, "vocabulary:hon"), mark(d, "vocabulary:hon-counter")), ("keep", "needs-counting-table"))

    def test_one_item_with_two_problems_shows_both(self):
        d = data(parts={"language": [SPEECH, FIVE, MOUTH]})
        self.assertEqual([r.split(":")[0] for r in cm.content_marks(d)["kanji:language"]["reasons"]], ["regenerate-parts", "regenerate-wrong-part"])


class GateTest(unittest.TestCase):
    def rows(self, d, **decisions):
        return {name: (len(found), found) for name, found in cm.content_gate(d, cm.content_marks(d)).items()}

    def test_marks_and_the_draft_count(self):
        late = words(item("pan", "パン", 5, example_sentences=[example("牛乳とパン", "pan", "gyuunyuu")]), item("gyuunyuu", "牛乳", 12), old=("pan",))
        self.assertEqual(self.rows(late)["content that uses a later word"][0], 1)
        self.assertEqual(self.rows(data())["content that uses a later word"][0], 0)
        self.assertEqual(self.rows(data(draft=[{"id": "passage:kagi", "old_slug": "kagi", "text": "鍵"}]))["references that wait in the draft"][0], 1)

    def test_a_kept_word_that_gains_a_kanji(self):
        d = words(item("megane", "眼鏡", 5), old=("megane",))
        d.old[("vocabulary", "megane")]["form"] = "メガネ"
        self.assertEqual(self.rows(d)["kept words that gain a kanji"][1], ["メガネ -> 眼鏡"])

    def test_exceptions_that_nobody_decided(self):
        rows = cm.decision_gate({"words": {"飴(あめ)": {"decision": "pending"}, "x(x)": {"decision": "leave-out"}}, "rows": {}}, missing=[],
                                manifest={"status": "approved"}, cues={})
        self.assertEqual(rows["JLPT exceptions without a decision"], ["飴(あめ)"])

    def test_the_manifest_and_the_cues_need_a_person(self):
        cue = {"text": "これは【本】です", "readings": {}}
        rows = cm.decision_gate({"words": {}, "rows": {}}, missing=[], manifest={"status": "proposal"}, cues={"hon": cue})
        self.assertEqual((len(rows["beginner words that nobody approved"]), rows["review cues that nobody read"]), (1, ["これは【本】です (hon)"]))
        read = {**cue, "reviewed": {"text": cue["text"], "readings": {}, "meaning": "book"}}
        rows = cm.decision_gate({"words": {}, "rows": {}}, missing=[], manifest={"status": "approved"}, cues={"hon": read})
        self.assertFalse(any(rows.values()))

    def test_the_radicals_and_kanji_that_leave(self):
        d = data()
        d.old.update({("radical", "gone"): {"form": "尗", "meaning": "younger", "deps": [], "level": 9}, ("vocabulary", "word"): {"form": "犬", "meaning": "dog", "deps": [], "level": 2}})
        self.assertEqual(cm.retired_parts(d)["rows"], [["radical", "尗", "younger", 9]])

    def test_only_a_release_fails(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            codes = [cm.finish({"references that wait in the draft": ["passage:kagi"]}, release) for release in (True, False)] + [cm.finish({"x": []}, True)]
        self.assertEqual(codes, [1, 0, 0])
        self.assertIn("passage:kagi", out.getvalue())


@unittest.skipUnless(testing.golden(), "needs the archives and the saved state of the approved list")
class ReviewTablesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ladder, cls.cues = load_ladder(), load_cues()

    def rows(self, table, late=(), cues=None):
        ladder = {**self.ladder, "vocabulary": {**self.ladder["vocabulary"], **{s: {"level": 60, "sort_order": 1} for s in late}}}
        found = {t["id"]: t for t in cm.review_tables(testing.word_list(), testing.tagger(), ladder, cues or self.cues)}[table]
        return [dict(zip(found["cols"], r)) for r in found["rows"]]

    def test_each_sentence_has_its_result(self):
        rows = self.rows("beginner-sentences")
        self.assertEqual(len(rows), sum(len(o["sentences"]) for o in testing.word_list().layer.objectives))
        self.assertEqual({r["Result"] for r in rows}, {"pass"})
        late = next(r for r in self.rows("beginner-sentences", late=["kau-v"]) if r["Sentence"] == "本を二冊買いました。")
        self.assertEqual((late["Result"], late["Words above the level"]), ("FAIL", "買う·60"))

    def test_each_negative_case_has_its_result(self):
        rows = self.rows("negative-cases")
        self.assertEqual((len(rows), {r["Result"] for r in rows}), (len(NEGATIVE_CASES), {"ok"}))

    def test_each_cue_has_its_check(self):
        rows = {r["Cue"]: r for r in self.rows("cues")}
        self.assertEqual((rows["これは【本】です"]["Check"], rows["これは【本】です"]["Read by a person"]), ("ok", "yes"))
        self.assertEqual(rows["ペンを二【本】"]["Read by a person"], "no")
        self.assertIn("words above level", {r["Cue"]: r for r in self.rows("cues", late=["taberu"])}["【何】を食べますか"]["Check"])

    def test_the_words_with_no_cue(self):
        missing = {r["Id"] for r in self.rows("cues-missing")}
        self.assertIn("v-watakushi", missing)
        self.assertNotIn("hon-counter", missing)


class LevelTestTest(unittest.TestCase):
    WORDS = [item("mizu", "水", 2, accepted_answers=reading("みず")), item("ocha", "お茶", 2, accepted_answers=reading("おちゃ")), item("yasui", "安い", 9, accepted_answers=reading("やすい"))]
    POINTS = [item("desu", "です", 1), item("ka-question", "か", 1)]

    def check(self, **change):
        passage = {"slug": "p", "level": 2, "body": "水です。", "vocabulary_slugs": ["mizu"], "grammar_slugs": ["desu"],
                   "word_spans": [{"vocabulary_slug": "mizu", "start": 0, "end": 1}], "questions": [{"prompt": "水ですか。"}], **change}
        return cm.level_test_problems(passage, self.WORDS, self.POINTS, names=["ミナ"])

    def test_a_correct_passage(self):
        self.assertEqual(self.check(), [])
        self.assertEqual(self.check(questions=[{"prompt": "ミナですか。"}]), [])

    def test_a_late_word_in_a_question(self):
        self.assertIn("安い", " ".join(self.check(questions=[{"prompt": "安いですか。"}])))

    def test_a_declared_word_and_point_that_the_text_does_not_use(self):
        got = " ".join(self.check(vocabulary_slugs=["mizu", "ocha"], grammar_slugs=["desu", "ka-question"]))
        self.assertIn("ocha", got)
        self.assertIn("ka-question", got)


if __name__ == "__main__":
    unittest.main()

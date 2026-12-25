# curriculum/_build/reports/test_content_marks.py
# -*- coding: utf-8 -*-
import contextlib
import copy
import io
import json
import os
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]

import content_marks as cm  # noqa: E402
from levels import load_ladder  # noqa: E402
from wordlist import final_checks, testing  # noqa: E402
from wordlist.beginner import NEGATIVE_CASES  # noqa: E402
from wordlist.cues import load_cues  # noqa: E402


def item(slug, form, level, **more):
    return {"slug": slug, "primary_form": form, "level": level, "sort_order": level * 10, "meaning": slug, "accepted_answers": [], **more}


def approved():
    """The real manifest, with a release approval of its list and text."""
    manifest = final_checks.load_manifest()
    return {**manifest, "approvals": {"release": {"list": manifest["list"], "items_sha256": manifest["items_sha256"]}}}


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
    base = {"items": items, "passages": [], "old": old, "parts": {"language": [SPEECH, SELF]}, "draft": [], "counters": {},
            "needs": {}, "rejected": {}, "manifest": {"items": [], "items_sha256": final_checks.items_hash([])}}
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

    def test_a_new_story_that_names_each_part_loses_the_parts_mark(self):
        kanji = item("language", "語", 3, meaning_mnemonic="<radical>speech</radical> <radical>five</radical> <radical>mouth</radical>")
        self.assertEqual(mark(data(parts={"language": [SPEECH, FIVE, MOUTH]}, items={**data().items, "kanji": [kanji]}), "kanji:language"), "keep")

    def test_a_story_that_uses_a_rejected_name(self):
        weekday = item("weekday", "曜", 3, meaning="day of the week", meaning_mnemonic="A <kanji>weekday</kanji>.")
        monday = item("getsuyoubi", "月曜日", 3, meaning_mnemonic='The <kanji form="曜">weekday</kanji> of the <kanji form="月">moon</kanji>.')
        d = words(monday, old=("getsuyoubi",))
        d = d._replace(items={**d.items, "kanji": [weekday]}, rejected={"曜": {"weekday"}},
                       old={**d.old, ("kanji", "weekday"): {"form": "曜", "meaning": "day of the week", "deps": []}})
        self.assertEqual((mark(d, "kanji:weekday"), mark(d, "vocabulary:getsuyoubi")), ("regenerate-meaning", "regenerate-wrong-part"))

    def test_a_tag_that_names_no_part(self):
        kanji = item("language", "語", 3, meaning_mnemonic="<radical>speech</radical> of <radical>five</radical>")
        d = data()
        self.assertEqual(mark(d._replace(items={**d.items, "kanji": [kanji]}), "kanji:language"), "regenerate-wrong-part")

    def test_a_changed_card_meaning(self):
        d = data()
        d.old[("vocabulary", "mizu")] = {"form": "水", "meaning": "cold water", "deps": []}
        self.assertEqual(mark(d, "vocabulary:mizu"), "regenerate-meaning")

    def test_a_story_that_names_a_word_of_the_new_card_stays(self):
        for story, want in (("You go <vocabulary>to see</vocabulary> it.", "keep"), ("You go <vocabulary>to stare</vocabulary>.", "regenerate-meaning")):
            d = words(item("miru", "見る", 5, meaning="to see / to watch", meaning_mnemonic=story), old=("miru",))
            d.old[("vocabulary", "miru")] = {"form": "見る", "meaning": "to see", "deps": []}
            self.assertEqual(mark(d, "vocabulary:miru"), want)

    def test_an_example_with_a_later_word(self):
        d = words(item("pan", "パン", 5, example_sentences=[example("牛乳とパン", "pan", "gyuunyuu")]), item("gyuunyuu", "牛乳", 12), old=("pan",))
        self.assertEqual(cm.content_marks(d)["vocabulary:pan"],
                         {"mark": "regenerate-later-word", "reasons": ["regenerate-later-word: example 1 uses 牛乳 (level 12)"]})

    def test_an_example_with_a_later_word_and_no_link_to_it(self):
        """The release check must see what the work list sees."""
        d = words(item("ocha", "お茶", 1, example_sentences=[example("彼女のお茶です。", "ocha")]), old=("ocha",))
        self.assertEqual(cm.content_marks(d)["vocabulary:ocha"],
                         {"mark": "regenerate-later-word", "reasons": ["regenerate-later-word: example 1 uses 彼女 (level 5)"]})

    def test_an_example_with_grammar_above_its_level(self):
        d = words(item("mizu", "水", 1, example_sentences=[example("水です。", "mizu"), example("水をどうぞ。", "mizu")]), old=("mizu",))
        got = cm.content_marks(d)["vocabulary:mizu"]
        self.assertEqual(got["mark"], "regenerate-later-grammar")
        self.assertIn("example 2 uses", got["reasons"][0])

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

    def test_a_new_item_keeps_the_mark_new_and_shows_its_problems(self):
        hello, eat = item("konnichiwa", "こんにちは", 1, starter_order=1), item("taberu", "食べる", 2)
        new = item("v-soudesu", "そうです", 1, starter_order=2, example_sentences=[example("そうです。食べる。", "taberu")])
        got = cm.content_marks(words(hello, new, eat))["vocabulary:v-soudesu"]
        self.assertEqual((got["mark"], [r.split(":")[0] for r in got["reasons"]]), ("new", ["new", "regenerate-starter-example", "regenerate-later-word"]))
        self.assertIn("食べる (level 2)", got["reasons"][2])

    def test_a_new_kanji_with_a_tag_that_names_no_part(self):
        kanji = item("v-new", "吾", 3, meaning_mnemonic="<radical>five</radical>")
        d = data(parts={"language": [SPEECH, SELF], "v-new": [SPEECH]})
        got = cm.content_marks(d._replace(items={**d.items, "kanji": [*d.items["kanji"], kanji]}))["kanji:v-new"]
        self.assertEqual((got["mark"], len(got["reasons"])), ("new", 2))
        self.assertIn("regenerate-wrong-part", got["reasons"][1])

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

    def test_a_release_sees_the_problems_of_new_items(self):
        new = item("v-soudesu", "そうです", 1, starter_order=1, example_sentences=[example("食べる。", "taberu")])
        rows = self.rows(words(new, item("taberu", "食べる", 2)))
        self.assertEqual((rows["starter examples with other words"][0], rows["content that uses a later word"][0]), (1, 1))

    def test_a_kept_word_that_gains_a_kanji(self):
        d = words(item("megane", "眼鏡", 5), old=("megane",))
        d.old[("vocabulary", "megane")]["form"] = "メガネ"
        self.assertEqual(self.rows(d)["kept words that gain a kanji"][1], ["メガネ -> 眼鏡"])

    def test_a_story_that_no_longer_fits_is_not_reviewed(self):
        for status, want in (("reviewed", ["vocabulary:mizu: the card was \"cold water\" and is now \"mizu\""]), ("flagged_for_rewrite", [])):
            d = words(item("mizu", "水", 5, meaning_mnemonic="x", _meta={"review_status": status}), old=("mizu",))
            d.old[("vocabulary", "mizu")]["meaning"] = "cold water"
            self.assertEqual(self.rows(d)["reviewed stories that no longer fit their card"][1], want)

    def test_a_deferred_pair_stays_open_until_it_is_one_prompt_group(self):
        name, stop, resign = "deferred pairs with no prompt group", *cm.DEFERRED_PAIRS["やめる / 辞める"]
        pair = lambda *groups: words(*(item(s, s, 3, prompt_group=g) for s, g in zip((stop, resign), groups)))  # noqa: E731
        self.assertEqual(self.rows(data())[name][0], 5)
        self.assertEqual([self.rows(pair(*g))[name][0] for g in ((None, None), ("やめる", None), ("やめる", "やめる"))], [5, 5, 4])

    def test_exceptions_that_nobody_decided(self):
        rows = cm.decision_gate({"words": {"飴(あめ)": {"decision": "pending"}, "x(x)": {"decision": "leave-out"}}, "rows": {}}, missing=[],
                                manifest=approved(), cues={})
        self.assertEqual(rows["JLPT exceptions without a decision"], ["飴(あめ)"])

    def test_the_manifest_and_the_cues_need_a_person(self):
        cue = {"text": "これは【本】です", "readings": {}}
        rows = cm.decision_gate({"words": {}, "rows": {}}, missing=[], manifest=final_checks.load_manifest(), cues={"hon": cue})
        self.assertEqual((len(rows["beginner words that nobody approved"]), rows["review cues that no human read"]), (1, ["これは【本】です (hon)"]))
        by = lambda who: {**cue, "reviewed": {"text": cue["text"], "readings": {}, "meaning": "book", "by": who}}  # noqa: E731
        read = by("operator")
        self.assertEqual(cm.decision_gate({"words": {}, "rows": {}}, [], approved(), {"hon": by("AI review")})["review cues that no human read"], ["これは【本】です (hon)"])
        rows = cm.decision_gate({"words": {}, "rows": {}}, missing=[], manifest=approved(), cues={"hon": read})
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


class DatabaseTest(unittest.TestCase):
    def check(self, *rows):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "curriculum.db")
            with contextlib.closing(sqlite3.connect(path)) as db:
                db.execute("CREATE TABLE items (item_type TEXT, level INTEGER)")
                db.executemany("INSERT INTO items VALUES (?, ?)", rows)
                db.commit()
            return cm.database_problems(data().items, path)

    def test_the_compiled_counts(self):
        right = [("radical", 1), ("radical", 1), ("kanji", 3), ("vocabulary", 5), ("grammar", 1)]
        self.assertEqual(self.check(*right), [])
        self.assertEqual(self.check(*right, ("vocabulary", 5)), ["vocabulary level 5: 1 in items.json, 2 in curriculum.db"])
        self.assertEqual(self.check(*right[:2], *right[3:]), ["kanji level 3: 1 in items.json, 0 in curriculum.db"])

    def test_a_file_that_is_no_database(self):
        with tempfile.TemporaryDirectory() as folder:
            pointer = Path(folder, "curriculum.db")
            pointer.write_text("version https://git-lfs.github.com/spec/v1\n" * 40, encoding="utf-8")
            self.assertEqual(len(cm.database_problems(data().items, pointer)), 1)
            self.assertEqual(len(cm.database_problems(data().items, Path(folder, "missing.db"))), 1)


class ApprovalGateTest(unittest.TestCase):
    """The release approval belongs to one list and one text of it."""

    def found(self, **change):
        manifest = {**json.loads(final_checks.MANIFEST.read_text(encoding="utf-8")), **change}
        return cm.decision_gate({"words": {}, "rows": {}}, [], manifest, {})["beginner words that nobody approved"]

    def test_the_word_approved_is_not_enough(self):
        self.assertTrue(self.found(status="approved"))
        self.assertTrue(self.found(status="approved", list="another-list"))

    def test_a_release_approval_for_this_list_and_this_text(self):
        now = json.loads(final_checks.MANIFEST.read_text(encoding="utf-8"))
        right = {"list": now.get("list"), "items_sha256": now["items_sha256"]}
        approvals = lambda **release: {"content": right, "release": {**right, **release}}  # noqa: E731
        self.assertEqual(self.found(approvals=approvals()), [])
        self.assertTrue(self.found(approvals=approvals(list="another-list")))
        self.assertTrue(self.found(approvals=approvals(items_sha256="0" * 64)))
        self.assertTrue(self.found(approvals={"content": right, "release": None}))


@unittest.skipUnless(testing.HAS_SOURCES, testing.NEEDS_SOURCES)
class GeneratedBeginnerItemsTest(unittest.TestCase):
    """The release checks read the generated beginner items, not only the word list."""

    @classmethod
    def setUpClass(cls):
        cls.data, cls.ladder = cm.load_data(), load_ladder()
        cls.before = cls.gate(cls.data)

    @classmethod
    def gate(cls, d):
        return {**cm.content_gate(d, {}), **cm.list_gate(testing.word_list(), testing.tagger(), cls.ladder, d.items, load_cues())}

    def after(self, slug, change):
        rows = [copy.deepcopy(w) if w["slug"] == slug else w for w in self.data.items["vocabulary"]]
        change(next(w for w in rows if w["slug"] == slug))
        got = self.gate(self.data._replace(items={**self.data.items, "vocabulary": rows}))
        return [x for name, found in got.items() for x in found if x not in self.before[name]]

    def test_a_changed_meaning_of_a_starter(self):
        found = self.after("konnichiwa", lambda w: w.update(meaning="good night"))
        self.assertTrue(any("こんにちは" in x and "good night" in x for x in found), found)

    def test_two_starters_that_change_places(self):
        rows = copy.deepcopy(self.data.items["vocabulary"])
        a, b = (next(w for w in rows if w.get("starter_order") == n) for n in (1, 2))
        for field in ("sort_order", "starter_order"):
            a[field], b[field] = b[field], a[field]
        found = self.gate(self.data._replace(items={**self.data.items, "vocabulary": rows}))
        new = [x for name, xs in found.items() for x in xs if x not in self.before[name]]
        self.assertEqual({w for w in ("こんにちは", "はじめまして") if any(w in x for x in new)}, {"こんにちは", "はじめまして"}, new)

    def test_a_kanji_that_a_word_does_not_require_any_more(self):
        needs = {**self.data.needs, "nihongo": [k for k in self.data.needs["nihongo"] if k != "book"]}
        self.assertTrue(any("nihongo" in x and "kanji" in x for x in cm.content_gate(self.data._replace(needs=needs), {})["beginner items that differ from the reviewed words"]))

    def test_a_changed_reading_label_and_level(self):
        def other_reading(w):
            next(a for a in w["accepted_answers"] if a["answer_type"] == "reading")["answer_text"] = "へんなよみ"
        self.assertTrue(any("へんなよみ" in x for x in self.after("nihongo", other_reading)))
        self.assertTrue(any("rude" in x for x in self.after("konnichiwa", lambda w: w.update(register_label="rude"))))
        self.assertTrue(any("nihongo" in x for x in self.after("nihongo", lambda w: w.update(level=9))))


@unittest.skipUnless(testing.HAS_SOURCES, testing.NEEDS_SOURCES)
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
        self.assertEqual((rows["これは【本】です"]["Check"], rows["これは【本】です"]["Reviewed by"]), ("ok", "AI review"))
        self.assertEqual(rows["ペンを二【本】"]["Reviewed by"], "nobody")
        self.assertIn("words above level", {r["Cue"]: r for r in self.rows("cues", late=["taberu"])}["【何】を食べますか"]["Check"])

    def test_the_words_with_no_cue(self):
        missing = {r["Id"] for r in self.rows("cues-missing")}
        self.assertIn("v-watakushi", missing)
        self.assertNotIn("hon-counter", missing)


class LevelTestTest(unittest.TestCase):
    WORDS = [item("mizu", "水", 2, accepted_answers=reading("みず")), item("ocha", "お茶", 2, accepted_answers=reading("おちゃ")), item("yasui", "安い", 9, accepted_answers=reading("やすい"))]
    POINTS = [item("desu", "です", 1), item("ka-question", "か", 1)]

    def check(self, words=(), **change):
        passage = {"slug": "p", "level": 2, "body": "水です。", "vocabulary_slugs": ["mizu"], "grammar_slugs": ["desu"],
                   "word_spans": [{"vocabulary_slug": "mizu", "start": 0, "end": 1}], "questions": [{"prompt": "水ですか。"}], **change}
        return cm.level_test_problems(passage, [*self.WORDS, *words], self.POINTS, names=["ミナ"])

    def test_a_correct_passage(self):
        self.assertEqual(self.check(), [])
        self.assertEqual(self.check(questions=[{"prompt": "ミナですか。"}]), [])

    def test_a_late_word_in_a_question(self):
        self.assertIn("安い", " ".join(self.check(questions=[{"prompt": "安いですか。"}])))

    def test_a_passage_with_no_declarations(self):
        got = " ".join(self.check(vocabulary_slugs=[], grammar_slugs=[], word_spans=[]))
        self.assertIn("水", got)
        self.assertIn("desu", got)

    def test_an_undeclared_sentence_after_the_text(self):
        got = " ".join(self.check(body="水です。お茶ですか。"))
        self.assertIn("お茶", got)
        self.assertIn("ka-question", got)

    def test_an_ending_is_not_the_word_with_its_spelling(self):
        so = item("v-sou", "そう", 1, accepted_answers=reading("そう"))
        self.assertEqual([x for x in self.check(words=[so], body="水です。楽しそうでした。") if "そう" in x and "declare" in x], [])
        self.assertIn("そう", " ".join(x for x in self.check(words=[so], body="水です。そう思う。") if "declare" in x))

    def test_a_word_in_the_list_with_no_link_in_the_text(self):
        self.assertIn("水", " ".join(self.check(word_spans=[])))

    def test_a_link_to_the_wrong_place(self):
        self.assertIn("mizu", " ".join(self.check(word_spans=[{"vocabulary_slug": "mizu", "start": 1, "end": 2}])))

    def test_a_late_word_in_the_title(self):
        self.assertIn("安い", " ".join(self.check(title="安い水")))

    def test_a_declared_word_and_point_that_the_text_does_not_use(self):
        got = " ".join(self.check(vocabulary_slugs=["mizu", "ocha"], grammar_slugs=["desu", "ka-question"]))
        self.assertIn("ocha", got)
        self.assertIn("ka-question", got)


if __name__ == "__main__":
    unittest.main()

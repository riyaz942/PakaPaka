# curriculum/_build/wordlist/test_build.py
# -*- coding: utf-8 -*-
import contextlib
import copy
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from wordlist import build, n1_review, report, testing
from wordlist.baseline import load_baseline
from wordlist.build import BuildError, check_exceptions, count_word, merge_queues, n1_target, replacements


class QueueTest(unittest.TestCase):
    def test_three_of_four_places_go_to_the_jlpt_words(self):
        order = merge_queues([1, 2, 3, 4, 5, 6], [91, 92], sizes=[8], early_share=0.75, late_share=0.7)
        self.assertEqual(order, [1, 2, 91, 3, 4, 92, 5, 6])

    def test_a_word_in_both_queues_comes_once(self):
        self.assertEqual(merge_queues([1, 2, 3], [2, 9], sizes=[4], early_share=0.75, late_share=0.7), [1, 2, 9, 3])

    def test_the_late_share_starts_after_level_20(self):
        order = merge_queues(list(range(100)), list(range(100, 200)), sizes=[1] * 20 + [10], early_share=1.0, late_share=0.5)
        self.assertEqual((sum(x >= 100 for x in order[:20]), sum(x >= 100 for x in order[20:])), (0, 5))

    def test_the_n1_target_is_never_rounded_down(self):
        self.assertEqual((n1_target(2666), n1_target(2657), n1_target(10)), (2133, 2126, 8))


class ExceptionTest(unittest.TestCase):
    missing = {"飴(あめ)": "N5"}

    def test_a_missing_word_needs_an_entry(self):
        self.assertEqual(check_exceptions(self.missing, {}), (["N5 飴(あめ)"], []))

    def test_a_pending_decision_is_reported(self):
        self.assertEqual(check_exceptions(self.missing, {"飴(あめ)": {"decision": "pending"}}), ([], ["N5 飴(あめ)"]))
        self.assertEqual(check_exceptions(self.missing, {"飴(あめ)": {"decision": "leave-out"}}), ([], []))

    def test_a_decision_that_did_not_work_fails(self):
        for decision in ("kana", "add-kanji"):
            self.assertEqual(check_exceptions(self.missing, {"飴(あめ)": {"decision": decision}})[0], [f"N5 飴(あめ): the decision is {decision}, but the list does not teach it"])


class AnswerTest(unittest.TestCase):
    """The app compares an answer with each stored text as a whole."""

    def test_each_stored_text_holds_one_answer(self):
        self.assertEqual(build._single("to see / watch", ["to look at; to view", "to see"]), ["to look at", "to view", "to watch"])
        self.assertEqual(build._single("still (not yet)", ["still", "yet (with a negative)"]), ["yet"])


class CountWordTest(unittest.TestCase):
    def test_a_regular_count_leaves_and_the_others_stay(self):
        got = {w: count_word(*w, jlpt=False, keep={"何時": "a question word"}) for w in
               (("七時", "しちじ"), ("一人", "ひとり"), ("四月", "しがつ"), ("何時", "なんじ"), ("三人", "さんにん"), ("五時", "ごじ"), ("十分", "じゅうぶん"))}
        self.assertEqual({w[0]: (c.kind, c.keep) for w, c in got.items()},
                         {"七時": ("change", True), "一人": ("lexical", True), "四月": ("change", True), "何時": ("regular", True),
                          "三人": ("regular", False), "五時": ("regular", False), "十分": ("not a count", True)})
        self.assertIsNone(count_word("一生", "いっしょう", jlpt=False, keep={}))
        self.assertTrue(count_word("三人", "さんにん", jlpt=True, keep={}).keep)


class ReplacementTest(unittest.TestCase):
    def test_the_passages_of_the_content_project_stay(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "replacements.json"
            path.write_text(json.dumps({"items": {"vocabulary:x": "vocabulary:y"}, "passages": {"a": "b"}}))
            self.assertEqual(replacements({"shi": "yon"}, path), {"items": {"vocabulary:shi": "vocabulary:yon"}, "passages": {"a": "b"}})

    def test_two_words_cannot_give_their_progress_to_one_word(self):
        with self.assertRaisesRegex(BuildError, "yon"):
            replacements({"shi": "yon", "yo": "yon"}, Path("/nonexistent"))


class CommandTest(unittest.TestCase):
    def test_missing_sources_give_exit_2_and_the_command(self):
        with tempfile.TemporaryDirectory() as d:
            got = subprocess.run([sys.executable, str(testing.BUILD / "wordlist/build.py"), "--data", d], capture_output=True, text=True)
        self.assertEqual(got.returncode, 2)
        self.assertIn("fetch_sources.sh, then fetch_sources.sh --wordlist", got.stderr)


@unittest.skipUnless(testing.HAS_SOURCES, testing.NEEDS_SOURCES)
class RealBuildTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.golden, cls.list = testing.golden(), testing.word_list()
        cls.words = {w["slug"]: w for w in cls.list.words}
        cls.by_name = {f"{w['form']}({w['reading']})": w for w in cls.list.words}

    def old_key(self, slug):
        w = self.words[slug]
        return slug if w["kept"] else f"seq:{w['seq']}"

    def test_the_kanji_set_equals_the_approved_list(self):
        self.assertEqual(sorted(self.list.kanji_set), self.golden["allowed"])

    def test_the_words_and_their_order_equal_the_approved_list(self):
        got = [self.old_key(w["slug"]) for w in self.list.words]
        self.assertEqual((set(self.golden["order"]) - set(got), set(got) - set(self.golden["order"])), (testing.left(), testing.came()))
        self.assertLessEqual(len(testing.filled()), len(testing.left()) + 1)  # one word more: 内 stays apart from うち
        # an added word shifts the turns of the two queues, so it moves another word by one place or two
        before = {k: i for i, k in enumerate(k for k in self.golden["order"] if k not in testing.left())}
        after = [k for k in got if k not in testing.came() | {"kagi"}]  # 鍵 is pinned now
        self.assertLessEqual(max(abs(before[k] - i) for i, k in enumerate(after)), 2 * len(testing.came()))

    def test_the_pins_equal_the_approved_list(self):
        self.assertEqual({self.old_key(s): w["pin"] for s, w in self.words.items() if w["pin"]}, {**{k: lv for k, lv in self.golden["hard"].items() if k not in testing.left()}, "hana-v": 9, "kagi": 10, "seq:1168660": 6})
        # いい天気 no longer needs 良, so its kanji slot of level 9 is free. よる "to depend on" comes with 夜, in one prompt group.

    def test_spelling_reading_card_and_label_equal_the_approved_list(self):
        decided = testing.decisions().overrides
        spelled = {testing.word_list().items.seq(testing.word_list().items.shown(n)) for n in decided["spellings"]}
        for slug, w in self.words.items():
            if self.old_key(slug) in testing.came() or w["seq"] in spelled:
                continue
            want, name = self.golden["items"][self.old_key(slug)], f"{w['form']}({w['reading']})"
            self.assertEqual((w["form"], w["reading"], name in decided["cards"] or w["meaning"], name in decided["labels"] or w["register_label"]),
                             (want["form"], want["reading"], name in decided["cards"] or want["card"], name in decided["labels"] or want["register"]), slug)

    def test_the_jlpt_numbers(self):
        self.assertEqual({lv: got[:2] for lv, got in self.list.credit.items()},
                         {5: (704, 705), 4: (648, 649), 3: (2047, 2063), 2: (1679, 1701), 1: (2173, 2665)})
        self.assertEqual(self.list.missing, [])
        self.assertEqual((sum(x["kind"] == "word" for x in self.list.exceptions), sum(x["kind"] == "row" for x in self.list.exceptions)), (8, 32))
        self.assertEqual({x["name"] for x in self.list.exceptions if x["kind"] == "word"}, {"縒り(より)", "艘(そう)",
                         "上(かみ)", "上(じょう)", "いずれ(いずれ)", "加味(かみ)", "得る(うる)", "判(はん)"})  # these six teach another sense than the row
        decided = testing.decisions().exceptions
        self.assertEqual([n for kind in ("words", "rows") for n, x in decided[kind].items() if x["decision"] == "pending"], [])

    def test_kept_merged_and_retired_words(self):
        kept = {w["kept"] for w in self.list.words if w["kept"]}
        merged = {k.split(":")[1]: v.split(":")[1] for k, v in self.list.replacements["items"].items()}
        self.assertTrue({"hon", "hon-counter"} <= kept)
        self.assertEqual([merged[s] for s in ("shi-num", "shichi-num", "ku-num")], ["yon-v", "nana-v", "kyuu-v"])
        self.assertFalse({"v-yuube", "mainen"} & set(merged))
        self.assertTrue(set(merged.values()) <= kept)
        left = {w for w in self.list.today if w not in kept}
        self.assertEqual({k for k in self.golden["order"] if not k.startswith("seq:")} & left, set())  # no word of today leaves for a new one
        self.assertEqual(len(left), 4758)

    def test_a_kept_word_keeps_its_right_answers(self):
        today = {w.slug: w for w in testing.sources().words}
        for r in self.list.words:
            if r["kept"] and r["meaning"] == today[r["slug"]].meaning:
                wrong = testing.decisions().overrides["not_accepted"].get(f"{r['form']}({r['reading']})", [])
                self.assertEqual([a for a in today[r["slug"]].accepted if a not in r["accepted"] and a not in wrong], [], r["slug"])
        self.assertIn("shopping", self.words["kaimono-suru"]["accepted"])  # 買い物 is now 買い物する
        self.assertNotIn("to suspend", self.words["v-sageru"]["accepted"])  # the card is now "to lower"
        self.assertEqual(self.words["yon-v"]["accepted"], [])  # "four (alt)" is a label

    def test_no_card_holds_a_label_and_no_slug_repeats(self):
        self.assertEqual([w["slug"] for w in self.list.words if "(alt)" in w["meaning"] or not w["meaning"]], [])
        self.assertEqual(len(self.words), len(self.list.words))
        new = {w["slug"] for w in self.list.words if not w["kept"]}
        self.assertFalse(new & {i["slug"] for i in load_baseline().items if i["kind"] == "vocabulary"})

    def test_hand_decisions(self):
        for gone in ("来た(きた)", "何を(なにを)", "体(たい)", "三人(さんにん)"):
            self.assertNotIn(gone, self.by_name)
        self.assertEqual(self.by_name["お前(おまえ)"]["wait"]["level"], 15)
        self.assertEqual(self.by_name["よう(よう)"]["wait"]["grammar"], "youni")
        self.assertEqual(self.by_name["四(よん)"]["also_read"], ["し"])
        self.assertEqual((self.by_name["一日(ついたち)"]["meaning"], self.by_name["一日(いちにち)"]["meaning"]), ("first day of the month", "one day; all day"))
        self.assertEqual((self.by_name["私(わたくし)"]["register_label"], self.by_name["私(わたくし)"]["formal"]), ("formal", True))
        self.assertTrue(self.by_name["申す(もうす)"]["formal"])
        self.assertFalse(self.by_name["奥さん(おくさん)"]["formal"])
        self.assertEqual([w["form"] for w in sorted((w for w in self.list.words if w["starter"]), key=lambda w: w["starter"])], build.load_layer().starter)

    def test_a_removed_word_is_still_taught_by_another_one(self):
        self.assertIn("体重(たいじゅう)", report.taught_by("体(たい)", self.list.words))
        self.assertEqual(report.untaught_readings({"体(たい)": "compound reading"}, [w for w in self.list.words if w["form"] == "体"]), ["体(たい)"])

    def test_an_unread_subtitle_word_stops_the_build(self):
        decisions = copy.deepcopy(testing.decisions())
        word = decisions.subtitles["kept"].pop()
        with self.assertRaisesRegex(BuildError, word.split("(")[0]):
            build.assemble(testing.sources(), decisions)

    def test_an_override_cannot_remove_an_n5_word(self):
        decisions = copy.deepcopy(testing.decisions())
        decisions.overrides["remove"]["魚(さかな)"] = "test"
        with self.assertRaisesRegex(BuildError, "魚"):
            build.assemble(testing.sources(), decisions)

    def test_a_beginner_word_with_no_dictionary_entry_stops_the_build(self):
        decisions = copy.deepcopy(testing.decisions())
        decisions.layer.objectives[0]["add"].append("ぬるぽん")
        with self.assertRaisesRegex(BuildError, "hello: ぬるぽん"):
            build.assemble(testing.sources(), decisions)

    def test_a_new_word_never_gets_the_slug_of_a_word_that_left(self):
        registry = json.loads((build.BUILD.parent / "id-registry.json").read_text(encoding="utf-8"))["items"]
        self.assertIn("vocabulary:v-kou-2", registry["retired"])  # 稿 "manuscript"
        decisions = copy.deepcopy(testing.decisions())
        decisions.overrides["add"].append("公(こう)")
        words = build.assemble(testing.sources(), decisions, build.known_slugs()).words
        slug = next(w["slug"] for w in words if (w["form"], w["reading"]) == ("公", "こう"))
        self.assertNotIn(f"vocabulary:{slug}", {**registry["retired"], **registry["ids"]})

    def test_a_word_that_leaves_and_returns_keeps_its_slug(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "word_list.json"
            word = {"seq": 5, "slug": "v-kou-9", "kept": None}
            path.write_text(json.dumps({"words": [word, {"seq": 6, "slug": "mizu", "kept": "mizu"}], "left": {"7": "v-old"}}))
            self.assertEqual(build.known_slugs(path), {5: "v-kou-9", 7: "v-old"})
            self.assertEqual(build.slugs_that_left(build.known_slugs(path), [{**word, "seq": 7}]), {5: "v-kou-9"})

    def test_a_beginner_word_that_gets_no_place_stops_the_build(self):
        decisions = copy.deepcopy(testing.decisions())
        decisions.layer.objectives[0]["add"].append("犬")
        with self.assertRaisesRegex(BuildError, "hello: 犬.*level 1"):
            build.assemble(testing.sources(), decisions)

    def test_an_override_cannot_remove_a_word_of_the_beginner_layer(self):
        pinned = [w for w in self.list.words if w["source"].startswith("layer:") and (w["jlpt"] or 0) < 2]
        self.assertGreater(len(pinned), 10)
        for w in (pinned[0], pinned[-1]):
            decisions = copy.deepcopy(testing.decisions())
            decisions.overrides["remove"][f"{w['form']}({w['reading']})"] = "test"
            with self.subTest(w["slug"]), self.assertRaisesRegex(BuildError, w["form"]):
                build.assemble(testing.sources(), decisions)

    def test_a_removed_word_needs_its_reading(self):
        decisions = copy.deepcopy(testing.decisions())
        decisions.overrides["remove"]["日本語"] = "test"
        with self.assertRaisesRegex(BuildError, "日本語.*reading"):
            build.assemble(testing.sources(), decisions)

    def test_uchi_is_the_home_and_a_later_word_is_the_inside(self):
        home, inside = self.words["uchi"], self.words["v-uchi"]
        self.assertEqual((home["form"], home["jlpt"], home["meaning"], home["prompt_group"]), ("うち", 5, "home / house (my own)", inside["prompt_group"]))
        self.assertEqual((inside["form"], inside["jlpt"], inside["meaning"]), ("内", 4, "inside / within"))
        self.assertGreater(inside["place"], home["place"])
        self.assertEqual([a for a in home["accepted"] if "inside" in a], [])

    def test_a_hand_decision_that_names_no_word_stops_the_build(self):
        wrong = {"cards": ("そお(そう)", "so"), "labels": ("ばか(ばが)", "rude"), "wait": ("やる(やろ)", {"level": 6, "why": "x"}), "pin": ("no-such-slug", 5),
                 "remove": ("魚(さかま)", "x"), "keep_counts": ("何秒間", "x"), "entries": ("no-such-slug", 1191740),
                 "not_accepted": ("そお(そう)", ["so"]), "also_accepted": ("そお(そう)", ["thus"]), "places": ("そお(そう)", {"level": 5, "why": "x"})}
        decisions = copy.deepcopy(testing.decisions())
        for table, (name, value) in wrong.items():
            decisions.overrides[table][name] = value
        decisions.overrides["rough"].append("くそ(くさ)")
        with self.assertRaises(BuildError) as stopped:  # one build names every wrong decision
            build.assemble(testing.sources(), decisions)
        for table, name in [*((t, n) for t, (n, _) in wrong.items()), ("rough", "くそ(くさ)")]:
            with self.subTest(table):
                self.assertIn(f"{table}: {name}", str(stopped.exception))
        decisions = copy.deepcopy(testing.decisions())
        decisions.overrides["not_accepted"]["そうです(そうです)"].append("it looks to you")
        with self.assertRaisesRegex(BuildError, "not_accepted: .*it looks to you"):
            build.assemble(testing.sources(), decisions)

    def test_a_chosen_spelling(self):
        self.assertEqual([(self.by_name[n]["seq"], self.by_name[n]["form"]) for n in ("じき(じき)", "二十歳(はたち)", "すし(すし)")],
                         [(1581790, "じき"), (1600790, "二十歳"), (1595650, "すし")])
        for wrong, seq in (("時期(じき)", 1581790), ("鮨(すし)", 1595650)):  # another word; a kanji that the course does not teach
            decisions = copy.deepcopy(testing.decisions())
            decisions.overrides["spellings"][wrong] = seq
            with self.subTest(wrong), self.assertRaisesRegex(BuildError, re.escape(wrong)):
                build.assemble(testing.sources(), decisions)

    def test_a_same_spelling_row_with_no_effect_stops_the_build(self):
        decisions = copy.deepcopy(testing.decisions())
        decisions.spelling["水"] = next(iter(decisions.spelling.values()))
        with self.assertRaisesRegex(BuildError, "same_spelling.json.*水"):
            build.assemble(testing.sources(), decisions)

    def test_a_kept_word_takes_the_reading_of_a_word_that_merges_into_it(self):
        self.assertIn("りょこう", self.by_name["旅行する(りょこうする)"]["also_read"])

    def test_an_exact_level_that_does_not_happen_stops_the_build(self):
        for name in ("これえ", "警察(けいさつ)"):  # no word; a word that no objective teaches
            decisions = copy.deepcopy(testing.decisions())
            decisions.layer.exact[name] = 2
            with self.subTest(name), self.assertRaisesRegex(BuildError, f"exact_levels: {re.escape(name)}"):
                build.assemble(testing.sources(), decisions)

    def test_a_pin_that_does_not_fit_stops_the_build(self):
        decisions = copy.deepcopy(testing.decisions())
        decisions.overrides["pin"]["v-watakushi"] = 1  # level 1 is full
        with self.assertRaisesRegex(BuildError, "pin: v-watakushi"):
            build.assemble(testing.sources(), decisions)

    def test_the_n5_decisions(self):
        card = lambda name: self.by_name[name]["meaning"]  # noqa: E731
        self.assertIn("so", card("そう(そう)").split("; "))
        self.assertEqual((card("あめ(あめ)"), card("しょうゆ(しょうゆ)"), card("鳥(とり)")), ("candy", "soy sauce", "bird; chicken (meat)"))
        self.assertEqual([card(n) for n in ("アパート(アパート)", "それでは(それでは)", "ない(ない)", "嫌(いや)", "本当(ほんとう)")],
                         ["apartment / apartment building", "well then / in that case", "there is no / don't have / not", "unpleasant / unwilling", "true / real / truth"])
        self.assertIn("day off", card("休み(やすみ)"))
        self.assertNotIn("飴(あめ)", self.by_name)
        self.assertEqual([x["name"] for x in self.list.exceptions if x["list"] == "N5"], ["ラジオカセ(ラジオカセ)"])
        self.assertEqual([n for n, x in testing.decisions().exceptions["words"].items() if x["list"] == "N5" and x["decision"] == "pending"], [])

    def test_the_affirmation_card_does_not_accept_the_appearance_meaning(self):
        self.assertEqual((self.by_name["そうです(そうです)"]["meaning"], self.by_name["そうです(そうです)"]["accepted"]), ("that is so", ["that is right", "that's right", "that's so"]))

    def test_the_n4_decisions(self):
        want = {"月(つき)": "moon / month", "起こす(おこす)": "to wake (someone) up / to cause", "決して(けっして)": "never / by no means (with a negative)",
                "以下(いか)": "… or less / … or fewer", "回す(まわす)": "to turn (something) / to spin (something) / to pass around", "番組(ばんぐみ)": "TV or radio program",
                "入学する(にゅうがくする)": "to enter school", "けんか(けんか)": "quarrel / fight"}
        self.assertEqual({n: self.by_name[n]["meaning"] for n in want}, want)
        self.assertEqual([x["name"] for x in self.list.exceptions if x["list"] == "N4"], ["いくら～ても(いくら～ても)"])
        decisions = testing.decisions().exceptions
        self.assertEqual([n for kind in ("words", "rows") for n, x in decisions[kind].items() if x["list"] == "N4" and x["decision"] == "pending"], [])

    def test_a_new_card_keeps_the_right_answers_of_the_old_one(self):
        accepted = lambda name: set(self.by_name[name]["accepted"])  # noqa: E731
        self.assertLessEqual({"reality", "actuality", "fact"}, accepted("本当(ほんとう)"))
        self.assertLessEqual({"disagreeable", "nasty", "not wanting"}, accepted("嫌(いや)"))
        self.assertLessEqual({"apartment block", "apartment house"}, accepted("アパート(アパート)"))
        self.assertIn("inn", accepted("旅館(りょかん)"))
        self.assertIn("to raise", accepted("起こす(おこす)"))
        self.assertNotIn("the same", accepted("そう(そう)"))

    def test_an_old_answer_that_nobody_decided_stops_the_build(self):
        decisions = copy.deepcopy(testing.decisions())
        decisions.overrides["also_accepted"]["本当(ほんとう)"].remove("reality")
        with self.assertRaisesRegex(BuildError, "本当.*reality"):
            build.assemble(testing.sources(), decisions)

    def test_an_accepted_answer_that_is_on_the_card_already_stops_the_build(self):
        decisions = copy.deepcopy(testing.decisions())
        decisions.overrides["also_accepted"]["本当(ほんとう)"].append("truth")
        with self.assertRaisesRegex(BuildError, "本当.*truth"):
            build.assemble(testing.sources(), decisions)

    def test_a_kana_word_and_the_word_with_its_sound_are_one_prompt_group(self):
        rain, candy = self.by_name["雨(あめ)"], self.by_name["あめ(あめ)"]
        self.assertEqual((rain["prompt_group"], candy["prompt_group"]), ("あめ", "あめ"))
        self.assertEqual(candy["after"], {"slug": "ame-v", "placement": "later"})
        self.assertIsNone(self.by_name["しょうゆ(しょうゆ)"]["prompt_group"])

    def test_a_reviewed_card_that_changes_stops_the_build(self):
        decisions = copy.deepcopy(testing.decisions())
        decisions.overrides["cards"]["あれ(あれ)"] = "that thing"
        decisions.overrides["also_accepted"]["あれ(あれ)"] = ["that over there", "that"]
        with self.assertRaisesRegex(BuildError, "あれ.*review"):
            build.assemble(testing.sources(), decisions)

    def test_the_list_grows_and_no_word_leaves_for_the_new_ones(self):
        self.assertEqual(len(self.list.words), len(self.golden["order"]) + len(testing.came()) - len(testing.left()))
        self.assertTrue({"内臓(ないぞう)", "足し算(たしざん)", "あめ(あめ)", "しょうゆ(しょうゆ)", "けんか(けんか)"} <= set(self.by_name))

    def test_an_added_word_gets_its_own_place_and_no_word_leaves_for_it(self):
        decisions = copy.deepcopy(testing.decisions())
        decisions.overrides["add"].append("公(こう)")
        decisions.overrides["places"]["公(こう)"] = {"level": 14, "why": "test"}
        words = build.assemble(testing.sources(), decisions, build.known_slugs()).words
        self.assertEqual({w["seq"] for w in self.list.words} - {w["seq"] for w in words}, set())
        self.assertEqual(len(words), len(self.list.words) + 1)
        self.assertEqual(next((w["place"], w["source"]) for w in words if (w["form"], w["reading"]) == ("公", "こう")), (14, "override"))

    def test_an_added_word_is_the_one_with_that_spelling(self):
        self.assertEqual(self.list.items.shown("ばつ(ばつ)"), self.by_name["ばつ(ばつ)"]["slug"])
        self.assertNotEqual(self.by_name["ばつ(ばつ)"]["seq"], self.by_name["罰(ばつ)"]["seq"])
        decisions = copy.deepcopy(testing.decisions())
        decisions.overrides["add"].append("公(こお)")
        with self.assertRaisesRegex(BuildError, "公"):
            build.assemble(testing.sources(), decisions)

    def test_a_missing_n1_decision_stops_the_build(self):
        pins = json.loads(n1_review.PINS.read_text(encoding="utf-8"))
        del pins["1006320"]
        with self.other_pins(pins), self.assertRaisesRegex(BuildError, "1006320 すんなり"):
            build.build(testing.sources())

    def test_a_stale_n1_decision_stops_the_build(self):
        pins = json.loads(n1_review.PINS.read_text(encoding="utf-8"))
        pins["1006320"]["requirements"][0]["card"] = "one party"
        with self.other_pins(pins), self.assertRaisesRegex(BuildError, "1006320 すんなり"):
            build.build(testing.sources())

    @contextlib.contextmanager
    def other_pins(self, pins):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "pins.json")
            path.write_text(json.dumps(pins, ensure_ascii=False), encoding="utf-8")
            with mock.patch.object(n1_review, "PINS", path):
                yield

    def test_the_review_tables(self):
        tables = {t["id"]: t for t in self.list.report["tables"]}
        spelling = [dict(zip(tables["same-spelling"]["cols"], r)) for r in tables["same-spelling"]["rows"]]
        self.assertEqual([r["Word"] for r in spelling if r["Placement"] == "open"], [])  # the operator decided the last four on 2026-12-24
        self.assertIn("me", next(r for r in spelling if r["Word"] == "わたくし")["Accepted answers"])
        exceptions = [dict(zip(tables["jlpt-exc"]["cols"], r)) for r in tables["jlpt-exc"]["rows"]]
        self.assertEqual({r["Decision"] for r in exceptions}, {"leave-out"})

    def test_two_builds_are_equal_and_keep_the_slugs(self):
        again = build.assemble(testing.sources(), testing.decisions(), {w["seq"]: w["slug"] for w in self.list.words if not w["kept"]})
        self.assertEqual(json.dumps(again.words, ensure_ascii=False), json.dumps(self.list.words, ensure_ascii=False))
        self.assertEqual(again.report, self.list.report)


if __name__ == "__main__":
    unittest.main()

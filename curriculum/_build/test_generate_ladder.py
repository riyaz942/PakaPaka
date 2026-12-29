# curriculum/_build/test_generate_ladder.py
# -*- coding: utf-8 -*-
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

BUILD_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BUILD_DIR)

import generate  # noqa: E402
import generate_deps  # noqa: E402
from levels import load_ladder  # noqa: E402

#: Three kanji over two levels; dataset order is not ladder order.
LADDER = {"kanji": {
    "a": {"level": 2, "sort_order": 1},
    "b": {"level": 1, "sort_order": 2},
    "c": {"level": 1, "sort_order": 1},
}}
ITEMS = [{"slug": "a", "primary_form": "日"}, {"slug": "b", "primary_form": "月"},
         {"slug": "c", "primary_form": "木"}]


class WriteItemsTest(unittest.TestCase):
    def write(self, items=ITEMS):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "items.json")
            entries = generate.ladder_entries(LADDER, "kanji", items)
            generate.write_items(path, "items", entries, items)
            with open(path, encoding="utf-8") as f:
                return json.load(f)

    def test_items_file_has_level_on_every_item(self):
        data = self.write()
        self.assertEqual(list(data), ["items"])
        self.assertEqual(len(data["items"]), 3)
        for item in data["items"]:
            self.assertIsInstance(item["level"], int)
            self.assertIsInstance(item["sort_order"], int)

    def test_sort_order_follows_level_then_ladder_order(self):
        items = self.write()["items"]
        self.assertEqual([(i["slug"], i["level"], i["sort_order"]) for i in items],
                         [("c", 1, 1), ("b", 1, 2), ("a", 2, 3)])

    def test_item_the_ladder_does_not_name_is_an_error(self):
        with self.assertRaises(ValueError) as raised:
            self.write(ITEMS + [{"slug": "d", "primary_form": "火"}])
        self.assertIn("d", str(raised.exception))

    def test_ladder_slug_with_no_item_is_an_error(self):
        with self.assertRaises(ValueError) as raised:
            self.write(ITEMS[:2])
        self.assertIn("c", str(raised.exception))


class KanjiWordEdgeTest(unittest.TestCase):
    RADICALS = [{"slug": "r-sun", "primary_form": "日", "level": 1}]
    KANJI = [{"slug": "hi", "primary_form": "日", "level": 1},
             {"slug": "tsuki", "primary_form": "月", "level": 2}]
    GRAMMAR = [{"slug": "g", "vocabulary_slugs": ["getsuyoubi"]}]

    def edges(self, word_level):
        vocab = [{"slug": "getsuyoubi", "primary_form": "月日", "level": word_level}]
        with mock.patch.object(generate_deps, "load_decomposition",
                               return_value={"日": ["日"]}):
            return generate_deps.build_edges(self.RADICALS, self.KANJI, vocab, self.GRAMMAR)

    def test_all_kanji_word_edges_are_requires(self):
        edges = self.edges(word_level=2)
        kanji_word = [(e["from_slug"], e["relationship_type"]) for e in edges
                      if e["from_type"] == "kanji"]
        self.assertEqual(kanji_word, [("hi", "requires"), ("tsuki", "requires")])
        self.assertIn(("r-sun", "builds_on"), [(e["from_slug"], e["relationship_type"])
                                              for e in edges if e["from_type"] == "radical"])
        self.assertIn(("g", "reinforces"), [(e["from_slug"], e["relationship_type"])
                                            for e in edges if e["from_type"] == "grammar"])

    def test_kanji_at_a_later_level_than_its_word_is_an_error(self):
        with self.assertRaises(ValueError) as raised:
            self.edges(word_level=1)
        self.assertIn("tsuki", str(raised.exception))


class KnownWordsTest(unittest.TestCase):
    def test_the_first_word_of_a_spelling_gives_the_reading(self):
        from generate_content.validate_drafts import _known_readings
        got = generate._vocab_reading_map(generate._grammar_inputs()["words"])
        self.assertEqual([got[x] for x in "家今上夜町前車日月私風薬"],
                         ["いえ", "いま", "うえ", "よる", "まち", "まえ", "くるま", "ひ", "つき", "わたし", "かぜ", "くすり"])
        self.assertEqual(_known_readings(), got)

    def test_the_first_word_of_a_spelling_gets_its_links(self):
        words = [{"slug": "v-ka-6", "form": "家", "after": {"slug": "ie"}}, {"slug": "ie", "form": "家", "after": None}]
        with mock.patch.object(generate, "slugs_at_or_below", return_value={"ie", "v-ka-6"}):
            self.assertEqual([w["slug"] for w in generate._known(words, 9)], ["ie", "v-ka-6"])

    def test_an_example_reads_its_own_word_as_the_card_does(self):
        def furigana(form, reading, japanese):
            word = {**dict.fromkeys(generate.WORD_FIELDS.values()), "slug": "x", "form": form, "reading": reading,
                    "meaning": "x", "accepted": [], "also_read": []}
            example = {"x": {"example_sentences": [{"japanese": japanese, "english": "x", "vocabulary_slugs": ["x"]}]}}
            with mock.patch.object(generate, "_load_sidecar", side_effect=lambda p: example if p == generate.VOCAB_EXAMPLES_PATH else {}):
                item = generate._build_vocab_level("level 9", [word], {"市場": "いちば", "人": "ひと"})["items"][0]
            return item["example_sentences"][0]["furigana"]

        self.assertEqual(furigana("市場", "しじょう", "市場へ行く。"), "市[し]場[じょう]へ行[い]く。")
        self.assertEqual(furigana("人", "にん", "人が五人いる。"), "人[ひと]が五[ご]人[にん]いる。")


class WordItemTest(unittest.TestCase):
    """vocabulary/items.json as generate.py wrote it."""
    @classmethod
    def setUpClass(cls):
        read = lambda path: json.loads((Path(BUILD_DIR).parent / path).read_text(encoding="utf-8"))  # noqa: E731
        cls.items = {i["slug"]: i for i in read("vocabulary/items.json")["items"]}
        cls.words = {w["slug"]: w for w in read("_build/word_list.json")["words"]}
        cls.ladder, cls.read = load_ladder(), staticmethod(read)

    def answers(self, slug, kind):
        return [a["answer_text"] for a in self.items[slug]["accepted_answers"] if a["answer_type"] == kind]

    def test_the_items_are_the_words_of_the_list_at_their_ladder_level(self):
        self.assertEqual({s: i["level"] for s, i in self.items.items()}, {s: e["level"] for s, e in self.ladder["vocabulary"].items()})
        self.assertEqual(set(self.items), set(self.words))

    def test_a_word_that_left_and_a_merged_word_are_not_there(self):
        for slug in ("denwa-suru", "shi-num"):
            self.assertNotIn(slug, self.items)
        self.assertNotEqual(self.items["hon"]["level"], None)
        self.assertIn("hon-counter", self.items)

    def test_a_kanji_takes_its_corrected_card(self):
        item = {"slug": "x", "primary_form": "参", "meaning": "nonplussed", "readings": [{"reading_type": "onyomi", "reading": "さん", "sort_order": 0}, {"reading_type": "kunyomi", "reading": "まい", "sort_order": 1}],
                "accepted_answers": [{"answer_type": "meaning", "answer_text": "nonplussed", "is_primary": True}, {"answer_type": "reading", "answer_text": "さん"}]}
        cards = {"参": {"meaning": "participate", "also": ["going"], "onyomi": ["しん", "さん"]}}
        with tempfile.TemporaryDirectory() as d, mock.patch.object(generate, "KANJI_CARDS_PATH", os.path.join(d, "cards.json")):
            with open(generate.KANJI_CARDS_PATH, "w", encoding="utf-8") as f:
                json.dump(cards, f)
            got = generate.apply_kanji_cards([item])[0]
            self.assertEqual((got["slug"], got["meaning"], [a["answer_text"] for a in got["accepted_answers"]]), ("x", "participate", ["participate", "しん", "going"]))
            self.assertEqual([(r["reading_type"], r["reading"]) for r in got["readings"]], [("onyomi", "しん"), ("onyomi", "さん"), ("kunyomi", "まい")])
            with self.assertRaisesRegex(SystemExit, "参"):
                generate.apply_kanji_cards([])

    def test_a_kept_word_keeps_its_content_and_a_new_word_uses_only_its_own(self):
        self.assertTrue(self.items["taberu"]["meaning_mnemonic"] and self.items["watashi"]["mnemonic_text"])
        # Both cards spell 私. Only material authored for わたくし belongs on its new card.
        new = self.words["v-watakushi"]
        self.assertFalse(new["kept"])
        self.assertEqual(new["form"], self.words["watashi"]["form"])
        item = self.items[new["slug"]]
        self.assertEqual(item["meaning_mnemonic"], self.read("vocabulary/mnemonics.json")[new["slug"]]["meaning_mnemonic"])
        examples = self.read("vocabulary/examples.json")[new["slug"]]["example_sentences"]
        self.assertEqual([s["japanese"] for s in item["example_sentences"]], [s["japanese"] for s in examples])

        # Simulate the skeleton before the new card received any content.
        load = generate._load_sidecar
        def without_new(path):
            return {s: entry for s, entry in load(path).items() if s != new["slug"]}

        with mock.patch.object(generate, "_load_sidecar", side_effect=without_new):
            empty = generate._build_vocab_level("level 20", [new])["items"][0]
        self.assertFalse({"mnemonic_text", "meaning_mnemonic", "example_sentences"} & set(empty))

    def test_readings_and_cards(self):
        self.assertEqual((self.items["yon-v"]["meaning"], self.answers("yon-v", "reading")), ("four", ["よん", "し"]))
        self.assertEqual([i["meaning"] for i in self.items.values() if i["primary_form"] == "一日" and "ついたち" in self.answers(i["slug"], "reading")],
                         ["first day of the month"])
        self.assertEqual([s for s in self.items if "(alt)" in " ".join(self.answers(s, "meaning"))], [])

    def test_the_new_fields(self):
        nani = self.items["nani"]
        self.assertEqual((nani["level"], nani["review_cue"], nani["shared_answers"], nani["prompt_group"]), (2, "【何】を食べますか", ["meaning"], "何"))
        starters = {i["starter_order"]: i["primary_form"] for i in self.items.values() if "starter_order" in i}
        self.assertEqual((starters[1], starters[10], len(starters)), ("こんにちは", "これ", 10))
        self.assertEqual({i["register_label"] for i in self.items.values() if i["primary_form"] == "申す"}, {"humble"})

    def test_the_draft_stays_out(self):
        passages = {p["slug"] for p in self.read("readings/items.json")["passages"]}
        waiting = {d["id"] for d in self.read("_build/reports/reference-draft.json")["references"]}
        self.assertFalse({f"passage:{s}" for s in passages} & waiting)
        points = {g["slug"]: g for g in self.read("grammar/items.json")["items"]}
        pool = self.read("grammar/pool.json")
        examples = self.read("vocabulary/examples.json")
        for ref in waiting:
            kind, key = ref.split(":", 1)
            if kind == "passage":
                continue
            slug, index = key.split("#")
            if kind == "grammar":
                source, item = pool[slug]["sentences"], points[slug]
            else:
                self.assertEqual(kind, "vocabulary")
                source, item = examples[slug]["example_sentences"], self.items[slug]
            self.assertNotIn(source[int(index)]["japanese"],
                             [s["japanese"] for s in item.get("example_sentences", [])], ref)

    def test_pool_excludes_only_the_waiting_sentence(self):
        # The live pool may have no remaining draft references.
        entry = {"sentences": [{"japanese": jp, "english": en, "vocabulary_slugs": []}
                               for jp, en in [("雨です。", "It's raining."), ("雪です。", "It's snowing.")]]}
        kept = generate._pool_examples("desu", entry, {"grammar:desu#1"})
        self.assertEqual([s["jp"] for s in kept], ["雨です。"])


if __name__ == "__main__":
    unittest.main()

# curriculum/_build/generate_content/test_furigana_fallback.py
# -*- coding: utf-8 -*-
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import furigana  # noqa: E402


class FallbackAlignmentTest(unittest.TestCase):
    """Tokens JmdictFurigana has no line for: the reading must land on the
    kanji it belongs to, never over kana inside the token."""

    def test_kana_inside_a_compound_verb_splits_the_reading(self):
        self.assertEqual(
            furigana._fallback_annotate_token("召し上がり", "めしあがり"),
            "召[め]し上[あ]がり",
        )
        self.assertEqual(
            furigana._fallback_annotate_token("話し合っ", "はなしあっ"),
            "話[はな]し合[あ]っ",
        )

    def test_particle_inside_one_token_splits_the_reading(self):
        self.assertEqual(
            furigana._fallback_annotate_token("池の上", "いけのうえ"),
            "池[いけ]の上[うえ]",
        )

    def test_punctuation_inside_a_token_uses_dictionary_readings(self):
        self.assertEqual(
            furigana._fallback_annotate_token("二、三", "にさん"),
            "二[に]、三[さん]",
        )
        self.assertEqual(
            furigana._fallback_annotate_token("八、九", "はちきゅう"),
            "八[はち]、九[きゅう]",
        )

    def test_trailing_okurigana_is_unchanged(self):
        self.assertEqual(
            furigana._fallback_annotate_token("書き", "かき"), "書[か]き")

    def test_unalignable_token_is_left_bare(self):
        self.assertEqual(
            furigana._fallback_annotate_token("召し上がり", "めしあがる"),
            "召し上がり",
        )

    def test_whole_sentence_covers_every_kanji(self):
        self.assertEqual(
            furigana.annotate_sentence("一、二、三、四と書きます。"),
            "一[いち]、二[に]、三[さん]、四[よん]と書[か]きます。",
        )
        self.assertEqual(
            furigana.annotate_sentence("どうぞ、ゆっくり召し上がってください。"),
            "どうぞ、ゆっくり召[め]し上[あ]がってください。",
        )


class KnownReadingTest(unittest.TestCase):
    """The taught reading of a spelling, and the tokens it must not touch."""

    def check(self, known, *pairs):
        for text, want in pairs:
            self.assertEqual(furigana.annotate_sentence(text, known), want)

    def test_an_inflected_form_of_another_word_keeps_its_own_reading(self):
        self.check({"来": "らい", "着": "ちゃく", "高": "こう", "入り": "いり", "怒り": "いかり"},
                   ("来ました。", "来[き]ました。"), ("来ない。", "来[こ]ない。"), ("着ました。", "着[き]ました。"),
                   ("高すぎる。", "高[たか]すぎる。"), ("部屋に入りました。", "部屋[へや]に入[はい]りました。"),
                   ("先生が怒りました。", "先[せん]生[せい]が怒[おこ]りました。"))

    def test_the_taught_reading_wins_for_the_word_itself(self):
        self.check({"私": "わたし", "今": "いま"}, ("私は今行く。", "私[わたし]は今[いま]行[い]く。"))

    def test_a_dictionary_prefix_keeps_its_reading_beside_the_same_noun(self):
        self.check({"中": "なか"}, ("中学校の中", "中[ちゅう]学[がっ]校[こう]の中[なか]"))

    def test_reviewed_counter_changes_fill_dictionary_gaps(self):
        self.check({"十": "じゅう", "匹": "ひき"},
                   ("十冊の本", "十[じゅっ]冊[さつ]の本[ほん]"),
                   ("三匹の猫", "三[さん]匹[びき]の猫[ねこ]"),
                   ("何匹", "何[なん]匹[びき]"),
                   ("八歳", "八[はっ]歳[さい]"), ("十個", "十[じゅっ]個[こ]"),
                   ("九十八歳", "九[きゅう]十[じゅう]八[はっ]歳[さい]"),
                   ("二十歳", "二十歳[はたち]"),
                   ("二冊", "二[に]冊[さつ]"), ("十人", "十[じゅう]人[にん]"),
                   ("十本", "十[じっ]本[ぽん]"))

    def test_split_date_and_all_day_preserve_the_whole_reading(self):
        self.check({"生": "なま", "中": "なか", "日": "ひ"},
                   ("生年月日", "生[せい]年[ねん]月[がっ]日[ぴ]"),
                   ("一日中、雨です。", "一[いち]日[にち]中[じゅう]、雨[あめ]です。"),
                   ("一日中学校にいる。", "一[いち]日[にち]中[ちゅう]学[がっ]校[こう]にいる。"))
        self.assertEqual(furigana.suspect_compound_readings("一日中、雨です。"), [])

    def test_counters_tagged_as_nouns_use_the_reviewed_sound_change(self):
        for text, want in [("六階", "六[ろっ]階[かい]"), ("六回", "六[ろっ]回[かい]"),
                           ("十回", "十[じゅっ]回[かい]"), ("十回目", "十[じゅっ]回[かい]目[め]")]:
            with self.subTest(text=text):
                self.check({"十": "じゅう", "回": "かい"}, (text, want))
        self.assertIn("八[はち]分[ぶ]", furigana.annotate_sentence("夕食は腹八分でやめる。"))
        self.assertEqual(furigana.suspect_compound_readings("十回"), [])

    def test_nani_and_nan_follow_the_next_word(self):
        self.check({"何": "なん", "言う": "いう"}, ("何を食べる。", "何[なに]を食[た]べる。"), ("何か食べる。", "何[なに]か食[た]べる。"),
                   ("何も食べない。", "何[なに]も食[た]べない。"), ("何について書く。", "何[なに]について書[か]く。"),
                   ("何ですか。", "何[なん]ですか。"), ("何と言う。", "何[なん]と言[い]う。"), ("何", "何[なん]"))
        self.check({"何": "なん", "食べる": "たべる"}, ("これは何？", "これは何[なに]？"), ("何してるの？", "何[なに]してるの？"), ("何食べる？", "何[なに]食[た]べる？"),
                   ("これは何", "これは何[なに]"), ("何、これ。", "何[なに]、これ。"), ("何だろう。", "何[なん]だろう。"), ("何の本ですか。", "何[なん]の本[ほん]ですか。"),
                   ("何でですか。", "何[なん]でですか。"), ("何なの？", "何[なん]なの？"), ("何回ですか。", "何[なん]回[かい]ですか。"))

    def test_hou_and_kata_follow_the_sentence(self):
        self.check({"方": "ほう"}, ("この方は誰。", "この方[かた]は誰[だれ]。"), ("あの方は先生です。", "あの方[かた]は先[せん]生[せい]です。"),
                   ("その方がいい。", "その方[ほう]がいい。"), ("飲んだ方がいい。", "飲[の]んだ方[ほう]がいい。"))


if __name__ == "__main__":
    unittest.main()

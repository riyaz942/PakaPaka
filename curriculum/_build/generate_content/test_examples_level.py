"""The example gate: words and grammar at or below the level of the word, the starter cards, and the sentences that stay."""
import unittest
from unittest import mock

from generate_content import context
from generate_content import example_context as ec
from generate_content import generate_examples as ge
from generate_content import validate_examples as ve

#: The ten sentences of the content plan (Task 4), in card order. The slugs come from the starter order.
STARTER_EXAMPLES = [
    ("こんにちは。", "Hello."), ("こんにちは。はじめまして。", "Hello. Nice to meet you."),
    ("はじめまして。よろしく。", "Nice to meet you. I look forward to getting along."), ("ありがとう。", "Thank you."),
    ("すみません。", "Excuse me."), ("はい、ありがとう。", "Yes, thank you."), ("いいえ。", "No."), ("はい、そうです。", "Yes, that's right."),
    ("ありがとう。さようなら。", "Thank you. Goodbye."), ("これ、ありがとう。", "Thank you for this."),
]


def sentence(japanese, *slugs, english="An English sentence."):
    return {"japanese": japanese, "english": english, "vocabulary_slugs": list(slugs)}


def draft(*sentences):
    return {"example_sentences": list(sentences)}


def words(level):
    return sorted((w for w in context.load_vocab() if w["level"] == level), key=lambda w: w["sort_order"])


def word(slug):
    return next(w for w in context.load_vocab() if w["slug"] == slug)


class StyleAnchorTest(unittest.TestCase):
    def test_single_kanji_must_be_the_word_before_ranking(self):
        # Five substring hits would fill the prompt before the real example.
        sentences = {str(i): "一緒に行く。" for i in range(5)}
        sentences["5"] = "木のサンダルの緒が切れた。"
        with mock.patch.object(ec.tatoeba, "available", return_value=True), \
                mock.patch.object(ec.tatoeba, "_load", return_value=(sentences, {}, {})):
            anchors = ec.vocab_context("v-o-2")["anchors"]
        self.assertEqual([a["japanese"] for a in anchors], [sentences["5"]])


class LookAheadTest(unittest.TestCase):
    def test_no_word_of_the_next_level(self):
        self.assertEqual(ec.vocab_context(words(5)[-1]["slug"])["later"], [])
        self.assertEqual({w["level"] for w in ec.vocab_context(words(5)[0]["slug"])["later"]}, {5})


class GrammarTest(unittest.TestCase):
    def errors(self, slug, *sentences):
        return ve.validate_draft("vocab", slug, draft(*sentences))

    def test_grammar_above_the_level_is_rejected(self):
        # 本 is a word of level 1; 〜ます comes in level 2 and を too
        self.assertTrue(any("grammar above level 1" in e for e in self.errors("hon", sentence("これは本です。", "kore", "hon"), sentence("本を買いますか。", "hon"))))
        self.assertEqual(self.errors("hon", sentence("これは本です。", "kore", "hon"), sentence("本ですか。", "hon")), [])

    def test_a_word_above_the_level_is_rejected_also_without_its_link(self):
        """The reply that leaves out the slug of 彼女 is no repair."""
        for text, late in (("彼女のお茶ですか。", "彼女 (level 5)"), ("ここのお茶です。", "ここ (level 2)"), ("どこのお茶ですか。", "どこ (level 2)")):
            with self.subTest(text=text):
                self.assertIn(late, " ".join(self.errors("ocha", sentence(text, "ocha"), sentence("お茶です。", "ocha"))))
        stored = ve.stored_problems(sentence("よくお茶ですか。", "ocha"), word("ocha"))
        self.assertIn("よく (level 10)", " ".join(why for _, why in stored))

    def test_a_noun_that_is_the_stem_of_a_later_word_is_not_the_verb(self):
        """読み is a level 9 word; 読みます is a form of 読む, level 4."""
        self.assertNotIn("読み", " ".join(why for _, why in ve.stored_problems(sentence("私は本を読みます。", "watashi", "hon", "yomu"), word("yomu"))))

    def test_a_verb_that_only_looks_like_a_potential_form_passes(self):
        later = ve.grammar_above(sentence("仕事を変えます。", "shigoto", "kaeru-change"), 3)
        self.assertEqual([x for x in later if "potential" in x], [])
        self.assertEqual(ve.grammar_above(sentence("天気がいいです。欲しいです。", "tenki"), 3), [])  # adjectives that are not linked
        self.assertTrue(any("potential" in x for x in ve.grammar_above(sentence("本が読めます。", "hon", "yomu"), 3)))


class PlaceCounterTest(unittest.TestCase):
    def test_counted_places_pass_ingest_and_stay_closed(self):
        ctx = ec.vocab_context("v-sho", include_anchors=False)
        examples = [
            sentence("この公園には、トイレが何か所ありますか。", "kono", "kouen", "toire", "nan", "v-sho", "aru"),
            sentence("作文の間違いを二か所直した。", "v-sakubun", "v-machigai", "ni-v", "v-sho", "naosu"),
            sentence("病院を三か所回った。", "byouin", "san-v", "v-sho", "mawaru"),
        ]
        self.assertEqual(ve.validate_draft("vocab", "v-sho", draft(*examples), ctx), [])
        self.assertEqual(ve.with_stored(ctx, draft(*examples))["kept"], examples)
        for row, reading in zip(examples, ("何[なん]", "二[に]", "三[さん]")):
            self.assertEqual(ve.stored_problems(row, word("v-sho")), [])
            self.assertIn(reading + "か所[しょ]", ve.furigana_lib.annotate_sentence(row["japanese"], ve._known_readings()))

    def test_counter_must_count_and_does_not_unlock_other_words(self):
        ctx = ec.vocab_context("v-sho", include_anchors=False)
        for text in ("作業所です。", "か所です。", "二か所とか所です。", "下駄を二か所で買った。"):
            with self.subTest(text=text):
                row = sentence(text, "v-sho")
                self.assertTrue(ve.stored_problems(row, word("v-sho")))
                self.assertTrue(ve.validate_draft("vocab", "v-sho", draft(row, sentence("二か所です。", "v-sho")), ctx))
        # The level 5 homograph 所 (ところ) has no such allowance.
        self.assertTrue(ve.stored_problems(sentence("二か所です。", "tokoro"), word("tokoro")))


class CompoundReadingTest(unittest.TestCase):
    def test_fountain_pen_passes_both_token_splits_without_allowing_a_separate_word(self):
        import generate
        slug = "v-mannenhitsu"
        item = dict(word(slug))
        ctx = ec.vocab_context(slug, include_anchors=False)
        examples = [
            sentence("この万年筆は、祖父が若いときから使っている物です。", slug),
            sentence("大切な手紙は万年筆で書くようにしている。", slug),
        ]
        self.assertEqual(ve.validate_draft("vocab", slug, draft(*examples), ctx), [])
        self.assertEqual(ve.with_stored(ctx, draft(*examples))["kept"], examples)
        generate._inline_examples(item, draft(*examples), ve._known_readings(), {slug: "万年筆"}, slug, [], ())
        for row in item["example_sentences"]:
            self.assertIn("万[まん]年[ねん]筆[ひつ]", row["furigana"])
        self.assertIn("万年 (level 58)", ve.words_above("万年筆と万年。", "万年筆", 22))

    def test_height_reading_is_local_to_the_card(self):
        import generate
        known = ve._known_readings()
        for slug, expected in (("v-sei-5", "背[せい]"), ("v-se-2", "背[せ]")):
            item = dict(word(slug))
            generate._inline_examples(item, draft(sentence("背が高い。")), known, {}, slug, [], ())
            self.assertIn(expected, item["example_sentences"][0]["furigana"])
        self.assertEqual(known["背"], "せ")

    def test_correct_compound_keeps_its_segmentation(self):
        ctx = ec.vocab_context("hatsuka", include_anchors=False)
        result = ve.furigana_lib.annotate_sentence("今日は二十日です。", ve._known_readings(),
                                                   target_compound=ctx["target_compound"])
        self.assertIn("二十[はつ]日[か]", result)

    def test_round_trip_alone_cannot_catch_a_wrong_compound_reading(self):
        from unittest.mock import patch
        text = "一日中、雨です。"
        with patch.object(ve.furigana_lib, "annotate_sentence",
                          return_value="一[いち]日[にち]中[ちゅう]、雨[あめ]です。"):
            errors = ve.validate_draft("vocab", "v-ichinichijuu", draft(sentence(text, "v-ichinichijuu")))
        self.assertTrue(any("いちにちちゅう" in e and "いちにちじゅう" in e for e in errors), errors)

    def test_card_disambiguates_its_own_compound_only(self):
        import generate
        item = dict(word("v-hitotsuki"))
        text = "十一月から一月働きました。"
        generate._inline_examples(item, draft(sentence(text)), ve._known_readings(), {}, item["slug"], [], ())
        result = item["example_sentences"][0]["furigana"]
        self.assertIn("十[じゅう]一[いち]月[がつ]から一[ひと]月[つき]", result)
        self.assertIn("一[いち]月[がつ]", ve.furigana_lib.annotate_sentence("一月です。"))
        self.assertEqual(result, ve.furigana_lib.annotate_sentence(
            text, ve._known_readings(), target_compound=ec.vocab_context(item["slug"])["target_compound"]))

    def test_alternates_and_embedded_words_are_not_false_alarms(self):
        self.assertIsNone(ve.compound_reading_error("其[そ]の他[ほか]です。", "その他", ["そのた", "そのほか"]))
        self.assertIsNone(ve.compound_reading_error("日[にっ]本[ぽん]です。", "日本", ["にほん", "にっぽん"]))
        self.assertIsNone(ve.compound_reading_error("運[うん]動[どう]不[ぶ]足[そく]です。", "不足", ["ふそく"]))


class SuffixReadingTest(unittest.TestCase):
    def test_productive_suffixes_keep_their_reading_without_changing_nouns(self):
        import generate

        for slug, text, expected in [
            ("v-jou-3", "安全上、机の上に置いてください。", "安[あん]全[ぜん]上[じょう]、机[つくえ]の上[うえ]に置[お]いてください。"),
            ("v-jou-3", "仕事上、医学上", "仕[し]事[ごと]上[じょう]、医[い]学[がく]上[じょう]"),
            ("v-ka-6", "料理家の家", "料[りょう]理[り]家[か]の家[いえ]"),
            ("v-ka-8", "台風下で泳いではいけません。", "台[たい]風[ふう]下[か]で泳[およ]いではいけません。"),
            ("ue", "毎日上を見ます。", "毎[まい]日[にち]上[うえ]を見[み]ます。"),
        ]:
            with self.subTest(slug=slug, text=text):
                item = dict(word(slug))
                generate._inline_examples(item, draft(sentence(text)), ve._known_readings(), {}, slug, [], ())
                self.assertEqual(item["example_sentences"][0]["furigana"], expected)

    def test_suffix_gate_catches_a_noun_instead_of_the_requested_reading(self):
        good = sentence("安全上、ここで泳いではいけません。", "anzen", "v-jou-3", "koko", "oyogu")
        bad = sentence("本はテーブルの上です。", "hon", "teeburu", "v-jou-3")
        errors = ve.validate_draft("vocab", "v-jou-3", draft(good, bad))
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("example_sentences[1]", errors[0])
        self.assertIn("上[じょう]", errors[0])


class StarterTest(unittest.TestCase):
    def test_the_ten_planned_examples_pass(self):
        starters = sorted((w for w in context.load_vocab() if w.get("starter_order")), key=lambda w: w["starter_order"])
        by_form = {w["primary_form"]: w["slug"] for w in starters}
        self.assertEqual(len(starters), len(STARTER_EXAMPLES))
        for word, (japanese, english) in zip(starters, STARTER_EXAMPLES):
            linked = [slug for form, slug in by_form.items() if form in japanese]
            with self.subTest(japanese):
                self.assertEqual(ve.validate_draft("vocab", word["slug"], draft(sentence(japanese, *linked, english=english))), [])

    def test_a_starter_card_uses_only_the_starter_words_up_to_itself(self):
        self.assertTrue(ve.validate_draft("vocab", "hai", draft(sentence("はい、水です。", "hai"))))
        self.assertTrue(ve.validate_draft("vocab", "hai", draft(sentence("はい、そうです。", "hai"))))  # そうです comes later

    def test_a_short_translation_is_only_for_a_starter_card(self):
        self.assertTrue(any("too short" in e for e in ve.validate_draft("vocab", "hon", draft(sentence("本です。", "hon", english="No."), sentence("本ですか。", "hon")))))

    def test_the_prompt_names_the_starter_words(self):
        prompt = ge.build_user_prompt("vocab", ec.vocab_context("hai"))
        self.assertIn("こんにちは", prompt.split("## What to write")[1])
        self.assertNotIn("{{", prompt)


class KeptSentencesTest(unittest.TestCase):
    """One bad sentence of a set does not cost the good ones."""
    GOOD, ALSO_GOOD, BAD = (sentence("これは本です。", "kore", "hon", english="This is a book."), sentence("本ですか。", "hon", english="Is it a book?"),
                            sentence("毎日本を読みます。", "hon", english="I read a book every day."))

    def ctx(self, *stored, meta=None, findings=()):
        return ve.with_stored(ec.vocab_context("hon"), {"example_sentences": list(stored), "_meta": meta or {"review_status": "reviewed"}}, findings)

    def test_the_good_sentences_stay_at_their_place(self):
        ctx = self.ctx(self.GOOD, self.BAD, self.ALSO_GOOD)
        new = sentence("本ではありません。", "hon", english="It is not a book.")
        self.assertEqual(ctx["kept"], [self.GOOD, self.ALSO_GOOD])
        self.assertEqual(ve.merge_kept(ctx, draft(new)), draft(self.GOOD, new, self.ALSO_GOOD))

    def test_a_reply_that_repeats_a_kept_sentence_does_not_double_it(self):
        ctx = self.ctx(self.GOOD, self.BAD)
        new = sentence("本ではありません。", "hon", english="It is not a book.")
        self.assertEqual(ve.merge_kept(ctx, draft(self.GOOD, new)), draft(self.GOOD, new))

    def test_a_kept_sentence_may_use_a_later_word_of_its_own_level(self):
        last = words(1)[-1]
        kept = sentence(f"これは本です。{last['primary_form']}です。", "kore", "hon", last["slug"])
        self.assertEqual(self.ctx(kept, self.BAD)["kept"], [kept])

    def test_a_set_that_the_operator_flagged_is_written_again(self):
        self.assertEqual(self.ctx(self.GOOD, self.ALSO_GOOD, meta={"review_status": "flagged_for_rewrite"})["kept"], [])

    def test_only_the_sentence_that_the_reviewer_quotes_goes(self):
        ctx = self.ctx(self.GOOD, self.ALSO_GOOD, meta={"review_status": "draft"}, findings=[{"code": "E", "quote": "Is it a book?", "fix": "…"}])
        self.assertEqual(ctx["kept"], [self.GOOD])

    def test_the_prompt_shows_what_stays_and_asks_only_for_the_rest(self):
        prompt = ge.build_user_prompt("vocab", self.ctx(self.GOOD, self.BAD, self.ALSO_GOOD))
        self.assertIn("これは本です。", prompt.split("## What to write")[1])
        self.assertIn("毎日本を読みます。", prompt.split("## What to write")[1])
        self.assertIn("with 1 example", prompt)


if __name__ == "__main__":
    unittest.main()

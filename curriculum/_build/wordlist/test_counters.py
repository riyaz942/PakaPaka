# curriculum/_build/wordlist/test_counters.py
# -*- coding: utf-8 -*-
import unittest

from wordlist import counters
from wordlist.counters import check, parse_number, readings, split_count

POSITIVE = [('三百', '円', 'さんびゃくえん'), ('千二百', '円', 'せんにひゃくえん'), ('二十五', '歳', 'にじゅうごさい'),
            ('七', '時', 'しちじ'), ('九', '時', 'くじ'), ('五', '時', 'ごじ'), ('四', '時', 'よじ'), ('四', '人', 'よにん'),
            ('三', '人', 'さんにん'), ('一', '匹', 'いっぴき'), ('三', '匹', 'さんびき'), ('十', '匹', 'じゅっぴき'),
            ('二', '冊', 'にさつ'), ('一', '冊', 'いっさつ'), ('五', '枚', 'ごまい'), ('五', '月', 'ごがつ'), ('四', '月', 'しがつ'),
            ('九', '月', 'くがつ'), ('十', '分', 'じゅっぷん'), ('十', '分', 'じっぷん'), ('三', '分', 'さんぷん'),
            ('六百', '円', 'ろっぴゃくえん'), ('八百', '円', 'はっぴゃくえん'), ('三千', '円', 'さんぜんえん'),
            ('一万', '円', 'いちまんえん'), ('百', '円', 'ひゃくえん'), ('二十', '歳', 'はたち'), ('二十', '歳', 'にじゅっさい'),
            ('一', '本', 'いっぽん'), ('三', '本', 'さんぼん'), ('二', '本', 'にほん'), ('一', '杯', 'いっぱい'),
            ('二', '杯', 'にはい'), ('三', '杯', 'さんばい'), ('何', '時', 'なんじ'), ('何', '人', 'なんにん'),
            ('何', '歳', 'なんさい'), ('何', '本', 'なんぼん'), ('三', '日', 'みっか'), ('一', '日', 'ついたち'),
            ('十一', '日', 'じゅういちにち'), ('一', '日', 'いちにち'), ('二十', '日', 'はつか'), ('一', '人', 'ひとり'), ('二', '人', 'ふたり'),
            ('三', 'つ', 'みっつ'), ('三', '階', 'さんがい'), ('一', '時間', 'いちじかん'), ('四', '年', 'よねん'),
            ('八', None, 'はち'), ('三百', None, 'さんびゃく'), ('四', None, 'し'), ('四', None, 'よん'), ('十四', '日', 'じゅうよっか'),
            ('二十一', '日', 'にじゅういちにち'), ('二十一', '人', 'にじゅういちにん'), ('三十', '分', 'さんじゅっぷん'), ('十四', '時', 'じゅうよじ'),
            ('千二百五十', '円', 'せんにひゃくごじゅうえん'), ('十一', '月', 'じゅういちがつ'), ('二十', '日', 'はつか')]
NEGATIVE = [('三百', '円', 'さんひゃくえん'), ('三百', '円', 'さんぴゃくえん'), ('四', '人', 'しにん'), ('四', '人', 'よんにん'),
            ('一', '匹', 'いちひき'), ('九', '時', 'きゅうじ'), ('四', '時', 'よんじ'), ('七', '時', 'ななじ'),
            ('一', '人', 'いちにん'), ('六百', '円', 'ろくひゃくえん'), ('八百', '円', 'はちひゃくえん'), ('三千', '円', 'さんせんえん'),
            ('一', '冊', 'いちさつ'), ('十', '分', 'じゅうふん'), ('三', '日', 'さんにち'), ('四', '月', 'よんがつ'),
            ('九', '月', 'きゅうがつ'), ('三', '本', 'さんほん'), ('一', '杯', 'いちはい'), ('二十', '歳', 'にじゅうさい'),
            ('三', 'つ', 'さんつ'), ('百', None, 'ひゃっ'), ('七', '月', 'ななつき'), ('百', '本', 'ひゃくほん'), ('三十二', '日', 'さんじゅうににち'),
            ('十三', '月', 'じゅうさんがつ')]
KINDS = {('一', '匹'): "change", ('二', '冊'): "regular", ('四', '人'): "change", ('一', '人'): "lexical", ('三', '日'): "lexical", ('九', '時'): "change", ('二十', '歳'): "lexical"}


class CountersTest(unittest.TestCase):
    def test_the_right_readings_pass(self):
        self.assertEqual([c for c in POSITIVE if not check(*c).ok], [])

    def test_the_wrong_readings_fail(self):
        self.assertEqual([c for c in NEGATIVE if check(*c).ok], [])

    def test_a_wrong_reading_names_the_right_one(self):
        self.assertEqual(check("三百", "円", "さんひゃくえん").expected, ["さんびゃくえん"])
        self.assertEqual(check("五十三", "時", "ごじゅうさんじ").expected, [])  # no rule: there is no 53 o'clock

    def test_the_kind_of_a_reading(self):
        for (number, counter), kind in KINDS.items():
            self.assertEqual(readings(parse_number(number), counter)[0].kind, kind, number + counter)

    def test_numbers(self):
        got = [parse_number(x) for x in ("二十五", "千二百", "三百", "一万", "十万", "二十", "７", "30", "何", "本")]
        self.assertEqual(got, [25, 1200, 300, 10000, 100000, 20, 7, 30, "何", None])
        self.assertTrue(check("３０", "分", "さんじゅっぷん").ok)

    def test_split_count(self):
        self.assertEqual([split_count(x) for x in ("７時", "一時間", "何ヶ月")], [("７", "時"), ("一", "時間"), ("何", "ヶ月")])
        self.assertEqual([split_count(x) for x in ("一生", "時")], [None, None])

    def test_each_counter_is_complete(self):
        for name, c in counters.COUNTERS.items():
            self.assertTrue({str(n) for n in range(1, 11)} <= set(c["readings"]), name)
            self.assertTrue({r["kind"] for r in c["readings"].values()} <= {"regular", "change", "lexical"}, name)


if __name__ == "__main__":
    unittest.main()

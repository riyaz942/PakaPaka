# curriculum/_build/wordlist/test_jlpt.py
# -*- coding: utf-8 -*-
import unittest
from unittest import mock

from wordlist import jlpt, testing
from wordlist.jlpt import JlptRow



def index(entries, common=()):
    """entries: {seq: (spellings, readings, [sense gloss, ...])}"""
    keys = {}
    for s, (forms, reads, _) in entries.items():
        for r in reads:
            for f in list(forms) + [r]: keys.setdefault((f, r), []).append(s)
    return jlpt.Lookup(lambda f, k: keys.get((f, k), []), lambda f: next((s for s, e in entries.items() if f in e[0]), None),
                    lambda s, rd: list(enumerate(entries[s][2])), lambda s: s in common,
                    lambda f: any('一' <= c <= '鿿' for c in f), lambda s: '')


ENT = {
    1: (['暗い'], ['くらい'], ['dark; gloomy']),
    2: (['位'], ['くらい', 'ぐらい'], ['approximately; about; around', 'to the extent that']),
    3: (['武道'], ['ぶどう'], ['martial arts']),
    4: (['葡萄'], ['ぶどう'], ['grape; grapevine']),
    5: (['制'], ['せい'], ['system; organization; imperial command']),
    6: (['制する'], ['せいする'], ['to hold back (e.g. emotions)', 'to control; to command']),
    7: (['粗'], ['あら'], ['remaining bony parts (of a fish after filleting)', 'flaw; fault; defect']),
    8: (['強'], ['きょう'], ['a little over', 'strength; the strong']),
    9: (['お弁当'], ['おべんとう'], ['bento']),
    # revision 9: the review's weak matches (senses as JMdict has them, shortened)
    10: (['横'], ['よこ'], ['horizontal (as opposed to vertical)', 'side-to-side (as opposed to front-to-back); width; breadth',
                          'side (of a box, etc.)', 'beside; aside; next to']),
    11: (['一方'], ['いっぽう'], ['one (esp. of two); the other; one way', 'on the one hand; on the other hand',
                              'whereas; although; meanwhile']),
    12: (['パート'], ['パート'], ['part', 'part-timer', 'part-time (work)']),
    13: (['ダンプ'], ['ダンプ'], ['dump', 'dump truck']),
    14: (['仰ぐ'], ['あおぐ'], ['to look up (at)', 'to look up to; to respect; to revere', 'to ask for (e.g. guidance); to seek']),
    15: (['上げる'], ['あげる'], ['to raise; to elevate', 'to give', "to raise (one's gaze); to lift up (one's face); to look up"]),
    16: (['猟犬'], ['りょうけん'], ['hunting dog; hound']),
}
SENSES = lambda s: [g.split('; ') for g in ENT[s][2]]


class Matcher(unittest.TestCase):
    idx = index(ENT, common={1, 2, 3, 5})

    def m(self, expr, rd, mean, lv=5):
        return jlpt.match([JlptRow(lv, expr, rd, mean)], self.idx, {}).units

    def test_stems_join_word_forms(self):
        self.assertTrue(jlpt.overlap(jlpt.stems('approximate (quantity)'), jlpt.stems('approximately; about')))
        self.assertTrue(jlpt.overlap(jlpt.stems('grapes'), jlpt.stems('grape')))
        self.assertTrue(jlpt.overlap(jlpt.stems('success, hit'), jlpt.stems('to succeed')))
        self.assertFalse(jlpt.overlap(jlpt.stems('pet'), jlpt.stems('petrol')))

    def test_reading_variants_of_one_entry_are_one_word(self):
        ms = self.m('～くらい; ぐらい', '～くらい; ぐらい', 'approximate (quantity)')
        self.assertEqual([(x.seq, x.status) for x in ms], [(2, 'word')])   # revision 7: 暗い 'dark' (a zero-score tie)

    def test_kana_row_takes_the_entry_whose_sense_matches(self):
        self.assertEqual(self.m('ぶどう', 'ぶどう', 'grapes', 4)[0].seq, 4)  # revision 7: 武道 'martial arts'

    def test_full_form_before_the_stripped_suru(self):
        x = self.m('制する', 'せいする', 'to control, to command', 1)[0]
        self.assertEqual((x.seq, x.sense), (6, 1))                       # revision 7: 制 'system'

    def test_zero_evidence_among_several_entries_is_unresolved(self):
        self.assertEqual(self.m('くらい', 'くらい', 'rank (in a hierarchy)')[0].status, 'unresolved')

    def test_single_entry_without_shared_words_needs_a_reviewed_decision(self):
        x = self.m('お弁当', 'おべんとう', 'a boxed lunch')[0]
        self.assertEqual((x.status, x.sense), ('word', None))
        self.assertEqual(jlpt.coverage_status(x, lambda s: True, lambda s: 'bento', {}, SENSES), 'needs-review')

    def test_the_card_must_show_the_sense(self):
        x = self.m('粗', 'あら', 'defect, flaw, fault', 3)[0]
        self.assertEqual((x.seq, x.sense), (7, 1))
        self.assertEqual(jlpt.coverage_status(x, lambda s: True, lambda s: 'remaining bony parts (of a fish)', {}, SENSES), 'sense-not-on-card')
        self.assertEqual(jlpt.coverage_status(x, lambda s: True, lambda s: 'flaw; fault; defect', {}, SENSES), 'verified')
        y = self.m('強', 'きょう', 'strong', 1)[0]
        self.assertEqual(jlpt.coverage_status(y, lambda s: True, lambda s: 'a little over', {}, SENSES), 'sense-not-on-card')
        self.assertEqual(jlpt.coverage_status(y, lambda s: False, lambda s: '', {}, SENSES), 'not-in-list')

    def test_a_reviewed_decision_replaces_the_match(self):
        rv = {'N5|お弁当|おべんとう': {'units': [(9, 0, 'word')], 'why': 'card "bento" is the boxed lunch'}}
        x = jlpt.match([JlptRow(5, 'お弁当', 'おべんとう', 'a boxed lunch')], self.idx, rv).units[0]
        self.assertEqual((x.seq, x.tier), (9, 'reviewed'))
        self.assertEqual(jlpt.coverage_status(x, lambda s: True, lambda s: 'bento', {}, SENSES), 'verified')
        # revision 9: the decision is pinned to the card text it names; another displayed card makes it stale
        self.assertEqual(jlpt.coverage_status(x, lambda s: True, lambda s: 'packed meal', {}, SENSES), 'needs-review')

    def card(self, expr, rd, mean, card, lv=1):
        x = self.m(expr, rd, mean, lv)[0]
        return jlpt.coverage_status(x, lambda s: True, lambda s: card, {}, SENSES), jlpt.card_teaches(card, x)

    def test_revision_8_weak_matches_do_not_count(self):
        # Expected by hand from the dictionary senses, before the rule was written: each card shows another sense.
        # The second value is revision 8's word-overlap check, which credited every one of them.
        for args in (('横', 'よこ', 'beside; side; width', 'horizontal (as opposed to vertical)', 5),
                     ('一方', 'いっぽう', 'on the other hand; meanwhile', 'one (esp. of two) / the other / one way', 3),
                     ('パート', 'パート', 'part-time job', 'part'),
                     ('ダンプ', 'ダンプ', 'dump truck', 'dump'),
                     ('仰ぐ', 'あおぐ', 'to look up (to), to respect; to ask for', 'to look up (at)'),
                     ('上げる', 'あげる', 'to raise, to lift', 'to give (up/out)', 5)):
            self.assertEqual(self.card(*args), ('sense-not-on-card', True), args[0])

    def test_the_right_card_counts(self):
        self.assertEqual(self.card('上げる', 'あげる', 'to raise, to lift', 'to raise', 5)[0], 'verified')
        self.assertEqual(self.card('仰ぐ', 'あおぐ', 'to look up (to), to respect; to ask for', 'to look up to; to respect')[0], 'verified')
        self.assertEqual(self.card('ダンプ', 'ダンプ', 'dump truck', 'dump truck')[0], 'verified')

    def test_the_same_text_counts_but_not_two_bracket_notes(self):
        self.assertEqual(self.card('猟犬', 'りょうけん', 'hound (dog)', 'hound')[0], 'verified')
        self.assertEqual(self.card('仰ぐ', 'あおぐ', 'to look up (to)', 'to look up (at)')[0], 'sense-not-on-card')

    def test_shared_words_alone_are_a_weak_match(self):
        self.assertEqual(self.card('猟犬', 'りょうけん', 'dog for hunting', 'dog that hunts')[0], 'weak-match')


class Rows(unittest.TestCase):
    def test_two_words_or_two_spellings(self):
        self.assertEqual(jlpt.split_row('回る、回す', 'まわる、まわす'), [(['回る'], ['まわる']), (['回す'], ['まわす'])])
        self.assertEqual(jlpt.split_row('足; 脚', 'あし'), [(['足', '脚'], ['あし'])])

    def test_clean_drops_notes_and_marks(self):
        self.assertIn('けっこん', jlpt.clean('けっこん (する)'))
        self.assertIn('だけ', jlpt.clean('〜だけ'))

    def test_a_decision_that_names_no_row_stops_the_build(self):
        with self.assertRaisesRegex(ValueError, 'N5|無い|ない'):
            jlpt.match([JlptRow(5, '粗', 'あら', 'flaw')], Matcher.idx, {'N5|無い|ない': {'status': 'word', 'why': ''}})


class Coverage(unittest.TestCase):
    """One entry counts once, at its easiest level, and only when each of its senses at that level is taught."""

    def entry(self, rows, cards):
        found = jlpt.match([JlptRow(*r) for r in rows], Matcher.idx, {})
        return jlpt.entry_status(found, {7: list(cards)}, cards.get, {}, SENSES)

    def test_the_best_item_of_an_entry_decides(self):
        self.assertEqual(self.entry([(3, '粗', 'あら', 'flaw, fault')], {'scraps': 'remaining bony parts (of a fish)', 'flaw': 'flaw'}), {7: 'verified'})

    def test_each_sense_of_the_level_must_be_taught(self):
        rows = [(3, '粗', 'あら', 'flaw, fault'), (3, '粗', 'あら', 'remaining bony parts (of a fish after filleting)')]
        self.assertEqual(self.entry(rows, {'a': 'flaw'}), {7: 'sense-not-on-card'})
        self.assertEqual(self.entry([rows[0], (1, *rows[1][1:])], {'a': 'flaw'}), {7: 'verified'})  # a harder level does not

    def test_an_entry_that_is_not_in_the_list(self):
        self.assertEqual(self.entry([(3, '粗', 'あら', 'flaw')], {}), {7: 'not-in-list'})


class Equivalences(unittest.TestCase):
    """The same spelling and reading is never enough. Only an approved equivalence counts."""

    OTHER_WORDS = {1238460: 1403830,  # そば: 蕎麦 soba / 側 near
                   2843727: 1075270,  # ソース: source / sauce
                   1565940: 2857913,  # おごる: 奢る to treat / 驕る to be proud
                   1611000: 1375610,  # なる: 生る to bear fruit / 成る to become
                   1586840: 1296400,  # ある: 或る a certain / 有る to exist
                   1609500: 1207590,  # かかる: 罹る to suffer from / 掛かる to take (time)
                   1587620: 1000620,  # いやいや: 嫌々 reluctantly / 否々 no no!
                   1586730: 1000520,  # あら: 粗 flaw / あら oh!
                   2611890: 1303400,  # まく: 蒔く to sow / 撒く to scatter
                   2843921: 1021010}  # イエス: yes / Jesus

    def status(self, seq, in_list, cards):
        m = jlpt.Match(3, 'x', 'x', 'x', seq, 0, 'x', 1, 'spelling and reading', 'word', '', ())
        return jlpt.unit_item(m, {in_list: [in_list]}, lambda item: cards.get(item, ''), jlpt.load_equivalences(), lambda s: [['x']])[0]

    def test_another_word_with_the_same_spelling_does_not_count(self):
        for seq, other in self.OTHER_WORDS.items():
            self.assertEqual(self.status(seq, other, {}), 'not-in-list', seq)

    def test_an_approved_equivalence_counts_when_its_target_is_in_the_list(self):
        self.assertEqual(self.status(2850185, 1085760, {}), 'equivalent')   # トラック
        self.assertEqual(self.status(2229960, 1241450, {}), 'equivalent')   # 琴
        self.assertEqual(self.status(2850185, 1, {}), 'not-in-list')

    def test_a_proposal_never_counts(self):
        approved = jlpt.load_equivalences()
        proposals = {s: e._replace(status='proposal') for s, e in approved.items()}
        for seq, target in ((1335310, 1335290), (2261510, 2261500), (2607690, 1394280)):
            card = approved[seq].card
            self.assertEqual(self.status(seq, target, {target: card}), 'equivalent')
            self.assertEqual(self.status(seq, target, {target: 'another card'}), 'not-in-list')
            with mock.patch.object(jlpt, 'load_equivalences', lambda: proposals):
                self.assertEqual(self.status(seq, target, {target: card}), 'pending')


@unittest.skipUnless(testing.HAS_SOURCES, testing.NEEDS_SOURCES)
class RealRows(unittest.TestCase):
    """The real JMdict and tanos rows."""

    @classmethod
    def setUpClass(cls):
        cls.index, cls.found = testing.index(), testing.jlpt_found()
        cls.row = {(u.level, u.expression): u for u in cls.found.units}

    def test_the_row_names_the_entry(self):
        self.assertEqual(self.row[(4, 'ぶどう')].seq, self.index.by_key('葡萄', 'ぶどう')[0]['seq'])  # not 武道
        self.assertEqual(self.row[(1, '制する')].seq, 1374630)
        self.assertEqual(self.row[(5, '～くらい; ぐらい')].status, 'grammar')

    def test_each_row_kind_exists(self):
        self.assertEqual({u.status for u in self.found.units}, {'word', 'grammar', 'unmatched', 'unresolved'})

    def test_the_words_equal_the_approved_preview(self):
        import json
        audit = testing.PREVIEW / 'data/jlpt_audit.json'
        if not audit.exists(): self.skipTest('the local preview is not on this machine')
        want = [(a['level'], a['expression'], a['reading'], a['seq'], a['sense'], a['reason'].replace('a grammar point teaches it', 'affix')) for a in json.loads(audit.read_text(encoding='utf-8'))]
        got = [(u.level, u.expression, u.reading, u.seq, u.sense, u.reason) for u in self.found.units]
        self.assertEqual(len(got), len(want))
        # their words were named after the preview (spec §31 and §32)
        named = {'田ぼ', '傾らか', 'やたらに', '×', '行っていらっしゃい', '～やすい', '～(に) よると', 'かもしれない', '於いて', 'コック', '一目', 'ちょうだい'}
        self.assertEqual([g for g, w in zip(got, want) if g != w and g[1] not in named], [])
        self.assertEqual({g[1] for g, w in zip(got, want) if g != w}, named)


if __name__ == '__main__':
    unittest.main()

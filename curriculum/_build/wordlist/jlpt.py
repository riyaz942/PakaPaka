# curriculum/_build/wordlist/jlpt.py
# -*- coding: utf-8 -*-
"""JLPT row -> dictionary sense -> curriculum item (spec §5.1, §17.2, §18.2).

Candidates come in tiers: the full spelling first; する / と stripped only when the full form has no entry; the spelling
alone only when the reading matches nothing. Every sense of every candidate is scored with stemmed words. A row resolves
to one (entry, sense) only when one entry has the best positive score; otherwise it is unresolved and needs a reviewed
decision (jlpt_reviewed.json). A row counts only when the card of the list item shows that sense: the same spelling, or
the entry alone, is never enough (粗 "flaw" is not taught by a card "fish scraps")."""
import csv
import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Callable, NamedTuple, Optional

from wordlist.grammar_forms import grammar_form
from wordlist.index import HAS_KANJI
from wordlist.jlpt_sense import card_credit, overlap, stems

BUILD = Path(__file__).resolve().parents[1]


class JlptRow(NamedTuple):
    level: int
    expression: str
    reading: str
    meaning: str


class Equiv(NamedTuple):
    """An entry whose row another list entry teaches. Only an 'approved' one counts; a 'proposal' needs a new card."""
    target: int
    status: str
    card: Optional[str]    # the card the list item must show (None: any)
    evidence: str


def load_rows(folder) -> list:
    """The tanos rows, N5 first."""
    rows = []
    for level in (5, 4, 3, 2, 1):
        with open(Path(folder) / f'n{level}.csv', encoding='utf-8') as f:
            rows += [JlptRow(level, r['expression'], r['reading'], r['meaning']) for r in csv.DictReader(f)]
    return rows


def load_reviewed() -> dict:
    return json.loads((BUILD / 'jlpt_reviewed.json').read_text(encoding='utf-8'))


def load_equivalences() -> dict:
    return {int(s): Equiv(**e) for s, e in json.loads((BUILD / 'jlpt_equivalences.json').read_text(encoding='utf-8')).items()}


def variants(t: str):
    """(spelling, tier) for a tanos expression or reading: 0 = as written (〜 and notes removed), 1 = without a final
    する or と. Revision 7 tried both tiers together, so 制する matched the noun 制."""
    t = t.replace('〜', '').replace('～', '').strip()
    base = list(dict.fromkeys(x for x in (re.sub(r'\s*\([^)]*\)\s*', '', t), re.sub(r'[()\s]', '', t)) if x))
    out = [(x, 0) for x in base]
    out += [(x[:-2], 1) for x in base if x.endswith('する') and len(x) > 2]
    out += [(x[:-1], 1) for x in base if x.endswith('と') and len(x) > 2]
    return out


def clean(text: str) -> list:
    """The spellings to look up, without marks and notes."""
    return list(dict.fromkeys(v for v, _ in variants(text)))


def split_alt(t): return [x.strip() for x in re.split('[;；、,，/／]', t) if x.strip()]


def split_row(expression: str, reading: str):
    """回る、回す / まわる、まわす are two words; 足; 脚 / あし is one word with two spellings."""
    exprs, reads = split_alt(expression), split_alt(reading)
    if len(exprs) == len(reads) > 1 and len(set(reads)) > 1:
        return [([e], [r]) for e, r in zip(exprs, reads)]
    return [(exprs, reads)]


class Lookup(NamedTuple):
    """What the matcher reads from JMdict (lookup() builds it)."""
    keys: Callable[[str, str], list]        # (spelling, reading) -> entry seqs (the kana reading is also a spelling key)
    by_form: Callable[[str], Optional[int]] # spelling -> the common entry (spelling-only fallback)
    senses: Callable[[int, str], list]      # (seq, reading) -> [(sense index, gloss text)] the reading allows (stagr)
    is_common: Callable[[int], bool]
    has_kanji: Callable[[str], bool]
    grammar: Callable[[int], Optional[str]]  # seq -> why it is grammar (None = a word)


class Match(NamedTuple):
    level: int
    expression: str
    reading: str
    meaning: str
    seq: Optional[int]       # the resolved entry, or None
    sense: Optional[int]     # the resolved sense index
    gloss: str               # that sense's glosses
    score: int
    tier: str                # 'spelling and reading' | 'without する/と' | 'spelling only' | ''
    status: str              # 'word' | 'grammar' | 'unresolved' | 'unmatched'
    reason: str
    candidates: tuple        # ((seq, sense, score), ...) best first


def match_unit(level, expression, reading, meaning, forms, kanas, idx: Lookup) -> Match:
    want = stems(meaning)
    cands, tier = [], ''
    for t, name in ((0, 'spelling and reading'), (1, 'without する/と')):
        fs = [f for f, ft in forms if ft <= t]
        ks = [k for k, kt in kanas if kt <= t]
        cands = list(dict.fromkeys(s for f in fs for k in ks for s in idx.keys(f, k)))
        if not cands:  # a kana spelling is also its own reading key (the row's reading column may differ: カタカナ / かたかな)
            cands = list(dict.fromkeys(s for f in fs if not idx.has_kanji(f) for s in idx.keys(f, f)))
        if cands: tier = name; break
    if not cands:
        cands = list(dict.fromkeys(s for f, _ in forms if idx.has_kanji(f) for s in [idx.by_form(f)] if s is not None))
        tier = 'spelling only' if cands else ''
    if not cands:
        return Match(level, expression, reading, meaning, None, None, '', 0, '', 'unmatched', 'no dictionary entry', ())
    kana = [k for k, _ in kanas]
    scored = []
    for s in cands:
        sens = next((v for k in kana for v in [idx.senses(s, k)] if v), None) or idx.senses(s, '')
        for i, gl in sens:
            gs = stems(gl)
            scored.append(((overlap(want, gs),), -i, s, i, gl))  # most shared words, then the earliest sense
    scored.sort(key=lambda x: (x[0], x[1]), reverse=True)
    per_entry = {}
    for sc in scored: per_entry.setdefault(sc[2], sc)
    ranked = sorted(per_entry.values(), key=lambda x: (x[0], x[1]), reverse=True)
    cand_out = tuple((sc[2], sc[3], sc[0][0]) for sc in ranked)
    score, s, i, gl = ranked[0][0][0], ranked[0][2], ranked[0][3], ranked[0][4]
    def m(status, reason, s_=None, i_=None, gl_=''):
        return Match(level, expression, reading, meaning, s_, i_, gl_, score, tier, status, reason, cand_out)
    if tier == 'spelling only': return m('unresolved', 'the reading matches no entry (spelling only)', s, i, gl)
    if score == 0:
        if len(ranked) == 1:  # one entry has this spelling and reading; its sense cannot be compared in English
            g = idx.grammar(s)
            return m('grammar', g, s) if g else m('word', 'single entry: no shared English word (needs a reviewed decision)', s)
        return m('unresolved', 'no sense of any candidate shares a word with the row meaning')
    tied = [x for x in ranked if x[0] == ranked[0][0]]
    reason = ''
    if len(tied) > 1:
        common = [x for x in tied if idx.is_common(x[2])]
        if len(common) != 1: return m('unresolved', 'sense tie: two entries fit the row meaning equally')
        s, i, gl = common[0][2], common[0][3], common[0][4]
        reason = 'tie broken: the only common entry of the tied ones'
    g = idx.grammar(s)
    if g: return m('grammar', g, s, i, gl)
    return m('word', reason, s, i, gl)


class Found(NamedTuple):
    units: list     # [Match], one per unit, in the order of the rows
    words: dict     # entry -> its easiest JLPT level
    by_entry: dict  # entry -> its matches


def match(rows, idx: Lookup, reviewed: dict) -> Found:
    """rows: easiest level first. A reviewed decision (key 'N<level>|expression|reading') replaces the automatic result;
    its reason is kept in `reason`."""
    lost = set(reviewed) - {f'N{r.level}|{r.expression}|{r.reading}' for r in rows}
    if lost: raise ValueError(f'a reviewed JLPT decision names no row: {sorted(lost)}')
    out = []
    for lv, expr, rd, mean in rows:
        key = f'N{lv}|{expr}|{rd}'
        units = split_row(expr, rd)
        ms = [match_unit(lv, expr, rd, mean, [v for e in es for v in variants(e)], [v for x in rs for v in variants(x)], idx)
              for es, rs in units]
        if len(ms) > 1 and len({m.seq for m in ms if m.seq}) == 1 and all(m.status == 'word' for m in ms):
            ms = ms[:1]  # くらい; ぐらい: two readings of one entry are one word
        if key in reviewed:
            d = reviewed[key]
            # 'units' names the entries by hand; without it the automatic entry and sense stay and only the decision changes
            units = d.get('units') or [(x.seq, x.sense, d['status']) for x in ms]
            ms = [Match(lv, expr, rd, mean, sq, si, dict(idx.senses(sq, '')).get(si, '') if sq else '', 0,
                        'reviewed: card proposal' if st == 'card' else 'reviewed', 'word' if st == 'card' else st,
                        d['why'] + (f' | proposed card: {d["card"]}' if d.get('card') else ''), ()) for sq, si, st in units]
        out.extend(ms)
    words, by_entry = {}, defaultdict(list)
    for m in out:
        if m.status == 'word':
            words.setdefault(m.seq, m.level)
            by_entry[m.seq].append(m)
    return Found(out, words, by_entry)


def card_teaches(card: str, m: Match) -> bool:
    """Revision 8's word-overlap check. Revision 9 keeps it for two things only: writing a new word's card (gen.py jl_card,
    unchanged so that no beginner card moves) and showing what revision 8 credited. It never decides coverage: one shared
    English word ('opposed', 'other', 'part', 'up') credited 横, 一方, パート and 仰ぐ."""
    c = stems(card)
    return overlap(c, stems(m.meaning)) > 0 or (bool(m.gloss) and overlap(c, stems(m.gloss)) > 0)


CREDIT = ('same text', 'exact both', 'exact one side')


def pinned_card(reason: str):
    """The card text a reviewed decision was checked against: the first 'card "..."' in its reason, else None."""
    mt = re.search(r'card "([^"]+)"', reason or '')
    return mt.group(1) if mt else None


def card_evidence(m: Match, card: str, senses) -> str:
    """Revision 9: how the displayed card relates to the row (jlpt_sense.card_credit), or why it cannot be judged."""
    sv = senses(m.seq) if m.seq else None
    if not sv: return 'no senses'
    return card_credit(m.meaning, card, sv)[0]


def coverage_status(m: Match, in_list: Callable[[int], bool], card: Callable[[int], str], equiv, senses) -> str:
    """'grammar' | 'unmatched' | 'unresolved' | 'verified' | 'equivalent' | 'pending' (a card proposal) |
    'sense-not-on-card' | 'weak-match' | 'needs-review' | 'not-in-list'. Only 'verified' and 'equivalent' count.
    Revision 9: 'verified' needs the row and the displayed card to name the same dictionary sense, by an exact gloss on
    at least one side (jlpt_sense); shared words alone are 'weak-match'. A reviewed decision counts when the card passes
    that check, or when the card text it names ('card "..."' in its reason) is the displayed card; otherwise its evidence
    is stale or unpinned and it is 'needs-review'."""
    if m.status != 'word': return m.status
    if m.seq in equiv:
        e = equiv[m.seq]
        if in_list(e.target) and (e.card is None or card(e.target) == e.card):
            return 'equivalent' if e.status == 'approved' else 'pending'
        if e.status == 'proposal' and in_list(e.target): return 'pending'
    if not in_list(m.seq): return 'not-in-list'
    if m.tier == 'reviewed: card proposal': return 'sense-not-on-card'
    shown = card(m.seq)
    ev = card_evidence(m, shown, senses)
    if m.tier == 'reviewed':
        return 'verified' if ev in CREDIT or pinned_card(m.reason) == shown else 'needs-review'
    if m.sense is None: return 'needs-review'
    if ev in CREDIT: return 'verified'
    if ev == 'another sense': return 'sense-not-on-card'
    return 'weak-match' if ev == 'overlap only' else 'needs-review'


ORDER = ['verified', 'equivalent', 'pending', 'sense-not-on-card', 'weak-match', 'needs-review', 'not-in-list']  # best first


def unit_item(m: Match, entry_items: dict, card, equiv, senses) -> tuple:
    """(status, list item): the best result over the items of the entry. 掛ける "to hang" is taught by the item that stays
    apart, not by かける "to make a call". An equivalence or an entry that is not in the list has no item."""
    options = [(coverage_status(m, lambda s: True, lambda s, it=it: card(it), equiv, senses), it) for it in entry_items.get(m.seq, [])]
    if options: return min(options, key=lambda o: ORDER.index(o[0]))
    # an entry of the list has its own key as its first item, so an equivalence reads the card of its target
    return coverage_status(m, lambda s: bool(entry_items.get(s)), lambda s: card(entry_items[s][0]), equiv, senses), None


def entry_status(found: Found, entry_items: dict, card, equiv, senses) -> dict:
    """entry -> status. An entry counts once, at its easiest level, and only when every row of that level is taught."""
    return {s: max((unit_item(m, entry_items, card, equiv, senses)[0] for m in ms if m.level == found.words[s]), key=ORDER.index)
            for s, ms in found.by_entry.items()}


def audit(found: Found, entry_items: dict, card, equiv, index, status: dict, name) -> list:
    """One row for each JLPT unit: the row, its dictionary entry and sense, the list word that teaches it, and the credit.
    status: entry -> the status that the selection counts. name(item) -> the word as a reviewer reads it."""
    out = []
    for m in found.units:
        row = m.status == 'word'
        st, item = unit_item(m, entry_items, card, equiv, index.glosses) if row else (m.status, None)
        entry = index.entry(m.seq) if m.seq else None
        out.append({'level': m.level, 'expression': m.expression, 'reading': m.reading, 'meaning': m.meaning, 'seq': m.seq,
                    'entry': f"{entry['form']} ({entry['reading']})" if entry else '', 'item': name(item) if item else '',
                    'card': card(item) if item else '', 'sense': m.sense, 'sense_gloss': m.gloss,
                    'card_evidence': card_evidence(m, card(item), index.glosses) if item else '', 'status': st,
                    'entry_status': '' if not row else status[m.seq] if found.words[m.seq] == m.level else f'counted at N{found.words[m.seq]}'})
    return out


def lookup(index, tagger) -> Lookup:
    """The matcher's view of JMdict. A JLPT row names its words, so a set phrase (気をつける) stays a word."""
    return Lookup(lambda f, k: [e['seq'] for e in index.by_key(f, k)], index.by_form, index.senses, index.is_common,
                  lambda f: bool(HAS_KANJI.search(f)), lambda s: grammar_form(s, index, tagger, listed=True, named=False))

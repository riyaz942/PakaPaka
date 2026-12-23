# curriculum/_build/wordlist/jlpt_sense.py
# -*- coding: utf-8 -*-
"""Which dictionary senses a text names (a JLPT row meaning or a card), so that a card counts for a row only
when both name the same sense (spec §18.2).

Revision 8 credited a card when it shared one English word with the row or with the matched sense: 横 'width' was
credited by the card 'horizontal (as opposed to vertical)' through the word 'opposed'; 一方 'meanwhile' by 'the other';
パート 'part-time job' by 'part'. Word overlap alone cannot name a sense. Here each part of a text (split at ';', ',' and
' / ') is matched to the senses of the entry:
  exact   - the part is one of the sense's glosses (lower case; a leading 'to ', brackets and articles ignored);
  overlap - no exact gloss: the senses that share the most content words (generic words ignored), when that is at least
            one word. Weak evidence: a credit that rests on it needs a reviewed decision pinned to the card text.
A text names the union of its parts' senses."""
import re
from functools import lru_cache

STOP = set('to a an the of be in on for with at by or s etc e g eg esp'.split())  # 'one', 'someone', 'i' are meanings here


def stem(w: str) -> str:
    for suf in ('ically', 'ation', 'ally', 'ness', 'ment', 'ity', 'ly', 'ing', 'ed', 'es', 's'):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            return w[:-len(suf)]
    return w[:-1] if w.endswith('e') and len(w) > 4 else w


def stems(text: str) -> set:
    return {stem(w) for w in re.findall(r'[a-z]+', text.lower()) if w not in STOP}


def _alike(a: str, b: str) -> bool:
    """Two stems name the same English word: equal; or the shorter (4+ letters) starts the longer (safe / safety, shop /
    shopp(ing)); or they share a long start (superior / superiorit, excellen(ce) / excellen(t)). Shorter words never
    match by their start (pet / petrol). shortcut: an English stemmer, not a lemmatiser; the reviewed decisions catch the
    synonyms it misses (yes / yeah)."""
    if a == b: return True
    short, long_ = sorted((a, b), key=len)
    if len(short) >= 4 and long_.startswith(short): return True
    n = 0
    for x, y in zip(a, b):
        if x != y: break
        n += 1
    return n >= 5 and n >= min(len(a), len(b)) - 2


def overlap(want: set, have: set) -> int:
    return sum(1 for w in want if any(_alike(w, h) for h in have))


# Words that name no sense on their own (the shared words that gave revision 8 its false credits: 'opposed', 'other', 'up').
GENERIC = set('to a an the of be in on for with at by or s etc e g eg esp as one other up down out off over into from '
              'thing make get give take go come put do opposed something someone oneself one\'s its it about very much '
              'more less well good bad'.split())


@lru_cache(maxsize=None)
def norm(t: str) -> str:
    """Lower case; brackets dropped, their words kept; 'to', 'a', 'an', 'the' dropped: 'to look up (to)' -> 'look up to'."""
    t = t.lower().replace('(', ' ').replace(')', ' ').replace('"', ' ')
    t = re.sub(r'\b(to|a|an|the)\b', ' ', t)
    return ' '.join(t.split())


@lru_cache(maxsize=None)
def core(t: str) -> str:
    """norm() without the bracketed words: 'dog (Canis (lupus) familiaris)' -> 'dog'."""
    while re.search(r'\([^()]*\)', t): t = re.sub(r'\([^()]*\)', ' ', t)
    return norm(t)


@lru_cache(maxsize=None)
def parts(text: str):
    """Split at ';', ' / ' and commas outside brackets ('to give (up/out)' and '(lit., bird)' stay whole)."""
    out, depth, cur = [], 0, ''
    i = 0
    while i < len(text):
        ch = text[i]
        depth += ch == '('; depth -= ch == ')'
        if depth == 0 and (ch in ';,' or text.startswith(' / ', i)):
            out.append(cur); cur = ''; i += 3 if text.startswith(' / ', i) else 1; continue
        cur += ch; i += 1
    out.append(cur)
    return tuple(p.strip() for p in out if p.strip())


def content(t: str):
    return {stem(w) for w in re.findall(r"[a-z']+", t.lower()) if w not in GENERIC and len(w) > 1}


def text_senses(text: str, senses: list):
    """senses: [[gloss, ...], ...] for one entry. -> (set of sense indexes, 'exact' | 'overlap' | 'none', {part: (set, kind)})"""
    by_part, kinds = {}, []
    for p in parts(text):
        n, c0 = norm(p), core(p)
        ex = {i for i, gl in enumerate(senses) if any(norm(g) == n for g in gl)}  # full gloss first ('look up to')
        if not ex and c0:
            ex = {i for i, gl in enumerate(senses) if any(core(g) == c0 for g in gl)}  # then without bracket notes
        if ex:
            by_part[p] = (ex, 'exact'); kinds.append('exact'); continue
        c = content(p)
        if not c:
            by_part[p] = (set(), 'none'); continue
        sc = [overlap(c, content(' '.join(gl))) for gl in senses]
        best = max(sc, default=0)
        hit = {i for i, s in enumerate(sc) if s == best and best > 0}
        by_part[p] = (hit, 'overlap' if hit else 'none')
        if hit: kinds.append('overlap')
    found = set().union(*(s for s, _ in by_part.values())) if by_part else set()
    kind = 'none' if not found else 'exact' if all(k == 'exact' for k in kinds) else 'overlap'
    return found, kind, by_part


@lru_cache(maxsize=None)
def text_key(part: str):
    """(key, has a bracket note) for the same-text test: counter wording, '~' and '(abbr.)' dropped."""
    t = re.sub(r'\((abbr\.?|v\.[it]\.|counter)\)', ' ', part.lower())
    t = re.sub(r'^\s*counter for\s+|[~～…]|\.\.\.|\(number of\)', ' ', t)
    return core(t), bool(re.search(r'\([^()]*\)', t))


@lru_cache(maxsize=None)
def same_text(row_meaning: str, card: str) -> bool:
    """A row part and a card part say the same thing ('five things' / 'five things'; '~ weeks' / 'weeks (duration)'). Within
    one dictionary entry the same English names the same sense. Not when both carry a bracket note: 'to look up (to)' and
    'to look up (at)' are two senses of 仰ぐ."""
    ck = [text_key(p) for p in parts(card)]
    for rp in parts(row_meaning):
        rk, rb = text_key(rp)
        if rk and any(rk == k and not (rb and b) for k, b in ck): return True
    return False


def card_credit(row_meaning: str, card: str, senses) -> tuple:
    """See _card_credit; the senses are frozen so that the pure result can be cached (the selection calls it millions of times)."""
    return _card_credit(row_meaning, card, tuple(tuple(g) for g in senses))


@lru_cache(maxsize=None)
def _card_credit(row_meaning: str, card: str, senses: tuple):
    """-> (outcome, row senses, card senses). outcome: 'same text' (same_text) | 'exact both' (a shared sense named by an exact gloss on both
    sides) | 'exact one side' (a shared sense, exact on one side, shared words on the other) | 'overlap only' (shared
    words on both sides: weak) | 'another sense' | 'row names no sense' | 'card names no sense'."""
    rs, _, rp = text_senses(row_meaning, senses)
    cs, _, cp = text_senses(card, senses)
    if same_text(row_meaning, card): return 'same text', rs, cs
    if not cs: return 'card names no sense', rs, cs
    if not rs: return 'row names no sense', rs, cs
    both = rs & cs
    if not both: return 'another sense', rs, cs
    ex = lambda by: set().union(*[a for a, k in by.values() if k == 'exact'])
    rx, cx = ex(rp), ex(cp)
    if both & rx & cx: return 'exact both', rs, cs
    if both & (rx | cx): return 'exact one side', rs, cs
    return 'overlap only', rs, cs

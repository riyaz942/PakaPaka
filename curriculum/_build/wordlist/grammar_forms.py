# curriculum/_build/wordlist/grammar_forms.py
# -*- coding: utf-8 -*-
"""Dictionary entries that grammar points teach, so they never become words (spec §5.1)."""
import re
from functools import lru_cache

GRAMMAR_POS = ("particle", "auxiliary", "copula")
GRAMMAR_AFFIXES = {"お", "ご", "みたい", "がる", "にくい", "づらい", "がたい", "かねる", "がち", "っぽい", "次第", "おき", "らしい"}
E_TO_U = dict(zip("えけげせぜてでねべぺめれ", "うくぐすずつづぬぶぷむる"))


@lru_cache(maxsize=None)
def _is_phrase(form, tagger):
    """The tokenizer splits the form into parts with a particle, an auxiliary, or て + a helper verb (と言って, 来てる)."""
    parts = [(w.surface, w.feature.pos1, w.feature.pos2) for w in tagger(form)]
    return len(parts) > 1 and any(
        pos1 in ("助詞", "助動詞") or (pos1 == "動詞" and pos2 == "非自立可能" and i and parts[i - 1][0] in ("て", "で"))
        for i, (_, pos1, pos2) in enumerate(parts))


def grammar_form(seq, index, tagger, *, listed, named):
    """Why an entry is grammar, or None when it is a word. A phrase stays a word when a JLPT row (`listed`), the beginner
    layer or an override (`named`) names it, or when it is an interjection (a greeting)."""
    e = index.entry(seq)
    form, pos = e["form"], e["pos"]
    if any(p.startswith(GRAMMAR_POS) for p in pos):
        return "particle or auxiliary"
    if form in GRAMMAR_AFFIXES:
        return "affix"
    bases = [form[:-n] + "る" for n, end in ((3, "られる"), (2, "れる")) if form.endswith(end)]
    if len(form) > 2 and form[-2] in E_TO_U:
        bases.append(form[:-2] + E_TO_U[form[-2]])
    if re.match(r"(to )?(be able to|can )", e["meaning"]) and any(index.by_form(b) for b in bases):
        return "potential form"
    if not (listed or named) and not (pos or [""])[0].startswith("interjection") and _is_phrase(form, tagger):
        return "phrase"
    return None

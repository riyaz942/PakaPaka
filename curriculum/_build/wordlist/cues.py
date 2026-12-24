# curriculum/_build/wordlist/cues.py
# -*- coding: utf-8 -*-
"""Review cues: the short phrase that tells one word from another word with its spelling (これは【本】です, ペンを二【本】)."""
import json
import re
from pathlib import Path

from wordlist.beginner import SentenceReader, check_text, spans
from wordlist.jlpt import CREDIT
from wordlist.jlpt_sense import card_credit

BUILD = Path(__file__).resolve().parents[1]
REVIEWED_LEVELS = 3  # up to this level each cue names the meaning that it shows (`reviewed`; `by` says who read it)


def load_cues():
    return json.loads((BUILD / "review_cues.json").read_text(encoding="utf-8"))


def check_cue(cue, slug, word_list, tagger, levels, grammar_level) -> list:
    """What is wrong with a cue; [] when it is right. The word's level must teach the rest of the cue, the 【target】 must
    read as the word, and no other word may show the answer."""
    items, layer = word_list.items, word_list.layer
    reader = SentenceReader(items, tagger, word_list.jlpt_words, layer.names, levels)
    start, end = cue["text"].index("【"), cue["text"].index("】") - 1
    text, readings = re.sub("[【】]", "", cue["text"]), cue.get("readings", {})
    level, reading, by_hand = levels[slug], items.reading(slug), cue.get("target_read_by_hand")
    words, grammar, _ = check_text(reader, text, level, levels, grammar_level, readings, skip=(start, end) if by_hand else None)
    out = [f"words above level {level}: {words}"] * bool(words) + [f"grammar above level {level}: {grammar}"] * bool(grammar)

    sentence = reader.read(text, readings)
    places = spans(text, sentence)
    inside, outside = [], []
    for u, (a, b) in zip(sentence.units, places):
        (inside if a < end and start < b else outside).append(u)
    keys = [u.key for u in inside] + [p.key for u in inside for p in u.parts if p.label.startswith(text[start:end])]
    if slug not in keys and not by_hand:
        out.append(f"【{text[start:end]}】 reads as {' '.join(items.name(k) for k in keys if k) or 'no word'}")
    for span, spoken in readings.items():  # 一杯 is いっぱい, but the card of 杯 asks はい
        a, spoken = text.find(span), spoken.replace(" ", "")
        if a <= start and end <= a + len(span) and span != text[start:end] and not spoken.endswith(reading):
            out.append(f"【{text[start:end]}】 sounds {spoken[-len(reading):]} in {span} ({spoken}), but its card asks {reading}")
    leaks = [items.name(u.key) for u in outside if u.key and u.key != slug and set(items.kanji(u.key)) & set(items.kanji(slug))
             and reading in items.reading(u.key)]
    if leaks:
        out.append(f"{' '.join(leaks)} shows the answer")
    if level <= REVIEWED_LEVELS:
        reviewed = cue.get("reviewed")
        if not reviewed:
            out.append("nobody reviewed the meaning of this cue")
        else:
            if (reviewed["text"], reviewed["readings"]) != (cue["text"], readings):
                out.append("the cue changed after its review: read it again")
            card = word_list.card(slug)
            evidence = card_credit(reviewed["meaning"], card, items.index.glosses(items.seq(slug)))[0]
            if evidence not in CREDIT:
                out.append(f'the cue shows "{reviewed["meaning"]}", but the card says "{card}": {evidence}')
    return out

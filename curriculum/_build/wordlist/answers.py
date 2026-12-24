# curriculum/_build/wordlist/answers.py
# -*- coding: utf-8 -*-
"""The meaning answers of a card.

The app (mobile/src/core/answer/meaningEvaluator.ts) compares the typed text with each stored text as a whole, and with the
parts of the card: it splits the card at / and ;, and drops the brackets. It gives "..." no special treatment: from the card
"bound for ..." it takes only that text, with the dots. So the generator stores each form that a person types.
scripts/meaning-answers.test.ts holds every card against the app's own code."""
import re

_DOTS = r"(?:\.{3}|…)"
_EDGE_DOTS = re.compile(rf"^[\s,]*{_DOTS}[\s,]*|[\s,]*{_DOTS}[\s,!?]*$")
_SPLIT = r";|(?<!\d)/|/(?!\d)"  # 1/10 is one answer


def _normal(text) -> str:
    """normalizeMeaning of the app."""
    return re.sub(r"\s+", " ", re.sub(r"[.,!?;:'\"]+$", "", text.strip().lower()))


def app_takes(card) -> set:
    """What the app takes from a card with no stored answer (deriveMeaningCandidates, normalized)."""
    bare = re.sub(r"\s*\([^)]*\)", " ", card).strip()
    return {_normal(p) for text in (card.strip(), bare) for p in (text, *re.split("[/;]", text)) if p.strip()}


def _clean(part) -> str:
    return re.sub(r"\s+", " ", _EDGE_DOTS.sub("", part)).strip(" ,")


def parts(text) -> list:
    """The answers in a text, with no notes: "to wake (someone) up / well, ..." -> to wake up, well. Dots at an edge mark
    another word, and they go. Dots in the middle stay: "from ... onward" without them is no English."""
    while (bare := re.sub(r"\s*\([^()]*\)", " ", text)) != text:  # an inner bracket goes first
        text = bare
    found = (_clean(p.split("(")[0]) for p in re.split(_SPLIT, text) if ")" not in p.split("(")[0])
    return [p for p in dict.fromkeys(found) if p]


def _typed(card) -> list:
    """More texts that a person types for a part of the card: "(my) father" -> my father, "-th" -> th."""
    out = []
    for part in re.split(rf"(?:{_SPLIT})(?![^(]*\))", card):
        part = re.sub(r"\s*\((?:[^()]|\([^()]*\))*\)\s*$", "", part.strip())  # a bracket at the end is a note
        if re.search(r"\([^+,;/]*\)", part):
            out.append(_clean(re.sub("[()]", "", part)))
        if part.startswith("-"):
            out.append(part[1:])
    return out


def more(card, stored, wrong=()) -> list:
    """The texts to store with the card: one answer in each, and none that the app takes from the card already.
    A verb has its "to": the card "to see / watch" also takes "to watch"."""
    texts = [card, *stored]
    verbs = [f"to {p}" for t in texts if t.startswith("to ") for p in parts(t) if not p.startswith("to ")]
    seen, out = app_takes(card) | {_normal(w) for w in wrong}, []
    for answer in [*(p for t in stored for p in parts(t)), *parts(card), *verbs, *(p for t in texts for p in _typed(t))]:
        if _normal(answer) not in seen:
            seen.add(_normal(answer))
            out.append(answer)
    return out

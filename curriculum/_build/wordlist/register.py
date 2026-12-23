# curriculum/_build/wordlist/register.py
# -*- coding: utf-8 -*-
"""How a word is used: humble, formal, rough. The dictionary marks it on the first sense of an entry."""
import re

LABELS = {"humble (kenjougo) language": "humble", "honorific or respectful (sonkeigo) language": "honorific",
          "polite (teineigo) language": "polite", "formal or literary term": "formal", "colloquial": "casual",
          "familiar language": "familiar", "male term or language": "male", "female term or language": "female", "slang": "slang",
          "children's language": "children's", "vulgar expression or word": "vulgar", "derogatory": "derogatory", "archaic": "archaic",
          "dated term": "dated", "jocular, humorous term": "jocular", "poetical term": "poetic"}
ROUGH = {"derogatory", "vulgar", "slang"}
_NOTE = re.compile("formal|polite|casual|familiar|feminine|masculine|humble|honorific|respectful|colloquial|vulgar|rude")
_MORE_FORMAL = re.compile("more (formal|polite) than")


def labels(entry) -> list:
    return [LABELS[m] for m in entry["senses"][0]["misc"] if m in LABELS] if entry["senses"] else []


def note(entry) -> str:
    """The dictionary's note on use. It goes to the item details, not to the card."""
    return "; ".join(i for i in entry["senses"][0]["info"] if _NOTE.search(i)) if entry["senses"] else ""


def card_label(entry) -> str:
    return ", ".join(labels(entry)) or ("formal" if _MORE_FORMAL.search(note(entry)) else "")


def formal_speech(entry) -> bool:
    """A humble or honorific verb (申す), or a word more formal than another one (私 わたくし). Not a noun: 奥さん is honorific
    in the dictionary, and everyday speech."""
    verb = any("verb" in p for p in entry["pos"])
    return (verb and bool({"humble", "honorific"} & set(labels(entry)))) or bool(_MORE_FORMAL.search(note(entry)))

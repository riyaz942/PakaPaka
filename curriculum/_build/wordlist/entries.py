# curriculum/_build/wordlist/entries.py
# -*- coding: utf-8 -*-
"""The words as generate.py, ladder.py and build_vocab_word_types.py read them: word_list.json plus the hand-written memory lines."""
import json
from pathlib import Path

WORD_LIST = Path(__file__).resolve().parents[1] / "word_list.json"


def load_words() -> list:
    """The rows of word_list.json, in teaching order."""
    return json.loads(WORD_LIST.read_text(encoding="utf-8"))["words"]


def vocab_entries() -> list:
    """Each word with its `mnemonic` from n5_vocab.py or n4_vocab.py. A word of those files that the list does not keep is not here."""
    from n4_vocab import N4_VOCAB
    from n5_vocab import N5_VOCAB

    lines = {v["slug"]: v["mnemonic"] for v in [*N5_VOCAB, *N4_VOCAB]}
    return [{**w, "mnemonic": lines.get(w["slug"])} for w in load_words()]

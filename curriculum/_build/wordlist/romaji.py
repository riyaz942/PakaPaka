# curriculum/_build/wordlist/romaji.py
# -*- coding: utf-8 -*-
"""Romaji for the slug of a new word."""
import re

from sources import katakana_to_hiragana

_ROMAJI = {
    "きゃ": "kya", "きゅ": "kyu", "きょ": "kyo", "しゃ": "sha", "しゅ": "shu",
    "しょ": "sho", "ちゃ": "cha", "ちゅ": "chu", "ちょ": "cho", "にゃ": "nya",
    "にゅ": "nyu", "にょ": "nyo", "ひゃ": "hya", "ひゅ": "hyu", "ひょ": "hyo",
    "みゃ": "mya", "みゅ": "myu", "みょ": "myo", "りゃ": "rya", "りゅ": "ryu",
    "りょ": "ryo", "ぎゃ": "gya", "ぎゅ": "gyu", "ぎょ": "gyo", "じゃ": "ja",
    "じゅ": "ju", "じょ": "jo", "ぢゃ": "ja", "ぢゅ": "ju", "ぢょ": "jo",
    "びゃ": "bya", "びゅ": "byu", "びょ": "byo", "ぴゃ": "pya", "ぴゅ": "pyu",
    "ぴょ": "pyo", "ふぁ": "fa", "ふぃ": "fi", "ふぇ": "fe", "ふぉ": "fo",
    "うぃ": "wi", "うぇ": "we", "てぃ": "ti", "でぃ": "di", "とぅ": "tu",
    "どぅ": "du", "しぇ": "she", "じぇ": "je", "ちぇ": "che", "つぁ": "tsa",
    "つぃ": "tsi", "つぇ": "tse", "つぉ": "tso", "ゔぁ": "va", "ゔぃ": "vi",
    "ゔぇ": "ve", "ゔぉ": "vo",
    "あ": "a", "い": "i", "う": "u", "え": "e", "お": "o",
    "か": "ka", "き": "ki", "く": "ku", "け": "ke", "こ": "ko",
    "さ": "sa", "し": "shi", "す": "su", "せ": "se", "そ": "so",
    "た": "ta", "ち": "chi", "つ": "tsu", "て": "te", "と": "to",
    "な": "na", "に": "ni", "ぬ": "nu", "ね": "ne", "の": "no",
    "は": "ha", "ひ": "hi", "ふ": "fu", "へ": "he", "ほ": "ho",
    "ま": "ma", "み": "mi", "む": "mu", "め": "me", "も": "mo",
    "や": "ya", "ゆ": "yu", "よ": "yo",
    "ら": "ra", "り": "ri", "る": "ru", "れ": "re", "ろ": "ro",
    "わ": "wa", "ゐ": "wi", "ゑ": "we", "を": "wo", "ん": "n",
    "が": "ga", "ぎ": "gi", "ぐ": "gu", "げ": "ge", "ご": "go",
    "ざ": "za", "じ": "ji", "ず": "zu", "ぜ": "ze", "ぞ": "zo",
    "だ": "da", "ぢ": "ji", "づ": "zu", "で": "de", "ど": "do",
    "ば": "ba", "び": "bi", "ぶ": "bu", "べ": "be", "ぼ": "bo",
    "ぱ": "pa", "ぴ": "pi", "ぷ": "pu", "ぺ": "pe", "ぽ": "po",
    "ゔ": "vu",
    "ぁ": "a", "ぃ": "i", "ぅ": "u", "ぇ": "e", "ぉ": "o",
    "ゃ": "ya", "ゅ": "yu", "ょ": "yo", "ゕ": "ka", "ゖ": "ke", "ゎ": "wa",
}


def romaji(reading):
    """Hepburn-ish romaji for a kana reading, for the slug.

    The shipped N5/N4 slugs are romaji readings (`watashi`, `tomodachi`), so the
    derived ones are too. Not a transliteration anybody reads — it is an ASCII
    identity for a word, and it only has to be stable and legible."""
    kana = katakana_to_hiragana(reading)
    out = []
    i = 0
    while i < len(kana):
        pair = kana[i:i + 2]
        if pair in _ROMAJI:
            out.append(_ROMAJI[pair])
            i += 2
            continue
        ch = kana[i]
        if ch == "っ":
            # Small tsu doubles the consonant that follows it (きって -> kitte).
            nxt = _ROMAJI.get(kana[i + 1:i + 3]) or _ROMAJI.get(kana[i + 1:i + 2], "")
            out.append(nxt[0] if nxt else "")
        elif ch == "ー":
            # Long-vowel mark: repeat the vowel it lengthens (コーヒー -> koohii).
            tail = "".join(out)
            out.append(tail[-1] if tail and tail[-1] in "aiueo" else "")
        else:
            out.append(_ROMAJI.get(ch, ""))
        i += 1
    return re.sub(r"[^a-z]+", "", "".join(out))

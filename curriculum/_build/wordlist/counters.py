# curriculum/_build/wordlist/counters.py
# -*- coding: utf-8 -*-
"""The reviewed readings of numbers with counters (spec §5.2). counters.json holds them, checked by hand from standard
Tokyo usage. A number and counter that the table does not cover has no reading: never a guess.

The kind of a reading:
  regular  the reading of the number + the counter's own reading (二冊 に・さつ);
  change   a sound change that the counter's lesson must show in a table (一匹 いっぴき, 四人 よにん);
  lexical  a word of its own, which the learner meets only as a vocabulary item (一人 ひとり, 二十歳 はたち)."""
import json
import re
from pathlib import Path
from typing import NamedTuple, Optional

COUNTERS = json.loads((Path(__file__).resolve().parents[1] / "counters.json").read_text(encoding="utf-8"))
DIGIT = {c: n for n, c in enumerate("〇一二三四五六七八九")}
UNIT = {"十": 10, "百": 100, "千": 1000}
KANJI_NUMBER = re.compile(r"[〇一二三四五六七八九十百千万]+")
ARABIC = str.maketrans("０１２３４５６７８９", "0123456789")
# The first reading of a digit is the one inside a larger number.
DIGITS = {1: ["いち"], 2: ["に"], 3: ["さん"], 4: ["よん", "し"], 5: ["ご"], 6: ["ろく"], 7: ["なな", "しち"], 8: ["はち"], 9: ["きゅう", "く"]}
BLOCKS = {1000: ("せん", {3: "さんぜん", 8: "はっせん"}), 100: ("ひゃく", {3: "さんびゃく", 6: "ろっぴゃく", 8: "はっぴゃく"}), 10: ("じゅう", {})}
DAYS = {1: "いちにち", 2: "ににち", 3: "さんにち", 5: "ごにち", 6: "ろくにち", 7: "しちにち", 8: "はちにち", 9: "くにち"}  # after a ten


class Reading(NamedTuple):
    text: str
    kind: str


class Check(NamedTuple):
    ok: bool
    kind: Optional[str]
    expected: list  # every reviewed reading; empty when there is no rule


def parse_number(text):
    """'三百' -> 300, '７' -> 7, '何' -> '何'; None when the text is not a number."""
    if text == "何":
        return "何"
    ascii_text = text.translate(ARABIC)
    if ascii_text.isascii() and ascii_text.isdigit():
        return int(ascii_text)
    if not KANJI_NUMBER.fullmatch(text):
        return None
    total, digit = 0, 0
    for c in text:
        if c in DIGIT:
            digit = DIGIT[c]
        elif c == "万":
            total, digit = ((total + digit) or 1) * 10000, 0
        else:
            total, digit = total + (digit or 1) * UNIT[c], 0
    return total + digit


def _plain(n):
    """The readings of a number without a counter."""
    out = [""]
    if n >= 10000:
        out, n = [r + "まん" for r in _plain(n // 10000)], n % 10000
    for size, (name, changed) in BLOCKS.items():
        times, n = divmod(n, size)
        if times:
            block = changed.get(times) or (DIGITS[times][0] if times > 1 else "") + name
            out = [r + block for r in out]
    return [r + d for r in out for d in DIGITS[n]] if n else out


def readings(number, counter) -> list:
    """Every reviewed reading of a number (or 何) with a counter (or None). Empty: no rule."""
    if counter is None:
        return [Reading(r, "regular") for r in (["なに", "なん"] if number == "何" else _plain(number))]
    c = COUNTERS.get(counter)
    if c is None or number is None:
        return []
    row = lambda n: [Reading(r, c["readings"][str(n)]["kind"]) for r in c["readings"][str(n)]["read"]]  # noqa: E731
    if number == "何":
        return row("何") if "何" in c["readings"] else []
    if number < 1 or (c["top"] and number > c["top"]):
        return []
    if str(number) in c["special"]:
        return [Reading(r, s["kind"]) for s in c["special"][str(number)] for r in s["read"]]
    if number <= 10:
        return row(number)
    last = number % 10
    if last:  # the counter goes with the last digit: 二十五歳 = にじゅう + ごさい
        if counter == "日":
            tail = [Reading(DAYS[last], "regular")]
        elif c["readings"][str(last)]["kind"] == "lexical":  # 二十一人 にじゅういちにん
            tail = [Reading(DIGITS[last][0] + c["citation"], "regular")]
        else:
            tail = row(last)
        return [Reading(head + t.text, t.kind) for head in _plain(number - last) for t in tail]
    if number % 100 == 0:  # 三百円; other counters change here (百本 ひゃっぽん), and no one has reviewed them
        return [Reading(r + c["citation"], "regular") for r in _plain(number)] if c["after_hundreds"] else []
    tens = number % 100 // 10
    return [Reading(head + (DIGITS[tens][0] if tens > 1 else "") + t.text, t.kind) for head in _plain(number - number % 100) for t in row(10)]


def split_count(form):
    """'７時' -> ('７', '時'); None when the word is not a number + a counter of the table."""
    for c in sorted(COUNTERS, key=len, reverse=True):
        if form.endswith(c) and parse_number(form[:-len(c)] or "-") is not None:
            return form[:-len(c)], c
    return None


def check(number_text, counter, reading) -> Check:
    found = readings(parse_number(number_text), counter)
    kind = next((r.kind for r in found if r.text == reading), None)
    return Check(kind is not None, kind, [r.text for r in found])

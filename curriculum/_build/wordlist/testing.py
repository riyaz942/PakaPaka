# curriculum/_build/wordlist/testing.py
# -*- coding: utf-8 -*-
"""Slow data that the tests share, so one test run loads it once."""
import gzip
import json
from functools import lru_cache
from pathlib import Path

BUILD = Path(__file__).resolve().parents[1]
DATA = BUILD / "data"
PREVIEW = BUILD.parents[1] / ".workbench/level-preview"
HAS_SOURCES = all((DATA / p).exists() for p in ("JMdict_e.gz", "jlpt/n5.csv", "subtitle_counts.json"))
NEEDS_SOURCES = "needs fetch_sources.sh --wordlist"


@lru_cache(maxsize=None)
def index():
    from wordlist.index import JmdictIndex
    return JmdictIndex()


@lru_cache(maxsize=None)
def tagger():
    import fugashi
    return fugashi.Tagger()


@lru_cache(maxsize=None)
def jlpt_found():
    from wordlist import jlpt
    return jlpt.match(jlpt.load_rows(DATA / "jlpt"), jlpt.lookup(index(), tagger()), jlpt.load_reviewed())


@lru_cache(maxsize=None)
def subtitle_use():
    from wordlist.subtitles import load_use
    return load_use(index())


@lru_cache(maxsize=None)
def preview():
    """The data of the approved preview page (local only), or None."""
    page = PREVIEW / "preview.html"
    return json.loads(page.read_text(encoding="utf-8").split("const D = ")[1].split(";\n")[0]) if page.exists() else None


# What the decisions after the approval change in the approved list (spec §27-§34). Any other difference is a mistake.
SECOND_CARDS = {"seq:1191740", "seq:1610400"}  # うち "one's house" and つける "to turn on": the kept card teaches both
ROWS = {  # the JLPT row is a grammar pattern, or it means another entry (jlpt_reviewed.json)
    "seq:1002970", "seq:1009670", "seq:1156990", "seq:1178920",  # かもしれない, によると, 易い, おいて
    "seq:2429130", "seq:2810460", "seq:2862559"}  # 帳台 (now 頂戴), 一目 いちもく (now ひとめ), コック "faucet" (now "cook")


def key(word):
    """A word of the list, as the approved list names it."""
    return word["slug"] if word["kept"] else f"seq:{word['seq']}"


@lru_cache(maxsize=None)
def left():
    """The words of the approved list that a decision takes out."""
    out = {name for names in decisions().subtitles["out"].values() for name in names}
    return SECOND_CARDS | ROWS | {k for k in golden()["order"] if k.startswith("seq:") and (
        int(k[4:]) in decisions().equivalences or
        int(k[4:]) not in jlpt_found().words and f"{golden()['items'][k]['form']}({golden()['items'][k]['reading']})" in out)}


@lru_cache(maxsize=None)
def came():
    """The words that a person added (in kana, with `add`, or as the right entry of a row), and `filled()`."""
    names = {n for n, d in decisions().exceptions["words"].items() if d["decision"] == "kana"}
    kana = {s for s in jlpt_found().words if f"{index().entry(s)['form']}({index().entry(s)['reading']})" in names}
    items = word_list().items
    added = kana | {items.seq(items.shown(n)) for n in decisions().overrides["add"]}
    return {key(w) for w in word_list().words if w["seq"] in added and w["source"] != "apart"} | filled()


@lru_cache(maxsize=None)
def filled():
    """The next words of the queues: they take the places of the words that left."""
    approved, items = set(golden()["order"]), word_list().items
    by_hand = {items.seq(items.shown(n)) for n in decisions().overrides["add"]} | {
        s for s in jlpt_found().words if decisions().exceptions["words"].get(f"{index().entry(s)['form']}({index().entry(s)['reading']})", {}).get("decision") == "kana"}
    return {key(w) for w in word_list().words if key(w) not in approved and w["seq"] not in by_hand}


@lru_cache(maxsize=None)
def golden():
    """The inner state of the approved list (Shopping B), as the preview of 14 December 2026 saved it."""
    return json.loads(gzip.decompress((BUILD / "testdata/approved_list.json.gz").read_bytes()))


@lru_cache(maxsize=None)
def sources():
    import levels
    import sources as archives
    from wordlist.baseline import load_baseline
    from wordlist.build import sources_from
    return sources_from(index(), tagger(), jlpt_found(), subtitle_use(), load_baseline(), archives.load_kanjidic2(), levels.load_overrides("vocabulary"))


@lru_cache(maxsize=None)
def decisions():
    from wordlist.build import load_all_decisions
    return load_all_decisions()


@lru_cache(maxsize=None)
def word_list():
    from wordlist.build import build
    return build(sources())


@lru_cache(maxsize=None)
def items():
    """Today's words and the dictionary, with the kanji set of the approved list."""
    from wordlist.items import Items
    return Items(sources().words, sources().matches, index(), set(golden()["allowed"]))

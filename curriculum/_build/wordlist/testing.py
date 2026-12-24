# curriculum/_build/wordlist/testing.py
# -*- coding: utf-8 -*-
"""Slow data that the tests share, so one test run loads it once."""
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


# The one decision after the approved list (2026-12-24): 内 stays a word, so the second うち goes.
UCHI = ("v-uchi", "seq:1191740")
# The levels that differ from the approved list after that decision and the order of 位 and 管: 来 入り 空き 高 大きくなる 私立 死人 同然 内 体制 位 基準 管.
MOVED = {"v-uchi": 15, "seq:1547710": 7, "v-iri": 8, "v-aki": 9, "seq:2183260": 11, "seq:2840112": 12, "v-shiritsu": 13, "seq:1310900": 14, "seq:1452950": 15, "seq:2098290": 16, "v-taisei": 29, "seq:2068010": 30, "v-kijun": 30, "v-kan": 31}


@lru_cache(maxsize=None)
def golden():
    """The inner state of the approved list (Shopping B), saved by the local preview; or None."""
    path = PREVIEW / "golden/shopB.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def levels_now():
    """word -> level: the approved list with the decisions after it."""
    return {k: lv for k, lv in {**golden()["w_level"], **MOVED}.items() if k != "seq:1191740"}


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

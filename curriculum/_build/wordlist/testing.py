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


# The words that the operator's decisions of 2026-12-24 add to the approved list, and the second うち that leaves (spec §27, §28, §30).
DECIDED = {"v-uchi", "seq:1191740", "seq:1153520", "seq:1595020", "seq:1257040"}


@lru_cache(maxsize=None)
def golden():
    """The inner state of the approved list (Shopping B), saved by the local preview; or None."""
    path = PREVIEW / "golden/shopB.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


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

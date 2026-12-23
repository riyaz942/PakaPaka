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

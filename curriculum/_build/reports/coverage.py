# curriculum/_build/reports/coverage.py
# -*- coding: utf-8 -*-
"""How much Japanese the word list covers at each level. A check only: it never picks a word (spec 5.10).

    .venv/bin/python reports/coverage.py

Adds its tables to reports/word-list-report.json. wordlist/build.py writes that file new, so run this after it.
The anime list is local: download it from jiten.moe (Other -> Anime -> CSV) to data/jiten_anime_freq.csv. The shares go
into the report; the words go to data/anime-missing.local.json, which git ignores.
"""
import bz2
import csv
import json
import sys
from collections import Counter
from functools import lru_cache
from itertools import islice
from multiprocessing import Pool
from pathlib import Path

BUILD = Path(__file__).resolve().parents[1]
sys.path[:0] = [p for p in (str(BUILD), str(BUILD / "import")) if p not in sys.path]

import count_subtitles  # noqa: E402
from wordlist.beginner import SentenceReader  # noqa: E402
from wordlist.grammar_forms import grammar_form  # noqa: E402
from wordlist.build import NOT_WORDS  # noqa: E402

REPORT = BUILD / "reports/word-list-report.json"
SENTENCES = BUILD / "data/jpn_sentences.tsv.bz2"
ANIME = BUILD / "data/jiten_anime_freq.csv"
ANIME_MISSING = BUILD / "data/anime-missing.local.json"
LEVELS = (5, 10, 20, 30, 45, 60)
TOPS = (1000, 5000, 10000)
NEVER = 99
BATCH, WORKERS, MISSING_ROWS = 10_000, 6, 60


def sentence_words(text, tagger, headwords):
    """-> ([(place, (dictionary form, reading, lemma))] of the content words, [(place, length, key)] of the runs that spell
    a word). The same tokens as import/count_subtitles.py: no particles, auxiliaries, names or numbers."""
    tokens = [count_subtitles._token(w) for w in tagger(text)]
    content = [(i, (base, reading, lemma)) for i, (_, base, _, reading, pos1, pos2, lemma) in enumerate(tokens)
               if pos1 not in count_subtitles.SKIP_POS1 and pos2 not in count_subtitles.SKIP_POS2]
    runs = []
    for n in (2, 3, 4):
        for j in range(len(tokens) - n + 1):
            *head, last = tokens[j:j + n]
            form = "".join(t[0] for t in head) + last[1]
            if form in headwords:
                runs.append((j, n, (form, "".join(t[2] for t in head) + last[3], "")))
    return content, runs


def _read_batch(lines):
    return [s for x in lines if (s := sentence_words(x, count_subtitles._tagger, count_subtitles._headwords))[0]]


def read_sentences(path, item_of) -> list:
    """Each sentence of the Tatoeba export, with the item of each word (None: no dictionary entry)."""
    with bz2.open(path, "rt", encoding="utf-8") as f, Pool(WORKERS, count_subtitles._start) as pool:
        texts = (p[2] for line in f if len(p := line.rstrip("\n").split("\t")) > 2 and p[2])
        return [([(i, item_of(k)) for i, k in content], [(j, n, item_of(k)) for j, n, k in runs])
                for batch in pool.imap(_read_batch, iter(lambda: list(islice(texts, BATCH)), [])) for content, runs in batch]


def taught_words(sentences, level) -> list:
    """The item of each content word: the word itself, or an earlier taught word that a run of tokens spells (日本語 for 日本 + 語).
    level: item -> its level, or None."""
    at = lambda item: level(item) or NEVER  # noqa: E731
    return [[min([item, *(k for j, n, k in runs if j <= i < j + n)], key=at) for i, item in content] for content, runs in sentences]


def exposure(tokens, level_of, level):
    """(share of the content words that are taught by `level`, share of the sentences with every content word taught)"""
    known = [[level_of.get(t, NEVER) <= level for t in sentence] for sentence in tokens]
    return sum(map(sum, known)) / sum(map(len, known)), sum(map(all, known)) / len(known)


def exposure_table(now, new, now_level, new_level) -> dict:
    rows = []
    for level in LEVELS:
        (a, b), (c, d) = exposure(now, now_level, level), exposure(new, new_level, level)
        rows.append([level, *(f"{x:.0%}" for x in (a, c, b, d))])
    return {"id": "exposure", "title": f"Content-word exposure: {len(new):,} Japanese sentences of Tatoeba",
            "note": "The share of content words (no particles, auxiliaries, names or numbers) whose word is taught by the level, and the "
                    "share of sentences in which every content word is taught. This is exposure, not comprehension: it ignores grammar, "
                    "conjugation, particles and word sense, and it counts a taught word as known.",
            "cols": ["By level", "Words, old list", "Words, new list", "Whole sentences, old list", "Whole sentences, new list"], "rows": rows}


def missing_table(tokens, new_level, items, jlpt_words) -> dict:
    missing = Counter(t for sentence in tokens for t in sentence if t and t not in new_level and set(items.kanji(t)) <= items.kanji_set)
    rows = [[items.form(k), items.reading(k), items.index.entry(items.seq(k))["meaning"], n, f"N{jlpt_words[items.seq(k)]}" if items.seq(k) in jlpt_words else ""]
            for k, n in missing.most_common(MISSING_ROWS)]
    return {"id": "exposure-missing", "title": "Frequent Tatoeba words that the list does not teach",
            "note": "Candidates for word_list_overrides.json. Most of them are grammar.", "cols": ["Word", "Reading", "Meaning", "Uses", "JLPT"], "rows": rows}


def load_anime_ranks(path, items, use, tagger) -> list:
    """The content words of the list, the most frequent first. Jiten can name the wrong entry for a kana token (藻 for the
    particle も), so of the entries of the spelling and the kana entries of the reading, the one with the most subtitle use counts."""
    index, ranked, seen = items.index, [], set()
    with open(path, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            entries = {e["seq"]: e for e in [*index.by_key(r["Word"], r["Form"]), *index.by_key(r["Form"], r["Form"])]}
            if not entries:
                continue
            seq = max(entries, key=lambda s: (use.get(s, 0), index.is_common(s), -s))
            if seq in seen:
                continue
            seen.add(seq)
            if not any(p.startswith(NOT_WORDS) for p in entries[seq]["pos"]) and not grammar_form(seq, index, tagger, listed=False, named=False):
                ranked.append(items.key(seq))
    return list(dict.fromkeys(ranked))


def anime_share(ranked, level_of, level, top) -> float:
    words = ranked[:top]
    return sum(level_of.get(k, NEVER) <= level for k in words) / len(words)


def anime_table(ranked, now_level, new_level) -> dict:
    """Shares only: the list itself stays on this computer."""
    out = {"id": "anime", "title": "Frequent anime words that the list teaches", "cols": ["By level"], "rows": []}
    if ranked is None:
        return {**out, "note": f"not run: {ANIME.name} is missing"}
    for top in TOPS:
        out["cols"] += [f"Top {top:,}, old list", f"Top {top:,}, new list"]
    out["rows"] = [[level, *(f"{int(1000 * anime_share(ranked, at, level, top)) / 10}%" for top in TOPS for at in (now_level, new_level))] for level in LEVELS]
    return {**out, "note": "The share of the most frequent content words in the subtitles of 3,927 anime (ranks from jiten.moe, CC BY-SA 4.0; the "
                           "list is local). It is a share of words, not of word use."}


def append_tables(tables, path=REPORT):
    ids = {t["id"] for t in tables}
    rows = [t for t in json.loads(path.read_text(encoding="utf-8"))["tables"] if t["id"] not in ids] + tables
    path.write_text('{"tables": [\n' + ",\n".join(json.dumps(t, ensure_ascii=False) for t in rows) + "\n]}\n", encoding="utf-8")


def main():
    from levels import load_ladder
    from wordlist.build import build, load_sources
    src = load_sources(BUILD / "data")
    got = build(src)
    items = got.items
    new_level = {slug: e["level"] for slug, e in load_ladder()["vocabulary"].items()}
    now_level = {}
    for w in sorted(got.today.values(), key=lambda w: w.level):
        for key in {w.slug, items.key(items.matches[w.slug])} if w.slug in items.matches else {w.slug}:
            now_level.setdefault(key, w.level)
    reader = SentenceReader(items, src.tagger, got.jlpt_words, got.layer.names, new_level)
    sentences = read_sentences(SENTENCES, lru_cache(maxsize=None)(lambda key: reader.token_key(*key)))
    new = taught_words(sentences, new_level.get)
    tables = [exposure_table(taught_words(sentences, now_level.get), new, now_level, new_level), missing_table(new, new_level, items, got.jlpt_words)]
    ranked = load_anime_ranks(ANIME, items, src.use, src.tagger) if ANIME.exists() else None
    tables.append(anime_table(ranked, now_level, new_level))
    if ranked:
        lost = [{"word": items.name(k), "meaning": items.index.entry(items.seq(k))["meaning"], "rank": n} for n, k in enumerate(ranked[:5000], 1)
                if k not in new_level and items.index.is_common(items.seq(k)) and set(items.kanji(k)) <= items.kanji_set]
        ANIME_MISSING.write_text(json.dumps(lost, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    append_tables(tables)
    for t in tables:
        if t["id"] != "exposure-missing":
            print(t["title"], t["cols"], *t["rows"], sep="\n  ")


if __name__ == "__main__":
    main()

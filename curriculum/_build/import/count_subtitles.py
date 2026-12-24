# curriculum/_build/import/count_subtitles.py
# -*- coding: utf-8 -*-
"""Count subtitle words by dictionary form, reading, lemma and part of speech (spec §5.1).

    .venv/bin/python import/count_subtitles.py data/ja.txt.gz data/subtitle_counts.json

A run of 2-4 tokens that spells a JMdict headword with kanji counts too, with no lemma and no part of speech:
日本+語 -> 日本語, 気+に+入っ -> 気に入る. The output holds counts only, no subtitle text.
"""
import gzip
import json
import sys
from collections import Counter
from itertools import islice
from multiprocessing import Pool
from pathlib import Path

import fugashi

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sources  # noqa: E402

SKIP_POS1 = {"助詞", "助動詞", "補助記号", "記号", "空白"}
SKIP_POS2 = {"固有名詞", "数詞"}  # names and numbers
UNIDIC_TO_JMDICT_POS = {"名詞": "n", "代名詞": "pn", "動詞": "v", "形容詞": "adj-i", "形状詞": "adj-na", "副詞": "adv",
                        "連体詞": "adj-pn", "接続詞": "conj", "感動詞": "int", "接頭辞": "pref", "接尾辞": "suf"}
KATA2HIRA = str.maketrans({chr(c): chr(c - 0x60) for c in range(0x30A1, 0x30F7)})
BATCH, WORKERS = 20_000, 6


def _token(w):
    """(surface, dictionary form, reading, dictionary reading, pos1, pos2, lemma)"""
    f = w.feature
    base = f.orthBase if f.orthBase and f.orthBase != "*" else w.surface
    return (w.surface, base, (f.kana or "").translate(KATA2HIRA), (f.kanaBase or "").translate(KATA2HIRA),
            f.pos1, f.pos2, (f.lemma or "").split("-")[0])


def count_lines(lines, tagger, headwords):
    """Counter of (dictionary form, hiragana reading, lemma, JMdict part of speech)."""
    counts = Counter()
    for line in lines:
        tokens = [_token(w) for w in tagger(line.strip())]
        for _, base, _, reading, pos1, pos2, lemma in tokens:
            if pos1 not in SKIP_POS1 and pos2 not in SKIP_POS2:
                counts[(base, reading, lemma, UNIDIC_TO_JMDICT_POS.get(pos1, pos1))] += 1
        for n in (2, 3, 4):
            for j in range(len(tokens) - n + 1):
                *head, last = tokens[j:j + n]
                form = "".join(t[0] for t in head) + last[1]
                if form in headwords:
                    counts[(form, "".join(t[2] for t in head) + last[3], "", "")] += 1
    return counts


def rows(counts):
    """In the order of first use, so words with equal counts always have the same order."""
    return [[*key, n] for key, n in counts.items()]


def _start():
    global _tagger, _headwords
    _tagger = fugashi.Tagger()
    _headwords = {k["form"] for e in sources.load_jmdict_entries() for k in e["kanji"] if len(k["form"]) >= 2}


def _count_batch(lines):
    return len(lines), count_lines(lines, _tagger, _headwords)


def main(src, out):
    try:
        sources._data_path("JMdict_e.gz")  # an error inside the pool would start its workers again without end
    except FileNotFoundError as e:
        sys.exit(str(e))
    total, counts = 0, Counter()
    with gzip.open(src, "rt", encoding="utf-8", errors="replace") as f, Pool(WORKERS, _start) as pool:
        for n, part in pool.imap(_count_batch, iter(lambda: list(islice(f, BATCH)), [])):
            total += n
            counts.update(part)
    Path(out).write_text(json.dumps(rows(counts), ensure_ascii=False), encoding="utf-8")
    print(f"{total:,} lines, {len(counts):,} forms, {sum(counts.values()):,} words -> {out}")


if __name__ == "__main__":
    main(*sys.argv[1:3])

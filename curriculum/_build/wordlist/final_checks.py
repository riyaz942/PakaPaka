# curriculum/_build/wordlist/final_checks.py
# -*- coding: utf-8 -*-
"""The checks of the word list that need the final levels. ladder.py runs them after it places the words.

beginner_manifest.json holds the reviewed words of levels 1-3 in teaching order. A word list or a ladder that changes one
of them stops the build, so new counts cannot swap a reviewed beginner word. After a change on purpose, write the new
proposal, read it, and set its status to "approved" (a release needs that):

    .venv/bin/python -m wordlist.final_checks --propose
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

BUILD = Path(__file__).resolve().parents[1]
sys.path[:0] = [p for p in (str(BUILD), str(BUILD / "import")) if p not in sys.path]

from wordlist.beginner import SentenceReader, check_sentences, run_negative_cases  # noqa: E402
from wordlist.cues import check_cue, load_cues  # noqa: E402
from wordlist.same_spelling import order_ok  # noqa: E402

MANIFEST = BUILD / "beginner_manifest.json"
MANIFEST_LEVELS = 3


def manifest_items(rows, ladder, kanji_level) -> list:
    """The words of levels 1-3 as a beginner meets them. kanji_level: character -> level."""
    out = []
    for r in rows:
        at = ladder["vocabulary"][r["slug"]]
        if at["level"] <= MANIFEST_LEVELS:
            out.append({"slug": r["slug"], "form": r["form"], "reading": r["reading"], "card": r["meaning"], "register": r["register_label"],
                        "level": at["level"], "order": at["sort_order"], "kanji": [[c, kanji_level[c]] for c in dict.fromkeys(r["form"]) if c in kanji_level],
                        "starter": r["starter"]})
    return sorted(out, key=lambda x: (x["level"], x["order"]))


def items_hash(items) -> str:
    return hashlib.sha256(json.dumps(items, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def manifest_drift(manifest, now) -> list:
    """What differs from the reviewed words, one line for each word."""
    if manifest["items_sha256"] != items_hash(manifest["items"]):
        return ["beginner_manifest.json was edited by hand: its hash is wrong"]
    old, new = ({x["slug"]: x for x in items} for items in (manifest["items"], now))
    out = []
    for slug in [*old, *(s for s in new if s not in old)]:
        a, b = old.get(slug), new.get(slug)
        what = "leaves levels 1-3" if b is None else "is new in levels 1-3" if a is None else ", ".join(
            f"{f} {a[f]} -> {b[f]}" for f in a if a[f] != b[f])
        if what:
            out.append(f"reviewed beginner word {(a or b)['form']} ({slug}): {what}")
    return out


def problems(got, tagger, ladder, kanji_level) -> list:
    """got: the WordList of wordlist/build.py."""
    level = {s: e["level"] for s, e in ladder["vocabulary"].items()}
    grammar = {s: e["level"] for s, e in ladder["grammar"].items()}
    out = []
    for r in got.words:
        after = r["after"]
        if after and not order_ok(after["placement"], level[after["slug"]], level[r["slug"]], bool(r["pin"])):
            out.append(f"{r['form']} {r['reading']} (level {level[r['slug']]}) comes before {after['slug']} (level {level[after['slug']]})")
    reader = SentenceReader(got.items, tagger, got.jlpt_words, got.layer.names, level)
    for s in check_sentences(got.layer, reader, level, grammar):
        if s.words_above or s.grammar_above:
            out.append(f"beginner sentence {s.ja} (level {s.level}): above its level: {s.words_above + s.grammar_above}")
    out += [f"the sentence check does not work: {w}" for w in run_negative_cases(got.layer, reader, level, grammar)]
    for slug, cue in load_cues().items():
        out += [f"review cue {cue['text']} ({slug}): {p}" for p in check_cue(cue, slug, got, tagger, level, grammar)]
    return out + manifest_drift(json.loads(MANIFEST.read_text(encoding="utf-8")), manifest_items(got.words, ladder, kanji_level))


def propose(items):
    MANIFEST.write_text(json.dumps({
        "_about": "The words of levels 1-3 in teaching order. Written by wordlist/final_checks.py --propose; a person sets the status to approved.",
        "status": "proposal", "items_sha256": items_hash(items), "items": items}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--propose", action="store_true", required=True, help="write levels 1-3 of ladder.json as a new proposal")
    ap.parse_args()
    from levels import load_ladder
    from wordlist.entries import load_words
    slug_of = json.loads((BUILD / "skeleton.json").read_text(encoding="utf-8"))["kanji"]
    from n4_kanji import N4_KANJI
    from n5_kanji import N5_KANJI
    ladder = load_ladder()
    propose(manifest_items(load_words(), ladder, {k["char"]: ladder["kanji"][k["slug"]]["level"] for k in [*N5_KANJI, *N4_KANJI, *slug_of]}))


if __name__ == "__main__":
    main()

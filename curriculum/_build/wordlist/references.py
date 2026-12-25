# curriculum/_build/wordlist/references.py
# -*- coding: utf-8 -*-
"""Point the links of today's sentences and passages at the new word list (spec §5.6).

A link to a merged word goes to the word that keeps it. A sentence or passage with a link to a word that left goes to
reports/reference-draft.json: it stays in its source file, and generate.py leaves it out until the content project
rewrites it. The text never changes here. Run it after wordlist/build.py and before ladder.py:

    .venv/bin/python -m wordlist.references
"""
import functools
import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import NamedTuple

BUILD = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BUILD))

from generate_content import spans as spans_lib  # noqa: E402
from wordlist.baseline import load_baseline  # noqa: E402
from wordlist.current_words import load_current  # noqa: E402
from wordlist.entries import load_words  # noqa: E402

DRAFT = BUILD / "reports/reference-draft.json"
REFERENCE = BUILD / "jlpt_reference.json"
POOL, EXAMPLES = BUILD.parent / "grammar/pool.json", BUILD.parent / "vocabulary/examples.json"
READINGS = BUILD / "readings.py"
ENDINGS = ("に", "です")  # 一緒に is now 一緒, 大丈夫です is now 大丈夫


class Link(NamedTuple):
    where: str  # 'grammar:<slug>#<n>', 'vocabulary:<slug>#<n>' or 'passage:<slug>'
    slug: str
    text: str   # the linked text; empty when the sentence marks no place for the word


class Resolution(NamedTuple):
    remap: dict
    draft: list
    with_suru: set  # 電話する is now 電話 + する: its sentences link both


class Sources(NamedTuple):
    pool: dict
    examples: dict
    passages: list


def _is_form(text, spellings):
    """電話して is a form of 電話する, and the item 電話 holds it."""
    nouns = {s[:-2] for s in spellings if s.endswith("する")}
    return not text or text in spellings | nouns or any(text.startswith(n) for n in nouns)


def resolve(today, words, merged, links) -> Resolution:
    """today: the old words; words: rows of word_list.json; merged: retiring slug -> kept slug."""
    old, live = {w.slug: w for w in today}, {w["slug"]: w for w in words}
    spellings = {s: {w["form"], w["reading"], *w["also_read"]} for s, w in live.items()}
    for slug, w in old.items():
        kept = slug if slug in live else merged.get(slug)
        if kept:
            spellings[kept] |= {w.form, w.reading}
    by_form = {w["form"]: s for s, w in live.items()}
    remap, draft = {}, []
    for link in links:
        if link.slug in live:
            continue
        form = old[link.slug].form if link.slug in old else ""
        kept = merged.get(link.slug) or next((by_form[form[:-len(e)]] for e in ENDINGS if form.endswith(e) and form[:-len(e)] in by_form), None)
        if kept and (link.slug not in merged or _is_form(link.text, spellings[kept])):
            remap[link.slug] = kept
        else:
            draft.append({"where": link.where.split(":")[0], "id": link.where, "old_slug": link.slug, "text": link.text or form,
                          "reason": f"the text is not a form of {live[kept]['form']}" if kept else "the word left the list"})
    return Resolution(remap, draft, {s for s, kept in remap.items() if old[s].form.endswith("する") and not live[kept]["form"].endswith("する")})


def span_for(word, span, text):
    """The span of a passage for its new word, or None when the text has no form of the word that the compiler can check."""
    out = {"vocabulary_slug": word["slug"], "start": span["start"], "end": span["end"]}
    if text.startswith(word["form"]):
        return {**out, "end": span["start"] + len(word["form"])}
    if word["form"].endswith("する") and text.startswith(word["form"][:-2]):
        return {**out, "surface_form": text, "inflection": span.get("inflection", spans_lib.STEM)}
    return None


def load_sources() -> Sources:
    from readings import READINGS as passages
    return Sources(json.loads(POOL.read_text(encoding="utf-8")), json.loads(EXAMPLES.read_text(encoding="utf-8")), passages)


def _sentences(sources, live):
    """(where, sentence) for each sentence that the build shows; an example of a word that left is not one of them."""
    for slug, entry in sources.pool.items():
        for i, s in enumerate(entry["sentences"]):
            yield f"grammar:{slug}#{i}", s
    for slug, entry in sources.examples.items():
        if slug in live:
            for i, s in enumerate(entry["example_sentences"]):
                yield f"vocabulary:{slug}#{i}", s


def links(sources, live) -> list:
    out = [Link(where, slug, "") for where, s in _sentences(sources, live) for slug in s.get("vocabulary_slugs", [])]
    for p in sources.passages:
        texts = defaultdict(set)
        for span in p["word_spans"]:
            texts[span["vocabulary_slug"]].add(p["body"][span["start"]:span["end"]])
        out += [Link(f"passage:{p['slug']}", s, t) for s in sorted({*p["vocabulary_slugs"], *texts}) for t in sorted(texts.get(s) or {""})]
    return out


def _holds_suru(text, forms) -> bool:
    """勉強しません has 勉強する and no する of its own; 勉強をします has both."""
    spans = spans_lib.merge_spans(spans_lib.derive_spans(text, forms), spans_lib.build_stem_spans(text, forms))
    return any(s["vocabulary_slug"] == "suru" for s in spans)


def apply(sources, resolution, words):
    """Write the new slugs of the links into `sources`. An item in the draft keeps its dead links and gets its live ones."""
    live, waiting, remap = {w["slug"]: w for w in words}, {(d["id"], d["old_slug"]) for d in resolution.draft}, resolution.remap

    def new(where, slug):
        return [slug] if (where, slug) in waiting or slug not in remap else [remap[slug]] + ["suru"] * (slug in resolution.with_suru)

    for where, s in _sentences(sources, live):
        if "vocabulary_slugs" in s:
            slugs = list(dict.fromkeys(n for slug in s["vocabulary_slugs"] for n in new(where, slug)))
            forms = {n: live[n]["form"] for n in slugs if n in live}
            if "suru" in forms and any(f != "する" and f.endswith("する") for f in forms.values()) and not _holds_suru(s["japanese"], forms):
                slugs.remove("suru")
            s["vocabulary_slugs"] = slugs
    for p in sources.passages:
        where, spans = f"passage:{p['slug']}", []
        for span in p["word_spans"]:
            slug = new(where, span["vocabulary_slug"])[0]
            spans.append(span if slug == span["vocabulary_slug"] else span_for(live[slug], span, p["body"][span["start"]:span["end"]]))
        p["word_spans"] = [s for s in spans if s]
        p["vocabulary_slugs"] = sorted({n for s in p["vocabulary_slugs"] for n in new(where, s)})


def jlpt_reference(reference, words) -> dict:
    """N5 and N4 name the words of the new list; the kanji and grammar lists stay."""
    return {lv: {**kinds, "vocabulary": [w["slug"] for w in words if w["jlpt"] == int(lv[1])]} if "vocabulary" in kinds else kinds
            for lv, kinds in reference.items()}


def resolve_files(sources) -> Resolution:
    """Resolve the links of the source files and change `sources`."""
    words = load_words()
    replacements = json.loads((BUILD.parent / "replacements.json").read_text(encoding="utf-8"))["items"]
    merged = {k.split(":")[1]: v.split(":")[1] for k, v in replacements.items()}
    got = resolve(load_current(load_baseline()), words, merged, links(sources, {w["slug"] for w in words}))
    apply(sources, got, words)
    return got


def still_waiting(rows, sources) -> list:
    """The draft rows whose sentence or passage still links the word that left, each with its place of today. A rewritten
    sentence has other links, so the build must not leave it out because an old one stood at its place."""
    where, passages = defaultdict(set), {f"passage:{p['slug']}": {*p["vocabulary_slugs"], *(s["vocabulary_slug"] for s in p["word_spans"])} for p in sources.passages}
    for at, s in _sentences(sources, sources.examples):
        for slug in s.get("vocabulary_slugs", []):
            where[at.split("#")[0], slug].add(at)
    out = []
    for d in rows:
        if d["where"] == "passage":
            places = [d["id"]] * (d["old_slug"] in passages.get(d["id"], ()))
        else:
            places = sorted(where[d["id"].split("#")[0], d["old_slug"]])
        out += [{**d, "id": at} for at in places if {**d, "id": at} not in out]
    return out


@functools.lru_cache(maxsize=1)
def _draft_rows(_versions):
    return still_waiting(json.loads(DRAFT.read_text(encoding="utf-8"))["references"], load_sources())


def draft_rows() -> list:
    """The rows of the draft file that are still true."""
    return _draft_rows(tuple(p.stat().st_mtime_ns for p in (DRAFT, POOL, EXAMPLES, READINGS)))


def draft_ids() -> set:
    """The sentences and passages that wait for the content project."""
    return {d["id"] for d in draft_rows()}


def main():
    dump = lambda x, indent=2: json.dumps(x, ensure_ascii=False, indent=indent) + "\n"  # noqa: E731
    sources = load_sources()
    got = resolve_files(sources)
    POOL.write_text(dump(sources.pool), encoding="utf-8")
    EXAMPLES.write_text(dump(sources.examples), encoding="utf-8")
    head = READINGS.read_text(encoding="utf-8").split("READINGS = ")[0]
    READINGS.write_text(f"{head}READINGS = {dump(sources.passages, 4)}", encoding="utf-8")
    REFERENCE.write_text(dump(jlpt_reference(json.loads(REFERENCE.read_text(encoding="utf-8")), load_words())), encoding="utf-8")
    DRAFT.write_text(dump({"_about": "Sentences and passages with a link to a word that left. generate.py leaves them out. "
                                     "Written by wordlist/references.py.", "references": got.draft}), encoding="utf-8")
    waiting = {d["id"]: d["where"] for d in got.draft}
    print(f"{len(got.remap)} old slugs have a new word; {len(waiting)} items wait in the draft: "
          + ", ".join(f"{list(waiting.values()).count(k)} {k}" for k in ("grammar", "vocabulary", "passage")))


if __name__ == "__main__":
    main()

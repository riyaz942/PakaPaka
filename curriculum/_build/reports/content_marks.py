# curriculum/_build/reports/content_marks.py
# -*- coding: utf-8 -*-
"""Which content still fits the new word list, and what stops a release (spec 5.7 and 5.11, gate B).

    .venv/bin/python reports/content_marks.py             writes reports/content-marks.json and shows the counts
    .venv/bin/python reports/content_marks.py --release   the same, and exits 1 when one count is not zero

    .venv/bin/python reports/content_marks.py --release --db /tmp/curriculum.db     checks this compiled file, not the bundled one

An item gets the first mark that is true, and `reasons` names all of them: a new item keeps the mark `new`, and its content
is checked like all other content. A kept item with no content gets no mark.
"""
import argparse
import contextlib
import json
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import NamedTuple

BUILD = Path(__file__).resolve().parents[1]
CURRICULUM = BUILD.parent
sys.path[:0] = [p for p in (str(BUILD), str(BUILD / "import")) if p not in sys.path]

from generate_content import check_grammar_pool, grammar_detect, level_check, reviews  # noqa: E402
from generate_content.reading_seeds import SEEDS  # noqa: E402
from generate_content.spans import tokens_with_offsets  # noqa: E402
from generate_content.validate_mnemonics import (  # noqa: E402
    _meaning_words, _references, _tagged_spans, names_the_card, radical_tags_outside_parts, rejected_names, rejected_tags)
from generate_content.validate_examples import stored_problems  # noqa: E402
from generate_content.validate_readings import build_passage_spans  # noqa: E402
from levels import MAX_LEVEL, load_ladder  # noqa: E402
from wordlist import final_checks  # noqa: E402
from wordlist.beginner import starter_example_check  # noqa: E402
from wordlist.index import HAS_KANJI, kanji_of  # noqa: E402
from wordlist.references import draft_rows  # noqa: E402

OUT = BUILD / "reports/content-marks.json"
SEED = CURRICULUM.parent / "mobile/assets/curriculum-seed/curriculum.db"  # a release publishes this file
FOLDER = {"radical": "radicals", "kanji": "kanji", "vocabulary": "vocabulary", "grammar": "grammar"}
CONTENT = ("mnemonic_text", "meaning_mnemonic", "reading_mnemonic", "example_sentences")
#: In the order of importance.
MARKS = ("new", "regenerate-retired-link", "regenerate-parts", "regenerate-wrong-part", "regenerate-meaning", "regenerate-starter-example",
         "needs-counting-table", "regenerate-later-word", "regenerate-later-grammar", "regenerate-later-pointer")
STORY_MARKS = ("regenerate-parts", "regenerate-wrong-part", "regenerate-meaning")  # the story itself is wrong, not only an example
TEST_LEVELS = range(2, 21)  # each of these levels has test passages
ABOVE, UNDECLARED, UNUSED = "above level", "uses but does not declare", "declares but does not use"  # the problems of a passage
#: The same sound, and one word is in kana only. A pair needs a prompt group, and then a cue that the operator read (levels 1-3 have one of each).
DEFERRED_PAIRS = {"やめる / 辞める": ("v-yameru", "v-yameru-2"), "かく / 書く": ("v-kaku-3", "kaku"), "いる / 要る": ("iru-exist", "iru-need"),
                  "かえる / 帰る": ("v-kaeru-3", "kaeru-v"), "つく / 着く": ("v-tsuku-4", "v-tsuku-2")}
JAPANESE = re.compile(r"[぀-ヿ㐀-䶿一-鿿々ー]+")


class Data(NamedTuple):
    items: dict     # kind -> rows of items.json
    passages: list
    old: dict       # (kind, slug) -> form, meaning and deps in the released curriculum
    parts: dict     # kanji slug -> its radicals
    draft: list     # the rows of reference-draft.json
    counters: dict
    needs: dict     # word slug -> the kanji slugs that it requires
    manifest: dict  # beginner_manifest.json
    rejected: dict  # kanji -> the names that its card rejects


def _readings(item):
    return [a["answer_text"] for a in item["accepted_answers"] if a["answer_type"] == "reading"]


def _meanings(item):
    return {item["meaning"], *(a["answer_text"] for a in item.get("accepted_answers", []) if a.get("answer_type", "meaning") == "meaning")}


def _place(item):
    return item["level"], item["sort_order"]


def _stories(item):
    return [item.get(f) for f in ("mnemonic_text", "meaning_mnemonic", "reading_mnemonic")]


def _kanji_marks(item, old, data):
    parts, text = data.parts.get(item["slug"], []), item.get("meaning_mnemonic", "")
    before = [data.old["radical", d.split(":", 1)[1]] for d in old["deps"] if d.startswith("radical:")] if old else []
    named = _tagged_spans(text, "radical")
    if old and {p["primary_form"] for p in parts} != {p["form"] for p in before} and not all(
            any(_references(t, _meaning_words(_meanings(p))) for t in named) for p in parts):  # a new story names each part of today
        yield "regenerate-parts", f"{' '.join(p['form'] for p in before)} -> {' '.join(p['primary_form'] for p in parts)}"
    if wrong := radical_tags_outside_parts(text, {m for p in parts for m in _meanings(p)}):
        yield "regenerate-wrong-part", f"no part is called {', '.join(wrong)}"
    if bad := rejected_tags(_stories(item), item["primary_form"], data.rejected):
        yield "regenerate-meaning", f"the card rejects {', '.join(bad)}"


def _pointers(item, spellings):
    """The words that a reading mnemonic points at: 渡る in 渡す. One kanji of the word itself is a pointer only when
    no longer word is there: 私 in 私たち."""
    note = re.sub(r"<reading>.*?</reading>", "", item.get("reading_mnemonic", ""))
    found = {t for t in JAPANESE.findall(note) if t != item["primary_form"] and t in spellings and HAS_KANJI.search(t)}
    return {t for t in found if len(t) > 1} or found


def _word_marks(item, data, words, first, starters, spellings):
    examples = item.get("example_sentences", [])
    if item.get("starter_order"):
        bad = {e["japanese"]: r for e in examples if (r := starter_example_check(e["japanese"], item["starter_order"], starters)) != "ok"}
        if bad:
            yield "regenerate-starter-example", "; ".join(f"{ja} ({why})" for ja, why in bad.items())
    else:
        for i, e in enumerate(examples, 1):
            linked = any(words[s]["level"] > item["level"] for s in e.get("vocabulary_slugs", []) if s in words)  # _example_marks says it
            for kind, why in stored_problems(e, item):
                if kind == "grammar" or (kind == "word" and not linked):
                    yield f"regenerate-later-{kind}", f"example {i} {why}"
    if bad := rejected_tags(_stories(item), item["primary_form"], data.rejected):
        yield "regenerate-wrong-part", f"the card of the kanji rejects {', '.join(bad)}"
    for t in sorted(_pointers(item, spellings)):
        if t not in first:
            yield "regenerate-later-pointer", f"the reading note points to {t}, which left the list"
        elif _place(first[t]) > _place(item):
            yield "regenerate-later-pointer", f"the reading note points to {t} (level {first[t]['level']})"
    counter = data.counters.get(item["primary_form"])
    if counter and counter["citation"] in _readings(item):
        twins = [w for w in words.values() if w["primary_form"] == item["primary_form"] and counter["citation"] in _readings(w)]
        changed = [r["read"][0] for r in counter["readings"].values() if r["kind"] == "change"]
        if (len(twins) == 1 or "counter" in item["meaning"]) and any(r not in item.get("description", "") for r in changed):
            yield "needs-counting-table", f"the lesson does not show {' '.join(changed)}"


def _example_marks(item, words):
    for i, e in enumerate(item.get("example_sentences", []), 1):
        slugs = dict.fromkeys([*e.get("vocabulary_slugs", []), *(s["vocabulary_slug"] for s in e.get("word_spans", []))])
        late = [f"{words[s]['primary_form']} (level {words[s]['level']})" for s in slugs if s in words and words[s]["level"] > item["level"]]
        if late:
            yield "regenerate-later-word", f"example {i} uses {', '.join(late)}"


def _passage_marks(p, words, points):
    slugs = dict.fromkeys([*p["vocabulary_slugs"], *(s["vocabulary_slug"] for s in p["word_spans"])])
    if gone := [s for s in slugs if s not in words]:
        yield "regenerate-retired-link", f"links {', '.join(gone)}"
    late = [f"{x['primary_form']} (level {x['level']})" for x in [*(words[s] for s in slugs if s in words), *(points[g] for g in p["grammar_slugs"])]
            if x["level"] > p["level"]]
    if late:
        yield "regenerate-later-word", f"uses {', '.join(late)}"


def content_marks(data, wanted=lambda kind, item: True) -> dict:
    """{"<kind>:<slug>": {"mark", "reasons"}} of the wanted items; each reason starts with its mark."""
    words, points = ({i["slug"]: i for i in data.items[k]} for k in ("vocabulary", "grammar"))
    first = {}  # spelling -> its earliest word
    for w in sorted(words.values(), key=_place):
        first.setdefault(w["primary_form"], w)
    spellings = {*first, *(o["form"] for (kind, _), o in data.old.items() if kind == "vocabulary")}
    starters = [w["primary_form"] for w in sorted((w for w in words.values() if w.get("starter_order")), key=lambda w: w["starter_order"])]
    waiting = defaultdict(dict)
    for d in data.draft:
        waiting[d["id"].split("#")[0]][f"{d['text']} ({d['old_slug']}) left the list"] = True
    out = {}

    def put(key, found):
        found = [*(("regenerate-retired-link", why) for why in waiting.pop(key, ())), *found]
        found.sort(key=lambda x: MARKS.index(x[0]))
        out[key] = {"mark": found[0][0] if found else "keep", "reasons": [f"{m}: {why}" if why else m for m, why in found]}

    for kind, items in data.items.items():
        for i in filter(lambda i: wanted(kind, i), items):  # noqa: B023
            key, old = f"{kind}:{i['slug']}", data.old.get((kind, i["slug"]))
            if not old or kind == "grammar" or any(i.get(f) for f in CONTENT) or key in waiting:
                found = [*([] if old else [("new", "")]), *_example_marks(i, words)]
                if old and old["meaning"] != i["meaning"] and not names_the_card(_stories(i)[:2], i["meaning"], kind):
                    found.append(("regenerate-meaning", f"the card was \"{old['meaning']}\" and is now \"{i['meaning']}\""))
                if kind == "kanji":
                    found += _kanji_marks(i, old, data)
                elif kind == "vocabulary":
                    found += _word_marks(i, data, words, first, starters, spellings)
                put(key, found)
    for p in data.passages:
        put(f"passage:{p['slug']}", _passage_marks(p, words, points))
    for key in list(waiting):  # a passage that generate.py leaves out
        put(key, [])
    return out


def level_test_problems(p, words, points, names=()) -> list:
    """What a passage uses against its level and its declarations, in both directions. Each problem holds ABOVE, UNDECLARED
    or UNUSED. The declarations describe the body; the other texts must stay at the level. names: the people in it."""
    known = sorted((w for w in words if w["level"] <= p["level"]), key=_place)
    form = {w["slug"]: w["primary_form"] for w in words}
    taught = {g["slug"] for g in points if g["level"] <= p["level"]}
    index = level_check.build_allowed_index(known)
    extra = {*names, *level_check.pattern_words([g for g in points if g["slug"] in taught])}
    out, found = [], {}
    for name, text in [("text", p["body"]), *((f, p[f]) for f in ("title", "summary_ja") if p.get(f)),
                       *((f"question {i}", q["prompt"]) for i, q in enumerate(p["questions"], 1))]:
        if late := level_check.find_violations(text, index, extra):
            out.append(f"{name}: words {ABOVE} {p['level']}: {', '.join(late)}")
        at = defaultdict(set)
        for m in grammar_detect.detect(text, MAX_LEVEL)["matches"]:
            at[m["start"], m["end"]].add(m["slug"])
        for (a, b), slugs in at.items():
            if not slugs & taught:
                out.append(f"{name}: grammar {ABOVE} {p['level']}: {text[a:b]} ({'/'.join(sorted(slugs))})")
        if name == "text":
            found = at
    # a link counts only when its word is at that place; a word inside a grammar form (てください) belongs to the grammar
    links = [s for s in p["word_spans"] if p["body"][s["start"]:s["end"]] == s.get("surface_form", form.get(s["vocabulary_slug"]))]
    linked, points_used = {s["vocabulary_slug"] for s in links}, set().union(*found.values())
    by_form = {}
    for w in known:
        by_form.setdefault(w["primary_form"], w["slug"])
    endings = {t["start"] for t in tokens_with_offsets(p["body"]) if t["pos2"] == "助動詞語幹"}  # 楽しそう, not the word そう
    free = [form[s["vocabulary_slug"]] for s in build_passage_spans(p["body"], by_form)
            if s["start"] not in endings and not any(x["start"] < s["end"] and s["start"] < x["end"] for x in links) and not any(a <= s["start"] and s["end"] <= b for a, b in found)]
    words_missing = dict.fromkeys([*free, *(form.get(s, s) for s in sorted(linked - set(p["vocabulary_slugs"])))])
    points_missing = sorted({"/".join(sorted(slugs & taught)) for slugs in found.values() if slugs & taught and not slugs & set(p["grammar_slugs"])})
    out += [f"{UNDECLARED} {what}: {', '.join(xs)}" for what, xs in (("the words", words_missing), ("the grammar", points_missing)) if xs]
    out += [f"{UNUSED} {what}: {', '.join(xs)}" for what, xs in (("the words", sorted(set(p["vocabulary_slugs"]) - linked)),
                                                              ("the grammar", sorted(set(p["grammar_slugs"]) - points_used - set(grammar_detect.MANUAL_SLUGS)))) if xs]
    return out


def database_problems(items, path) -> list:
    """The levels where the compiled curriculum holds another number of items than items.json."""
    try:
        with contextlib.closing(sqlite3.connect(f"file:{path}?mode=ro", uri=True)) as db:
            compiled = {(kind, level): n for kind, level, n in db.execute("SELECT item_type, level, count(*) FROM items GROUP BY 1, 2")}
    except sqlite3.Error as e:
        return [f"{path} is not a compiled curriculum: {e}"]
    now = Counter((kind, i["level"]) for kind, rows in items.items() for i in rows)
    return [f"{kind} level {level}: {now[kind, level]} in items.json, {compiled.get((kind, level), 0)} in {path.name}"
            for kind, level in sorted({*now, *compiled}) if now[kind, level] != compiled.get((kind, level), 0)]


def content_gate(data, marks) -> dict:
    """name of the check -> what fails. The checks that read only the generated files."""
    words = {w["slug"]: w for w in data.items["vocabulary"]}
    old_words = {slug: o for (kind, slug), o in data.old.items() if kind == "vocabulary"}
    marked = lambda mark: [f"{key}: {r.split(': ', 1)[1]}" for key, m in marks.items() for r in m["reasons"] if r.startswith(mark)]  # noqa: E731
    points = {g["slug"]: g["level"] for g in data.items["grammar"]}
    names = {s["slug"]: s.get("extra_allowed", []) for s in SEEDS}
    problems = [(p, level_test_problems(p, data.items["vocabulary"], data.items["grammar"], names.get(p["slug"], ()))) for p in data.passages]
    passages = lambda kind: [f"{p['slug']} (level {p['level']}): {x}" for p, found in problems for x in found if kind in x]  # noqa: E731
    beginner = final_checks.generated_items(data.items["vocabulary"], data.items["kanji"], data.needs)
    return {
        "content that uses a later word": marked("regenerate-later-word"),
        "word examples with grammar above their level": marked("regenerate-later-grammar"),
        "content that links a word that left": marked("regenerate-retired-link"),
        "reading notes that point to a later word": marked("regenerate-later-pointer"),
        "starter examples with other words": marked("regenerate-starter-example"),
        "counters with no counting table": marked("needs-counting-table"),
        "grammar sentences of levels 1-20 above their level": [x for x in marked("regenerate-later-word") if x.startswith("grammar:") and points[x.split(":")[1]] <= 20],
        "passages below one of their words or points": [x for x in marked("regenerate-later-word") if x.startswith("passage:")],
        "kept words that gain a kanji": [f"{o['form']} -> {words[s]['primary_form']}" for s, o in old_words.items()
                                        if s in words and set(kanji_of(words[s]["primary_form"])) - set(kanji_of(o["form"]))],
        "reviewed stories that no longer fit their card": [
            f"{kind}:{i['slug']}: {r.split(': ', 1)[1]}" for kind, items in data.items.items() for i in items if i.get("_meta", {}).get("review_status") == "reviewed"
            for r in marks.get(f"{kind}:{i['slug']}", {"reasons": []})["reasons"] if r.startswith(STORY_MARKS)],
        "deferred pairs with no prompt group": [pair for pair, slugs in DEFERRED_PAIRS.items()
                                                if None in (groups := {words.get(s, {}).get("prompt_group") for s in slugs}) or len(groups) > 1],
        "references that wait in the draft": [f"{d['id']}: {d['text']}" for d in data.draft],
        "passages with words or grammar above their level": passages(ABOVE),
        "passages that use words or grammar that they do not declare": passages(UNDECLARED),
        "passages that declare words or grammar that they do not use": passages(UNUSED),
        "levels with no test passage": [f"level {n}" for n in TEST_LEVELS if n not in {p["level"] for p in data.passages}],
        "beginner items that differ from the reviewed words": final_checks.manifest_drift(data.manifest, beginner),
    }


def _reviewer(cue) -> str:
    """Who read this cue as it is now: "operator", "AI review" or "nobody". Only the operator is a human reader."""
    reviewed = cue.get("reviewed", {})
    return reviewed["by"] if (reviewed.get("text"), reviewed.get("readings")) == (cue["text"], cue["readings"]) else "nobody"


def _without_cue(got, cues):
    from wordlist.same_spelling import needs_cue
    return [s for g in got.groups if needs_cue(g, got.items) for s in g.words if s not in cues]


def decision_gate(exceptions, missing, manifest, cues) -> dict:
    """What the operator must still decide."""
    unread = [f"{c['text']} ({slug})" for slug, c in cues.items() if _reviewer(c) != "operator"]
    return {
        "JLPT words with no exception": list(missing),
        "JLPT exceptions without a decision": [name for kind in ("words", "rows") for name, x in exceptions[kind].items() if x["decision"] == "pending"],
        "beginner words that nobody approved": final_checks.approval_problems(manifest, "release"),
        "review cues that no human read": unread,
    }


def list_gate(got, tagger, ladder, items, cues) -> dict:
    """The checks that need a fresh build of the word list."""
    from ladder import load_kanji
    kanji_level = {k["form"]: ladder["kanji"][k["slug"]]["level"] for k in load_kanji()[0]}
    counts = [Counter(e["level"] for e in rows) for rows in (ladder["vocabulary"].values(), items["vocabulary"], [ladder["vocabulary"][w["slug"]] for w in got.words])]
    return {
        "beginner sentences, cues and word order": final_checks.problems(got, tagger, ladder, kanji_level),
        "spellings with an open decision": [g.spelling for g in got.groups if g.placement == "open"],
        "words that need a review cue": [f"{got.items.name(s)} ({s})" for s in _without_cue(got, cues)],
        "levels with different word counts": [f"level {n}" for n in range(1, MAX_LEVEL + 1) if len({c[n] for c in counts}) > 1],
    }


def retired_parts(data) -> dict:
    """The words that leave are in word-list-report.json."""
    now = {(kind, i["slug"]) for kind, items in data.items.items() for i in items}
    return {"id": "retired-parts", "title": "Radicals and kanji that leave", "cols": ["Kind", "Form", "Meaning", "Level today"],
            "rows": [[kind, o["form"], o["meaning"], o["level"]] for (kind, slug), o in data.old.items() if kind in ("radical", "kanji") and (kind, slug) not in now]}


def review_tables(got, tagger, ladder, cues) -> list:
    """The checks of the beginner layer and the cues, one row each, for the Studio page."""
    from wordlist.beginner import NEGATIVE_CASES, SentenceReader, check_sentences, run_negative_cases
    from wordlist.cues import check_cue
    level, grammar = ({s: e["level"] for s, e in ladder[kind].items()} for kind in ("vocabulary", "grammar"))
    reader = SentenceReader(got.items, tagger, got.jlpt_words, got.layer.names, level)
    wrong = run_negative_cases(got.layer, reader, level, grammar)
    out = [
        ("beginner-sentences", "Beginner sentences", ["Objective", "Level", "Sentence", "Result", "Words above the level", "Grammar above the level", "To check"],
         [[s.objective, s.level, s.ja, "FAIL" if s.words_above or s.grammar_above else "pass", s.words_above, s.grammar_above, s.to_check]
          for s in check_sentences(got.layer, reader, level, grammar)]),
        ("negative-cases", "Tests of the sentence check", ["Change", "Sentence", "The sentence must", "Result"],
         [[c["case"], c["ja"], "pass" if c.get("passes") else "fail", next((w for w in wrong if w.startswith(c["case"] + ": ")), "ok")] for c in NEGATIVE_CASES]),
        ("cues", "Review cues", ["Word", "Card", "Level", "Cue", "Check", "Reviewed by"],
         [[got.items.name(s), got.card(s), level[s], c["text"], "; ".join(check_cue(c, s, got, tagger, level, grammar)) or "ok", _reviewer(c)]
          for s, c in cues.items()]),
        ("cues-missing", "Words that still need a cue", ["Word", "Card", "Level", "Id"],
         [[got.items.name(s), got.card(s), level[s], s] for s in sorted(_without_cue(got, cues), key=level.get)]),
    ]
    return [{"id": i, "title": t, "cols": c, "rows": r} for i, t, c, r in out]


def finish(gate, release) -> int:
    for name, found in gate.items():
        print(f"  {len(found):5}  {name}" + (f": {'; '.join(found[:3])}"[:240] if found else ""))
    failed = [name for name, found in gate.items() if found]
    if release and failed:
        print(f"release stopped: {len(failed)} of {len(gate)} checks fail", file=sys.stderr)
    return int(release and bool(failed))


def _live(items):
    """The items with the text of the content files. items.json is older while a lane has not run generate.py yet."""
    stories, examples, pool = {k: reviews.entries(lane) for k, lane in (("radical", "radical"), ("kanji", "kanji"), ("vocabulary", "vocab"))}, reviews.entries("examples"), reviews.entries("pool")
    fields = ("mnemonic_text", "meaning_mnemonic", "reading_mnemonic", "description")
    out = {kind: [{**{k: v for k, v in i.items() if k not in fields or not entry}, **{k: entry[k] for k in fields if entry.get(k)}}
                  for i in items[kind] for entry in [by_slug.get(i["slug"], {})]] for kind, by_slug in stories.items()}
    for i in out["vocabulary"]:
        i.pop("example_sentences", None)
        if sentences := examples.get(i["slug"], {}).get("example_sentences"):
            i["example_sentences"] = sentences
    out["grammar"] = [{**i, "example_sentences": pool[i["slug"]]["sentences"]} if i["slug"] in pool else i for i in items["grammar"]]
    return out


def load_data() -> Data:
    read = lambda path: json.loads(path.read_text(encoding="utf-8"))  # noqa: E731
    from wordlist.baseline import load_baseline
    items = {kind: read(CURRICULUM / folder / "items.json")["items"] for kind, folder in FOLDER.items()}
    radicals, parts, needs = {r["slug"]: r for r in items["radical"]}, defaultdict(list), defaultdict(list)
    for e in read(CURRICULUM / "dependencies/graph.json")["edges"]:
        if (e["from_type"], e["to_type"], e["relationship_type"]) == ("radical", "kanji", "builds_on"):
            parts[e["to_slug"]].append(radicals[e["from_slug"]])
        elif (e["from_type"], e["to_type"], e["relationship_type"]) == ("kanji", "vocabulary", "requires"):
            needs[e["to_slug"]].append(e["from_slug"])
    return Data(_live(items), read(CURRICULUM / "readings/items.json")["passages"], {(i["kind"], i["slug"]): i for i in load_baseline().items}, parts,
                draft_rows(), read(BUILD / "counters.json"), needs, final_checks.load_manifest(), rejected_names())


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--release", action="store_true", help="exit 1 when one check is not zero")
    ap.add_argument("--db", type=Path, default=SEED, help="the compiled curriculum to compare; default: the file that a release publishes. With another file, content-marks.json stays as it is")
    args = ap.parse_args(argv)
    from wordlist.build import build, load_sources
    from wordlist.cues import load_cues
    data, cues = load_data(), load_cues()
    marks = content_marks(data)
    src = load_sources(BUILD / "data")
    got = build(src)
    read = lambda name: json.loads((BUILD / name).read_text(encoding="utf-8"))  # noqa: E731
    ladder = load_ladder()
    gate = {**content_gate(data, marks), **decision_gate(read("jlpt_exceptions.json"), got.missing, data.manifest, cues),
            **list_gate(got, src.tagger, ladder, data.items, cues), "levels with other counts in the compiled curriculum": database_problems(data.items, args.db),
            "grammar points whose sentences fail the pool check": [f"{slug}: {errors[0]}" for slug, errors in check_grammar_pool.check_level().items() if errors]}
    if args.db == SEED:  # the report in git is about the file that a release publishes
        OUT.write_text(json.dumps({"_about": "Written by reports/content_marks.py. Do not edit.", "marks": marks,
                                   "gate": [{"check": name, "count": len(found), "examples": found[:20]} for name, found in gate.items()],
                                   "tables": [*review_tables(got, src.tagger, ladder, cues), retired_parts(data)]},
                                  ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for kind in (*FOLDER, "passage"):
        print(f"{kind}: " + ", ".join(f"{m} {n}" for m, n in Counter(m["mark"] for k, m in marks.items() if k.startswith(kind + ":")).most_common()))
    return finish(gate, args.release)


if __name__ == "__main__":
    sys.exit(main())

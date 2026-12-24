# curriculum/_build/wordlist/report.py
# -*- coding: utf-8 -*-
"""The tables of the word list build, for the Studio page and for review."""
from collections import Counter

from wordlist.current_words import KATA2HIRA
from wordlist.index import HAS_KANJI, kanji_of

CREDITED = ("verified", "equivalent")
WHY = {"pending": "a list word teaches it after its card changes", "sense-not-on-card": "the card lacks this sense",
       "weak-match": "a person must compare the card and the row", "needs-review": "a person must compare the card and the row",
       "not-in-list": "the list has no place for it"}


def jlpt_exceptions(status, jlpt_words, lost, items, in_list, found) -> list:
    """The N5-N2 words and rows that no card teaches. Each one needs a decision of the operator (jlpt_exceptions.json)."""
    out, kana = [], {r["reading"].translate(KATA2HIRA) for r in in_list.values()}
    for seq in sorted((s for s, lv in jlpt_words.items() if lv >= 2 and status[s] not in CREDITED), key=lambda s: -jlpt_words[s]):
        key, st = items.key(seq), status[seq]
        outside = "".join(k for k in items.kanji(key) if k not in items.kanji_set)
        row = next(m for m in found.by_entry[seq] if m.level == jlpt_words[seq])
        out.append({"kind": "word", "name": items.name(key), "list": f"N{jlpt_words[seq]}", "meaning": row.meaning,
                    "why": f"kanji outside the set: {outside}" if st == "not-in-list" and outside else WHY[st],
                    "card": in_list[key]["meaning"] if key in in_list else "",
                    "usage_cue": bool(outside) and items.reading(key).translate(KATA2HIRA) in kana})
    for u in lost:
        if u.level >= 2:
            out.append({"kind": "row", "name": f"{u.expression}({u.reading})", "list": f"N{u.level}", "meaning": u.meaning,
                        "why": "no dictionary match" if u.status == "unmatched" else u.reason, "card": "", "usage_cue": False})
    return out


def taught_by(name, rows) -> list:
    """The list words that show the reading of a removed word inside a longer word: 体重 for 体 たい."""
    form, reading = name[:-1].split("(")
    return [f"{r['form']}({r['reading']})" for r in sorted(rows, key=lambda r: r["place"]) if form in r["form"] and r["form"] != form and reading in r["reading"]]


def untaught_readings(removed, rows) -> list:
    return [name for name, why in removed.items() if "compound reading" in why and not taught_by(name, rows)]


def tables(word_list, src, dec, rules, status) -> dict:
    rows, items = word_list.words, word_list.items
    in_list = {r["slug"]: r for r in rows}
    name = lambda w: f"{w.form}({w.reading})"  # noqa: E731
    percent = lambda a, b: f"{a * 1000 // b / 10}%"  # noqa: E731  never rounded up to a target
    statuses = Counter((lv, status[s]) for s, lv in word_list.jlpt_words.items())
    merged = {k.split(":", 1)[1]: v.split(":", 1)[1] for k, v in word_list.replacements["items"].items()}
    count_rows = []
    for r in rows:
        c = rules.count(r["slug"])
        if c:
            count_rows.append([f"{r['form']}({r['reading']})", r["meaning"], c.kind, c.why])
    left = [w for w in word_list.today.values() if w.slug in items.matches and (c := rules.count(w.slug if w.slug in items.apart else items.key(items.matches[w.slug]))) and not c.keep]
    count_rows += [[name(w), w.meaning, "regular", "leaves: predictable from the number words and the counter"] for w in left]
    out = [
        ("jlpt-cov", "JLPT words that a card teaches", ["List", "Taught", "Words and rows", "Share", "In the list", "Card lacks the sense", "Not in the list"],
         [[f"N{lv}", c, n, percent(c, n), raw, sum(statuses[lv, st] for st in ("pending", "sense-not-on-card", "weak-match", "needs-review")), statuses[lv, "not-in-list"]]
          for lv, (c, n, raw) in word_list.credit.items()]),
        ("jlpt-exc", "N5-N2 words and rows that no card teaches", ["Kind", "List", "Word", "Meaning", "Why", "Card now", "Same kana as another word", "Proposal", "Decision"],
         [[x["kind"], x["list"], x["name"], x["meaning"], x["why"], x["card"], "yes" if x["usage_cue"] else "",
           *(dec.exceptions[f"{x['kind']}s"].get(x["name"], {}).get(field, "missing") for field in ("proposal", "decision"))] for x in word_list.exceptions]),
        ("merges", "Two of today's words that become one", ["Retiring word", "Meaning", "Kept word", "Card"],
         [[name(word_list.today[a]), word_list.today[a].meaning, name(word_list.today[b]), in_list[b]["meaning"]] for a, b in merged.items()]),
        ("retired", "Today's words that leave", ["Word", "Meaning", "Level today", "Why"],
         [[name(w), w.meaning, w.level, _why_retired(w, word_list, rules)] for w in word_list.today.values() if w.slug not in in_list and w.slug not in merged]),
        ("non-joyo", "Kanji that are not Jōyō kanji", ["Kanji", "Words"],
         [[k, " ".join(r["form"] for r in rows if k in r["form"])] for k in sorted({k for r in rows for k in kanji_of(r["form"])} - src.joyo)]),
        ("count-words", "Numbers with a counter", ["Word", "Meaning", "Reading", "Result"], count_rows),
        ("editorial", "Words that the operator removed", ["Word", "Why", "List words that show the reading"],
         [[n, why, " ".join(taught_by(n, rows)[:5])] for n, why in dec.overrides["remove"].items()]),
        ("same-spelling", "Words with one spelling", ["Spelling", "Word", "Card", "Accepted answers", "Order", "Placement", "Shared answers"],
         [[g.spelling, in_list[k]["reading"], in_list[k]["meaning"], "; ".join(in_list[k]["accepted"]), i, g.placement, " ".join(g.shared)]
          for g in sorted(word_list.groups, key=lambda g: g.placement != "open") for i, k in enumerate(g.words, 1)]),
    ]
    return {"tables": [{"id": i, "title": t, "cols": c, "rows": r} for i, t, c, r in out]}


N1_DECISION = {"C": "counts", "R": "would count", "P": "pending", "X": "would not count any more", "E": "does not count"}


def n1_tables(n1) -> list:
    """The evidence of the N1 count (n1_review.recount). The proposals never select words."""
    rows = [[u["expression"], u["reading"], u["meaning"], u["entry"], u["card"], u["sense_gloss"], u["card_evidence"] or u["entry_status"],
             "a person" if r["basis"] == "manual" else "rule: one dictionary sense", N1_DECISION[r["verdict"]], r["why"]] for r in n1["rows"] for u in r["requirements"]]
    out = [
        ("n1-counts", "N1 rows that a card teaches: the count that selects words, and the proposals", ["Count", "N1 rows", "Over the target", "Use"],
         [["Target: 80% of the rows", n1["target"], 0, ""], ["Baseline", n1["baseline"], n1["baseline"] - n1["target"], "selects the words"],
          ["Proposal: all decisions", n1["r10"], n1["r10"] - n1["target"], "for the operator; selects no word"],
          ["Proposal: without the decisions on hold", n1["r11"], n1["r11"] - n1["target"], "for the operator; selects no word"]]),
        ("n1-review", "The reviewed N1 evidence", ["Word", "Reading", "JLPT meaning", "Dictionary entry", "Card", "Dictionary sense", "Evidence", "Decided by", "Decision", "Why"], rows),
    ]
    return [{"id": i, "title": t, "cols": c, "rows": r} for i, t, c, r in out]


def _why_retired(word, word_list, rules):
    items = word_list.items
    if word.slug not in items.matches:
        return "no dictionary entry"
    key = items.key(items.matches[word.slug])
    return rules.left_out(key) or ("a grammar point teaches it" if not rules.is_word(items.matches[word.slug]) and not HAS_KANJI.search(word.form)
                                   else "a kanji outside the set" if any(k not in word_list.kanji_set for k in items.kanji(key)) else "not used enough")

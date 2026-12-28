# -*- coding: utf-8 -*-
"""What is still to write, for every lane, from the content files of now.

    .venv/bin/python -m generate_content.worklist --levels 1-3                     every lane: counts, and each open item with its reason
    .venv/bin/python -m generate_content.worklist --levels 1 --lane kanji          one lane
    .venv/bin/python -m generate_content.worklist --levels 1 --lane kanji --select 5   the next 5 slugs, for Step 1 of a runbook
    .venv/bin/python -m generate_content.worklist --levels 1-3 --check [--human]   exits 1 while an item is open or a text has no review;
                                                                                   --human also asks for the operator's own reading

An item is open when it has no text, when its text does not fit the card, the parts or the level of now, when the operator
flagged it, or when the independent review found an error. A text is done as soon as the content file holds a text that
fits: a run that stopped before generate.py, or one that wrote only some items, is counted correctly. The lanes and
scripts/run-content-lane.sh select from this list.
"""
import argparse
import sys
from pathlib import Path

BUILD = Path(__file__).resolve().parents[1]
sys.path[:0] = [p for p in (str(BUILD), str(BUILD / "import")) if p not in sys.path]

import generate  # noqa: E402
from generate_content import check_grammar_pool, context, reviews  # noqa: E402
from generate_content.validate_examples import split_set  # noqa: E402
from generate_content.validate_mnemonics import grammar_example_violations, redundant_identity_error  # noqa: E402
from reports import content_marks as cm  # noqa: E402

#: lane -> the kind of its items. "note" is hand work on a word: a counting table, or a reading note that points to a later word.
KIND = {"radical": "radical", "kanji": "kanji", "grammar": "grammar", "pool": "grammar", "vocab": "vocabulary", "examples": "vocabulary",
        "note": "vocabulary", "lesson": "grammar", "passage": "passage"}
POOL_MARKS = ("regenerate-later-word", "regenerate-retired-link")
NOTE_MARKS = ("needs-counting-table", "regenerate-later-pointer")
_cache = {}


def _once(name, make):
    """The item files are the same during one run; the content files are read each time."""
    versions = context.version("radicals", "kanji", "vocabulary", "grammar", "readings")
    if _cache.get(name, (None,))[0] != versions:
        _cache[name] = versions, make()
    return _cache[name][1]


def marks_data():
    return cm.load_data()


def _items(kind):
    folder = {"passage": "readings"}.get(kind) or cm.FOLDER[kind]
    return _once(kind, lambda: {i["slug"]: i for i in sorted(context.load_items(folder), key=lambda i: (i["level"], i["sort_order"]))})


def item(lane, slug):
    return _items(KIND[lane])[slug]


def level_of(lane, slug):
    return item(lane, slug)["level"]


def _marked(marks, key, wanted):
    return [r for r in marks.get(key, {"reasons": []})["reasons"] if r.startswith(tuple(wanted))]


def _live_point(slug, entry, errors_now):
    """The pool errors of a point. items.json is older after a run that did not reach generate.py: then build the point again."""
    shipped = [(e["japanese"], e["english"]) for e in item("pool", slug).get("example_sentences", [])]
    waiting = generate.draft_ids()
    if shipped == [(s["japanese"], s["english"]) for i, s in enumerate(entry.get("sentences", [])) if f"grammar:{slug}#{i}" not in waiting]:
        return errors_now()
    return check_grammar_pool.check_point(generate.build_grammar_point(slug, entry))


def open_items(lane, levels) -> dict:
    """slug -> why it is open, in ladder order."""
    kind, levels = KIND[lane], set(levels)
    todo = {slug: i for slug, i in _items(kind).items() if i["level"] in levels}
    entries = reviews.entries(lane) if lane in reviews.LANES else {}
    data = None if lane in ("grammar", "examples", "lesson") or not todo else marks_data()
    marks = cm.content_marks(data, lambda k, i: k == kind and i["slug"] in todo) if data else {}
    starters = [i["primary_form"] for i in sorted((i for i in _items("vocabulary").values() if i.get("starter_order")), key=lambda i: i["starter_order"])]
    out = {}
    for slug, i in todo.items():
        entry, why = entries.get(slug, {}), []
        found = reviews.errors(lane, slug, entry) if lane in reviews.LANES else []
        flagged = lane in reviews.LANES and reviews.stated(lane, entry) == "flagged_for_rewrite"
        if lane in reviews.STORY_FIELD:
            if lane == "grammar" and i.get("read_once"):
                continue
            if not entry.get(reviews.STORY_FIELD[lane]):
                why = ["no story"]
            elif lane == "grammar":
                why = [f"a word above the level: {v}" for v in grammar_example_violations(slug, entry["mnemonic_text"])]
            else:
                why = _marked(marks, f"{kind}:{slug}", cm.STORY_MARKS)
                # An interrupted run can leave a draft written with the old prompt.
                # Preserve existing reviews. Only repair drafts still awaiting review.
                if (lane == "vocab" and reviews.stated(lane, entry) == "draft"
                        and (problem := redundant_identity_error(entry["meaning_mnemonic"]))
                        and not reviews.ai_read(lane, slug, entry) and not reviews.human_read(lane, slug, entry)):
                    why.append(problem)
        elif lane == "examples":
            if not entry.get("example_sentences"):
                why = ["no examples"]
            else:
                why, found = [f"{s['japanese']}: {reason}" for s, reason in split_set(i, entry, found, starters)[1]], []
                flagged = False  # split_set says it for each sentence
        elif lane == "pool":
            if i.get("read_once"):
                continue
            why = ([f"the pool check: {e}" for e in _live_point(slug, entry, lambda: check_grammar_pool.check_point(i))[:1]] if entry else ["no sentences"])  # noqa: B023
            why += _marked(marks, f"grammar:{slug}", POOL_MARKS)
        elif lane == "lesson":
            why = [] if entry else ["no lesson"]
        elif lane == "note":
            why = _marked(marks, f"vocabulary:{slug}", NOTE_MARKS)
        else:
            why = _marked(marks, f"passage:{slug}", cm.MARKS) + cm.level_test_problems(
                i, data.items["vocabulary"], data.items["grammar"], next((s.get("extra_allowed", []) for s in cm.SEEDS if s["slug"] == slug), ()))
        why += ["flagged: the text must be written again"] * flagged + [f"review {f['code']}: {f['quote']} -> {f['fix']}" for f in found]
        if why:
            out[slug] = why
    return out


def open_slugs(lane, levels) -> list:
    return list(open_items(lane, levels))


def unread(lane, levels, human=False) -> list:
    """The texts that nobody reviewed (not an AI and not a human), or with human=True the texts that the operator did not read."""
    entries, levels = reviews.entries(lane), set(levels)
    read = lambda slug, e: reviews.human_read(lane, slug, e) or (not human and reviews.ai_read(lane, slug, e))  # noqa: E731
    return [slug for slug, i in _items(KIND[lane]).items() if i["level"] in levels and (e := entries.get(slug)) and reviews.content(lane, e) and not read(slug, e)]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--levels", type=context.parse_levels, required=True, help="one level (6) or a range (1-20)")
    ap.add_argument("--lane", choices=list(KIND), help="default: every lane")
    ap.add_argument("--check", action="store_true", help="exit 1 while an item is open or a text has no review")
    ap.add_argument("--human", action="store_true", help="with --check: also while the operator did not read a text")
    ap.add_argument("--select", type=int, metavar="N", help="print only the next N open slugs of the lane, with commas")
    ap.add_argument("--quiet", action="store_true", help="only the counts")
    args = ap.parse_args(argv)
    if args.select:
        if not args.lane:
            ap.error("--select needs --lane")
        found = open_slugs(args.lane, args.levels)
        print(f"{min(args.select, len(found))} slug(s) selected of {len(found)} open:\n{','.join(found[:args.select])}")
        return 0
    left = 0
    for lane in [args.lane] if args.lane else KIND:
        found = open_items(lane, args.levels)
        all_items = [i for i in _items(KIND[lane]).values() if i["level"] in args.levels]
        reviewed = lane in reviews.LANES
        no_review, no_human = (unread(lane, args.levels, h) if reviewed else [] for h in (False, True))
        missing = sum(why[0].startswith("no ") for why in found.values())
        print(f"{lane}: {len(all_items)} items, {len(found)} open ({missing} with no text)"
              + (f"; {len(no_review)} texts with no review, {len(no_human)} that the operator did not read" if reviewed else ""))
        if not args.quiet:
            for slug, why in found.items():
                i = item(lane, slug)
                print(f"  {i['level']:2} {i.get('primary_form') or i['title']} ({slug}): {'; '.join(why)}")
        left += len(found) + len(no_review) + (len(no_human) if args.human else 0)
    return int(args.check and left > 0)


if __name__ == "__main__":
    sys.exit(main())

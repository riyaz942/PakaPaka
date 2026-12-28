# -*- coding: utf-8 -*-
"""The independent review: a session that did not write a text reads it against the rubric (prompts/content-review.md).

    .venv/bin/python -m generate_content.content_review webprompts --levels 1 [--lane kanji] [--limit 20]
    .venv/bin/python -m generate_content.content_review ingest --file <reply> --model <the model of this session>
    .venv/bin/python -m generate_content.content_review selftest                     writes the calibration prompt
    .venv/bin/python -m generate_content.content_review selftest --file <reply>      scores the reply

It reads each text that has no valid review, of an AI or of the operator, and that is not open in worklist.py (an open
text is written again first). The result goes into review_records.json as an "ai" record, never as a "human" one. An
error opens the item: the lane gets the quote and the correction in its next prompt, and the new text needs a new review.
"""
import argparse
import json
import re
import sys
from pathlib import Path

BUILD = Path(__file__).resolve().parents[1]
sys.path[:0] = [p for p in (str(BUILD), str(BUILD / "import")) if p not in sys.path]

from generate_content import context, reviews, worklist  # noqa: E402
from generate_content.naturalness_check import ReplyError, extract_json_block  # noqa: E402

HERE = Path(__file__).resolve().parent
WEB_DIR = HERE / "web" / "review"
CODES = set("NESMRLC")
#: What the learner sees next to the text, besides the form, the level and the meaning.
CARD_FIELDS = ("readings", "word_type", "structure", "description", "vocabulary_slugs")
MIN_FOUND, MAX_FALSE = 9, 1


def waiting(levels, lane=None) -> list:
    """[(lane, slug)] that nobody read, in ladder order, without the open items: their text will change."""
    out = []
    for one in [lane] if lane else reviews.LANES:
        still_open = worklist.open_items(one, levels)
        out += [(one, slug) for slug in worklist.unread(one, levels) if slug not in still_open]
    return out


def _parts(lane, slug):
    """The names and stories that a kanji or word story borrows."""
    lower = {"kanji": "radical", "vocab": "kanji"}.get(lane)
    if not lower:
        return []
    data, stories = worklist.marks_data(), reviews.entries(lower)
    slugs = [p["slug"] for p in data.parts.get(slug, [])] if lane == "kanji" else data.needs.get(slug, [])
    return [{"form": i["primary_form"], "meaning": i["meaning"], "story": stories.get(i["slug"], {}).get(reviews.STORY_FIELD[lower], "")}
            for i in (worklist.item(lower, s) for s in slugs)]


def review_item(lane, slug) -> dict:
    item = worklist.item(lane, slug)
    card = {k: item[k] for k in ("primary_form", "title", "meaning", *CARD_FIELDS) if item.get(k) and not (lane == "passage" and k in CARD_FIELDS)}
    card["accepted_answers"] = [a["answer_text"] for a in item.get("accepted_answers", [])]
    if parts := _parts(lane, slug):
        card["parts"] = parts
    return {"id": f"{lane}:{slug}", "level": item["level"], "card": {k: v for k, v in card.items() if v},
            "text": reviews._text_only(reviews.content(lane, reviews.entries(lane)[slug]))}


def build_prompt(items) -> str:
    shown = [json.dumps({k: i[k] for k in ("id", "level", "card", "text")}, ensure_ascii=False, indent=1) for i in items]
    text = (HERE / "prompts/content-review.md").read_text(encoding="utf-8")
    return text.replace("{{COUNT}}", str(len(items))).replace("{{ITEMS}}", "\n\n".join(f"```json\n{s}\n```" for s in shown))


def write_prompt(levels, lane, limit):
    """The next prompt, with the fingerprints of its texts beside it; None when no text waits."""
    items = [review_item(*key) for key in waiting(levels, lane)[:limit]]
    if not items:
        return None
    WEB_DIR.mkdir(parents=True, exist_ok=True)
    path = WEB_DIR / f"{lane or 'all'}-{levels[0]:02}.prompt.md"
    path.write_text(build_prompt(items), encoding="utf-8")
    _texts_path(path).write_text(json.dumps({i["id"]: reviews.fingerprint(i["text"]) for i in items}), encoding="utf-8")
    return path


def _texts_path(path):
    return path.with_name(re.sub(r"\.(prompt|reply)\.md$", ".texts.json", path.name))


def read_reply(text, items) -> dict:
    """id -> errors. A reply with one defect is refused as a whole: a text that the reviewer left out has no review."""
    rows = extract_json_block(text)
    rows = rows.get("items") if isinstance(rows, dict) else None
    if not isinstance(rows, list) or not all(isinstance(r, dict) and isinstance(r.get("errors"), list) for r in rows):
        raise ReplyError('the reply must be {"items": [{"id", "errors": [...]}, ...]}')
    ids, wanted = [r.get("id") for r in rows], {i["id"]: i for i in items}
    if sorted(map(str, ids)) != sorted(wanted):
        raise ReplyError(f"one row for each text: missing {sorted(set(wanted) - set(ids))}, not in the prompt {sorted(map(str, set(ids) - set(wanted)))}, "
                         f"twice {sorted({str(i) for i in ids if ids.count(i) > 1})}")
    problems = []
    for row in rows:
        said = [reviews.plain(s) for s in reviews.strings(wanted[row["id"]]["text"])]
        for e in row["errors"]:
            if not isinstance(e, dict) or e.get("code") not in CODES or not all(isinstance(e.get(k), str) and e[k].strip() for k in ("quote", "fix")):
                problems.append(f"{row['id']}: an error needs a code of {''.join(sorted(CODES))}, a quote and a fix: {e}")
            elif not any(reviews.plain(e["quote"]) in s for s in said):
                problems.append(f"{row['id']}: the quote is not in the text: {e['quote']}")
    if problems:
        raise ReplyError("\n".join(problems))
    return {r["id"]: [{k: e[k].strip() for k in ("code", "quote", "fix")} for e in r["errors"]] for r in rows}


def ingest(reply, model) -> dict:
    texts = json.loads(_texts_path(reply).read_text(encoding="utf-8"))
    items = [review_item(*key.split(":", 1)) for key in texts]
    if changed := [i["id"] for i in items if reviews.fingerprint(i["text"]) != texts[i["id"]]]:
        raise ReplyError(f"the text changed after the prompt; run webprompts again: {', '.join(changed)}")
    found = read_reply(reply.read_text(encoding="utf-8"), items)
    keys = {key: key.split(":", 1) for key in found}
    now = {lane: reviews.entries(lane) for lane, _ in keys.values()}
    reviews.record_ai([(lane, slug, now[lane][slug], found[key]) for key, (lane, slug) in keys.items()], model)
    for path in (reply, _texts_path(reply), reply.with_name(reply.name.replace(".reply.md", ".prompt.md"))):
        path.unlink(missing_ok=True)
    return found


def review_batch(action, folder, level, lane, limit, model=None):
    """Keep reviews out of the curriculum until the session exits successfully."""
    selection = waiting([level], lane)[:limit]
    if not 1 <= limit <= 20 or len(selection) != limit:
        raise ReplyError("review selection changed or outside 1–20 items")
    items = [review_item(*key) for key in selection]
    brief = build_prompt(items)
    if action == "prepare":
        folder.mkdir(parents=True, exist_ok=False)
        (folder / "brief.md").write_text(brief, encoding="utf-8")
        return
    if (folder / "brief.md").read_text(encoding="utf-8") != brief:
        raise ReplyError("review selection or text changed")
    reply = (folder / "review.reply.md").read_text(encoding="utf-8")
    findings = read_reply(reply, items)
    checked = folder / "checked.json"
    if action == "check":
        checked.write_text(json.dumps(findings, ensure_ascii=False), encoding="utf-8")
    elif action == "apply":
        if not model or json.loads(checked.read_text(encoding="utf-8")) != findings:
            raise ReplyError("missing model or review changed after check")
        entries = reviews.entries(lane)
        reviews.record_ai([(lane, slug, entries[slug], findings[f"{lane}:{slug}"]) for _, slug in selection], model)
    else:
        raise ReplyError("unknown review action")
    print(f"PASS {len(items)} reviews, {sum(bool(errors) for errors in findings.values())} flagged")


def calibration_items() -> list:
    """20 texts; `planted` is the wrong part, or null. They are in no curriculum file."""
    return json.loads((HERE / "review_calibration.json").read_text(encoding="utf-8"))["items"]


def score(items, found):
    """(planted errors that the reviewer missed, correct texts that it reported)."""
    hit = lambda i: any(e["quote"] in i["planted"] or i["planted"] in e["quote"] for e in found[i["id"]])  # noqa: E731
    return [i["id"] for i in items if i["planted"] and not hit(i)], [i["id"] for i in items if not i["planted"] and found[i["id"]]]


def selftest(reply) -> int:
    items = calibration_items()
    if not reply:
        WEB_DIR.mkdir(parents=True, exist_ok=True)
        path = WEB_DIR / "calibration.prompt.md"
        path.write_text(build_prompt(items), encoding="utf-8")
        print(path)
        return 0
    found = read_reply(reply.read_text(encoding="utf-8"), items)
    missed, alarms = score(items, found)
    planted = sum(bool(i["planted"]) for i in items)
    good = planted - len(missed) >= MIN_FOUND and len(alarms) <= MAX_FALSE
    print(f"{planted - len(missed)} of {planted} errors found (at least {MIN_FOUND}); {len(alarms)} false alarms (at most {MAX_FALSE}): {'PASS' if good else 'FAIL'}")
    for key in missed:
        print(f"  missed {key}: {next(i['planted'] for i in items if i['id'] == key)}")
    for key in alarms:
        print(f"  false alarm {key}: {found[key]}")
    return int(not good)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("webprompts", help="write the prompt for the next texts with no review")
    p.add_argument("--levels", type=context.parse_levels, required=True)
    p.add_argument("--lane", choices=reviews.LANES, help="default: every lane")
    p.add_argument("--limit", type=int, default=20)
    p = sub.add_parser("ingest", help="check a reply and record it")
    p.add_argument("--file", type=Path, required=True)
    p.add_argument("--model", required=True, help="the model that read the texts")
    p = sub.add_parser("selftest", help="calibrate the reviewer with 10 planted errors")
    p.add_argument("--file", type=Path)
    p = sub.add_parser("batch", help="prepare, check or publish an independent vocabulary review")
    p.add_argument("action", choices=("prepare", "check", "apply"))
    p.add_argument("--dir", type=Path, required=True)
    p.add_argument("--level", type=int, required=True)
    p.add_argument("--lane", choices=("examples", "vocab"), required=True)
    p.add_argument("--limit", type=int, required=True)
    p.add_argument("--model")
    args = ap.parse_args(argv)
    try:
        if args.cmd == "batch":
            review_batch(args.action, args.dir, args.level, args.lane, args.limit, args.model)
            return 0
        if args.cmd == "selftest":
            return selftest(args.file)
        if args.cmd == "webprompts":
            path = write_prompt(args.levels, args.lane, args.limit)
            print(f"{path}\nreply: {path.name.replace('.prompt.md', '.reply.md')} in the same folder" if path else "0 texts wait for a review")
            return 0
        found = ingest(args.file, args.model)
    except ReplyError as error:
        print(f"REFUSED, nothing was recorded:\n{error}")
        return 1
    print(f"{len(found)} texts reviewed, {sum(map(bool, found.values()))} with an error:")
    for key, errors in found.items():
        for e in errors:
            print(f"  {key} {e['code']}: {e['quote']} -> {e['fix']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

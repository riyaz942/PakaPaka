# -*- coding: utf-8 -*-
"""Who read which text, and is it still that text?

review_records.json holds one line for each text: {"<lane>:<slug>": {"ai": {...}, "human": {...}}}. Each record has the
fingerprint of the text that was read. It counts only while the text has the same fingerprint, so a change through any
path (a lane, Studio, an editor, a script) ends the review, and no path has to know about reviews.

- "human" is the operator. Only Studio writes it (web/server/curriculum/reviewRecords.ts). No Python code does.
- "ai" is the independent review of `content_review`. Its `errors` stay until the text changes.

`_meta.review_status` in the content files stays the label that Studio sets. `status` says what counts: "reviewed" only with
a human record of the text of now. generate.py ships that one.
"""
import datetime
import functools
import hashlib
import json
import re
from pathlib import Path

BUILD = Path(__file__).resolve().parents[1]
CURRICULUM = BUILD.parent
RECORDS = BUILD / "review_records.json"
ABOUT = "Who read which text. A record counts while `text` is the fingerprint of the text of now. Written by Studio (human) and generate_content/content_review.py (ai)."

#: The content files of the lanes. A passage is read from readings/items.json, and a lesson from its own file.
FILES = {"radical": "radicals/mnemonics.json", "kanji": "kanji/mnemonics.json", "vocab": "vocabulary/mnemonics.json", "grammar": "grammar/mnemonics.json",
         "examples": "vocabulary/examples.json", "pool": "grammar/pool.json"}
LANES = (*FILES, "lesson", "passage")
STORY_FIELD = {"radical": "mnemonic_text", "kanji": "meaning_mnemonic", "vocab": "meaning_mnemonic", "grammar": "mnemonic_text"}
PASSAGE_FIELDS = ("title", "body", "english_translation", "summary_ja", "summary_en")
NOT_TEXT = {"_meta", "vocabulary_slugs"}


def _text_only(x):
    if isinstance(x, dict):
        return {k: _text_only(v) for k, v in x.items() if k not in NOT_TEXT}
    return [_text_only(v) for v in x] if isinstance(x, list) else x


def content(lane, entry):
    """What a learner reads of this entry, or None when it has no text."""
    if not entry:
        return None
    if lane == "examples":
        return entry.get("example_sentences") or None
    if lane == "pool":
        return {k: entry.get(k, []) for k in ("accepted_meanings", "sentences")} if entry.get("sentences") else None
    if lane == "lesson":
        return {k: entry[k] for k in ("body", "caution_notes")}
    if lane == "passage":
        return {**{k: entry.get(k, "") for k in PASSAGE_FIELDS}, "questions": [{k: q[k] for k in ("prompt", "accepted_answers")} for q in entry["questions"]]}
    return _text_only(entry) if entry.get(STORY_FIELD[lane]) else None


def fingerprint(text) -> str:
    """Studio computes the same one (reviewRecords.ts)."""
    return hashlib.sha256(json.dumps(_text_only(text), ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()[:16]


def lesson_entry(meta, body) -> dict:
    return {"body": body.strip(), "caution_notes": meta.get("caution_notes", []), "_meta": {"review_status": meta.get("review_status")}}


def entries(lane) -> dict:
    """slug -> the entry of this lane, as the content file has it now."""
    if lane == "lesson":
        from generate_content import frontmatter
        parsed = {p.stem: frontmatter.parse(p.read_text(encoding="utf-8")) for p in sorted((CURRICULUM / "grammar/lessons").glob("*.md"))}
        return {slug: lesson_entry(meta, body) for slug, (meta, body) in parsed.items()}
    if lane == "passage":
        return {p["slug"]: p for p in json.loads((CURRICULUM / "readings/items.json").read_text(encoding="utf-8"))["passages"]}
    return json.loads((CURRICULUM / FILES[lane]).read_text(encoding="utf-8"))


@functools.lru_cache(maxsize=1)
def _load(_path, _version):
    return {k: v for k, v in json.loads(RECORDS.read_text(encoding="utf-8")).items() if k != "_about"}


def load() -> dict:
    """The records; do not change them. A new repository has none."""
    return _load(RECORDS, RECORDS.stat().st_mtime_ns) if RECORDS.exists() else {}


def write(records):
    line = lambda k, v: f"  {json.dumps(k, ensure_ascii=False)}: {json.dumps(v, ensure_ascii=False, separators=(',', ':'))}"  # noqa: E731
    RECORDS.write_text("{\n" + ",\n".join([line("_about", ABOUT), *(line(k, records[k]) for k in sorted(records))]) + "\n}\n", encoding="utf-8")


def _valid(lane, slug, entry, who):
    record, text = load().get(f"{lane}:{slug}", {}).get(who), content(lane, entry)
    return record if record and text is not None and record["text"] == fingerprint(text) else None


def human_read(lane, slug, entry) -> bool:
    return bool(_valid(lane, slug, entry, "human"))


def ai_read(lane, slug, entry) -> bool:
    return bool(_valid(lane, slug, entry, "ai"))


def errors(lane, slug, entry) -> list:
    """What the AI review found in the text of now: [{"code", "quote", "fix"}]. The operator's own reading outranks it."""
    return [] if human_read(lane, slug, entry) else (_valid(lane, slug, entry, "ai") or {}).get("errors", [])


def stated(lane, entry):
    """The label in the content file."""
    return (entry.get("_meta") or {}).get("review_status")


def strings(x):
    """Every string of a text."""
    if isinstance(x, str):
        yield x
    elif isinstance(x, (dict, list)):
        for v in x.values() if isinstance(x, dict) else x:
            yield from strings(v)


def plain(text) -> str:
    """A reviewer quotes without the tags, and not always with the same spaces."""
    return re.sub(r"<[^>]+>|\s", "", text)


def unrepaired(lane, slug, stored, draft) -> list:
    """Why `draft` is no repair of the stored text that the operator flagged or that has an error of the review. Each lane
    refuses such a draft: a new entry has a new label, so the flag and the error would go while the text stays."""
    now, new = content(lane, stored), content(lane, draft)
    if now is None or new is None:
        return []
    out = ["the operator flagged this text, and the reply is the same text"] * (stated(lane, stored) == "flagged_for_rewrite" and fingerprint(now) == fingerprint(new))
    kept = set(strings(_text_only(new)))
    for f in errors(lane, slug, stored):
        said = {s for s in strings(_text_only(now)) if plain(f["quote"]) in plain(s)}
        if said and said <= kept:
            out.append(f"the review found this error, and the reply still has it: {f['code']}: {f['quote']} -> {f['fix']}")
    return out


def status(lane, slug, entry):
    """The review status that counts for the text of now."""
    label = stated(lane, entry)
    if label == "reviewed":
        return "reviewed" if human_read(lane, slug, entry) else "flagged_for_rewrite" if errors(lane, slug, entry) else "draft"
    return "flagged_for_rewrite" if label and errors(lane, slug, entry) else label


def record_ai(rows, model):
    """rows: [(lane, slug, entry, errors)] of one review. The operator's record stays."""
    records, on = dict(load()), datetime.date.today().isoformat()
    for lane, slug, entry, found in rows:
        record = {"by": model, "on": on, "text": fingerprint(content(lane, entry))}
        records[f"{lane}:{slug}"] = {**records.get(f"{lane}:{slug}", {}), "ai": {**record, "errors": found} if found else record}
    write(records)

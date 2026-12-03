#!/usr/bin/env python3
"""Mark one field of one content item for regeneration, and read the marks back.

A mark is a field name in the sidecar entry's `_meta.regenerate` list. It says
"redo this one field", where `review_status` says "this whole item is draft or
reviewed". Each generation lane selects on the mark for the field it writes, so
one lane never redoes another lane's work.

    python3 curriculum/_build/regenerate.py mark  radicals visual_mnemonic_url ichi can
    python3 curriculum/_build/regenerate.py clear radicals visual_mnemonic_url ichi can
    python3 curriculum/_build/regenerate.py list  radicals visual_mnemonic_url

The mark lives in the sidecar the lane already reads, and is the source of
truth. generate.py drops it when it builds the level files, so a lane that
selects on a mark reads the sidecar, not `items.json`. A lane clears the mark
when it installs the new content. Grammar lessons keep their metadata in lesson
frontmatter, not a sidecar, so they are not covered yet.
"""
import json
import os
import sys

CURRICULUM_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

# (kind, field) -> sidecar file under curriculum/. The field is the name the lane
# writes: the sidecar key, or for radical art the item's `visual_mnemonic_url`.
SIDECARS = {
    ("radicals", "mnemonic_text"): "radicals/mnemonics.json",
    ("radicals", "visual_mnemonic_url"): "radicals/mnemonics.json",
    ("kanji", "meaning_mnemonic"): "kanji/mnemonics.json",
    ("kanji", "reading_mnemonic"): "kanji/mnemonics.json",
    ("vocabulary", "meaning_mnemonic"): "vocabulary/mnemonics.json",
    ("vocabulary", "reading_mnemonic"): "vocabulary/mnemonics.json",
    ("vocabulary", "example_sentences"): "vocabulary/examples.json",
    ("grammar", "mnemonic_text"): "grammar/mnemonics.json",
}


def _path(kind, field, root):
    if (kind, field) not in SIDECARS:
        known = ", ".join(f"{k} {f}" for k, f in SIDECARS)
        raise SystemExit(f"unknown kind/field '{kind} {field}'. Known: {known}")
    return os.path.join(root, SIDECARS[(kind, field)])


def _load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _save(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def marked(kind, field, root=CURRICULUM_DIR):
    """Slugs whose sidecar entry marks `field` for regeneration."""
    data = _load(_path(kind, field, root))
    return sorted(s for s, e in data.items() if field in e.get("_meta", {}).get("regenerate", []))


def _edit(kind, field, slugs, add, root):
    path = _path(kind, field, root)
    data = _load(path)
    missing = [s for s in slugs if s not in data]
    if missing:
        raise SystemExit(f"not in {SIDECARS[(kind, field)]}: {', '.join(missing)}")
    for slug in slugs:
        meta = data[slug].setdefault("_meta", {})
        tags = set(meta.get("regenerate", []))
        tags = tags | {field} if add else tags - {field}
        if tags:
            meta["regenerate"] = sorted(tags)
        else:
            meta.pop("regenerate", None)
    _save(path, data)


def mark(kind, field, slugs, root=CURRICULUM_DIR):
    _edit(kind, field, slugs, True, root)


def clear(kind, field, slugs, root=CURRICULUM_DIR):
    _edit(kind, field, slugs, False, root)


if __name__ == "__main__":
    if len(sys.argv) < 4 or sys.argv[1] not in ("mark", "clear", "list"):
        raise SystemExit(__doc__)
    action, kind, field, slugs = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
    if action == "list":
        print("\n".join(marked(kind, field)))
    else:
        {"mark": mark, "clear": clear}[action](kind, field, slugs)
        print(f"{action}: {len(slugs)} {kind} slug(s) for {field}")

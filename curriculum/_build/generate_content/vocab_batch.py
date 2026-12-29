"""Prepare a vocabulary session and check all its replies without changing the curriculum.

Only the runner calls apply, after Claude exits successfully. It checks the whole
selection again and publishes just those slugs through the existing draft writers.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path

from generate_content import generate_examples as examples
from generate_content import generate_mnemonics as stories
from generate_content import reviews, worklist
from wordlist import references as word_references

LANES = {"examples": examples, "vocab": stories}
MAX_TRIES = 4  # initial reply, two repairs and a final attempt, per slug


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key {key!r}")
        result[key] = value
    return result


def read(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique)


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def hold_file(level):
    # Only the opted-in compact generator sees holds. Reviews, the normal
    # worklist and release checks must still see the unfinished card.
    directory = os.environ.get("PAKA_GRAMMAR_HOLDS")
    return Path(directory) / f"level-{level}.json" if directory else None


def held_example(level):
    path = hold_file(level)
    if path and path.exists():
        return read(path)["slug"]


def pending(lane, level):
    held = held_example(level) if lane == "examples" else None
    return [s for s in worklist.open_slugs(lane, [level]) if s != held]


def selected(lane, level, limit):
    if limit < 1:
        raise ValueError("the batch must have at least one item")
    slugs = pending(lane, level)[:limit]
    if not slugs:
        raise ValueError("no open items in this lane")
    if lane == "vocab":
        stories.require_ready_parts("vocab", slugs)
    return slugs


def references(contexts, values, folder):
    """Share two numbered lists. Reject any range that differs from its single-word prompt."""
    for filename, fields, formatter in (
        ("vocabulary.md", ("allowed", "later"), examples.grammar_context.format_vocab_list),
        ("grammar.md", ("earlier_grammar", "recent_grammar", "later_grammar"), examples.ec.format_grammar_list),
    ):
        keys = {"allowed": "ALLOWED_VOCAB", "later": "LATER_VOCAB"}
        rows = [i for f in fields for i in contexts[-1][f]]
        lines = [formatter([i]) for i in rows]
        for ctx, card in zip(contexts, values):
            pos = 0
            for field in fields:
                key = "{{" + keys.get(field, field.upper()) + "}}"
                end = pos + len(ctx[field])
                if end > pos:
                    if "\n".join(lines[pos:end]) != card[key]:
                        raise ValueError(f"{ctx['slug']} has a different {field} list")
                    card[key] = f"{filename} rows {pos + 1}-{end}"
                pos = end
        (folder / filename).write_text("".join(f"{i} {line}\n" for i, line in enumerate(lines, 1)), encoding="utf-8")


def prepare(folder, lane, level, limit):
    slugs = selected(lane, level, limit)
    folder.mkdir(parents=True, exist_ok=False)
    gen = LANES[lane]
    contexts = [gen._context_for("vocab", s) for s in slugs]
    rules = gen._read_prompt(gen.PROMPT_FILES["vocab"])
    if lane == "examples":
        cards = [examples.prompt_values(ctx) for ctx in contexts]
        references(contexts, cards, folder)
        rules = rules.replace(examples.WEB_TOOL_LINE, "Write a JSON object with")
        shape = examples.WEB_SKELETON
    else:
        cards = [stories.prompt_values("vocab", ctx) for ctx in contexts]
        rules = rules.replace(stories.WEB_TOOL_LINE["vocab"], "Write a JSON object with the following fields.")
        shape = stories.WEB_SKELETON["vocab"]
    out = [gen._read_prompt("persona.md"), rules, "## JSON shape for one card", shape, "# Cards in teaching order"]
    for slug, values in zip(slugs, cards):
        out.append(f"## {slug}\n" + "\n".join(f"{key} = {value}" for key, value in values.items() if value))
    if lane == "examples":
        out += ["# Grammar reference", (folder / "grammar.md").read_text(encoding="utf-8")]
    write(folder / "selection.json", dict(lane=lane, level=level, limit=limit, slugs=slugs))
    (folder / "brief.md").write_text("\n\n".join(out) + "\n", encoding="utf-8")


def validate(lane, slug, reply, stored):
    """Return the complete draft and the same errors as a fresh web ingest."""
    if not isinstance(reply, dict):
        return None, ["expected an object"]
    if lane == "vocab":
        if set(reply) - {"meaning_mnemonic", "reading_mnemonic", "description"} or not all(
                isinstance(v, str) and v.strip() for v in reply.values()):
            return None, ["use only the requested mnemonic fields with nonempty text"]
        return reply, stories.entry_errors("vocab", slug, reply, stories.mc.vocab_context(slug))

    sentences = reply.get("example_sentences")
    if set(reply) != {"example_sentences"} or not isinstance(sentences, list):
        return None, ["expected only an example_sentences array"]
    for row in sentences:
        if (not isinstance(row, dict) or set(row) != {"japanese", "english", "vocabulary_slugs"}
                or not isinstance(row["japanese"], str) or not isinstance(row["english"], str)
                or not isinstance(row["vocabulary_slugs"], list) or slug not in row["vocabulary_slugs"]
                or not all(isinstance(s, str) for s in row["vocabulary_slugs"])):
            return None, ["each example needs japanese, english and vocabulary_slugs including this word"]
    ctx = examples.with_stored(examples.ec.vocab_context(slug, include_anchors=False), stored,
                               reviews.errors(lane, slug, stored))
    count = examples._new_count(ctx)
    if count.isdigit() and len(sentences) != int(count):
        return None, [f"expected {count} new sentences, received {len(sentences)}"]
    draft = examples.merge_kept(ctx, reply)
    if len(draft["example_sentences"]) != len(sentences) + len(ctx["kept"]):
        return None, ["a new sentence repeats a kept sentence"]
    return draft, examples.entry_errors("vocab", slug, draft, ctx)


def _clear_resolved_examples(passed):
    """Retire a draft reference only when this batch removed its last dead link."""
    report = read(word_references.DRAFT)
    links = {f"vocabulary:{slug}": {link for s in draft["example_sentences"] for link in s.get("vocabulary_slugs", [])}
             for slug, draft in passed.items()}
    remaining = []
    for row in report["references"]:
        card = row["id"].split("#")[0]
        if card not in links or row["old_slug"] in links[card]:
            remaining.append(row)
    if remaining != report["references"]:
        write(word_references.DRAFT, {**report, "references": remaining})


def attempt(reply, errors):
    # Include every link. Review fingerprints intentionally ignore vocabulary_slugs.
    fingerprint = hashlib.sha256(json.dumps(reply, sort_keys=True).encode()).hexdigest()
    return {"text": fingerprint, "errors": errors}


def check(folder, *, publish_as=None, expected=None):
    job = read(folder / "selection.json")
    lane, level, limit, slugs = (job[k] for k in ("lane", "level", "limit", "slugs"))
    if publish_as is not None:
        if expected != (lane, level, limit) or not publish_as.strip() or selected(lane, level, limit) != slugs:
            raise ValueError("batch selection changed, prepare again")
    replies = read(folder / "replies.json")
    if not isinstance(replies, dict) or set(replies) != set(slugs):
        raise ValueError("provide exactly the selected keys: " + ", ".join(slugs))
    log = folder / "checks.json"
    history = read(log) if log.exists() else {}
    entries = reviews.entries(lane)
    passed, failed = {}, {}
    for slug in slugs:
        draft, errors = validate(lane, slug, replies[slug], entries.get(slug, {}))
        tries = history.setdefault(slug, [])
        result = attempt(replies[slug], errors)
        if not tries or tries[-1] != result:
            if publish_as is not None:
                raise ValueError(f"{slug} changed since check")
            if len(tries) >= MAX_TRIES:
                raise ValueError(f"{slug} exhausted its {MAX_TRIES} attempts")
            tries.append(result)
        if errors:
            failed[slug] = errors
        else:
            passed[slug] = draft
    if publish_as is None:
        write(log, history)
    if failed:
        for slug, errors in failed.items():
            print(f"{slug} (attempt {len(history[slug])}/{MAX_TRIES}): " + "\n  ".join(errors))
        raise ValueError(f"{len(failed)} items need repair. Keep the {len(passed)} passing replies.")
    if publish_as is not None:
        gen = LANES[lane]
        version = stories.PROMPT_VERSION["vocab"] if lane == "vocab" else examples.PROMPT_VERSION
        for slug, draft in passed.items():
            record = gen._load_draft(level, "vocab", slug)
            record.update(tool_input=draft, generator_model=publish_as, prompt_version=version, status="draft")
            for past in history[slug]:
                record["attempts"].append({"attempt": len(record["attempts"]) + 1, "errors": past["errors"]})
            gen._save_draft(record)
        gen.write_sidecar("vocab", [level], only_slugs=slugs)
        if lane == "examples":
            _clear_resolved_examples(passed)
    print(f"PASS {len(slugs)} {lane} items, {sum(len(t) - 1 for t in history.values())} repairs")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "check", "apply"))
    parser.add_argument("--dir", type=Path, required=True)
    parser.add_argument("--lane", choices=LANES)
    parser.add_argument("--level", type=int)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--model")
    a = parser.parse_args()
    spec = (a.lane, a.level, a.limit)
    if a.action != "check" and None in spec:
        parser.error("prepare and apply require --lane, --level and --limit")
    try:
        if a.action == "prepare":
            prepare(a.dir, *spec)
        elif a.action == "check":
            check(a.dir)
        elif not a.model:
            parser.error("apply requires --model")
        else:
            check(a.dir, publish_as=a.model, expected=spec)
    except (OSError, ValueError) as error:
        raise SystemExit(str(error))


if __name__ == "__main__":
    main()

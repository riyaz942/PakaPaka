# curriculum/_build/wordlist/baseline.py
# -*- coding: utf-8 -*-
"""The pinned copy of the curriculum that learners had before the word-list restructure.

Every comparison with "today's curriculum" (old ids, levels, readings, dependencies, passages, merges) reads
baseline/s2-baseline.json, never the working files, because the new build overwrites those (spec §5.6).

    .venv/bin/python -m wordlist.baseline --commit <sha>
"""
import argparse
import json
import subprocess
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

PATH = Path(__file__).resolve().parents[1] / "baseline/s2-baseline.json"
REPO_ROOT = Path(__file__).resolve().parents[3]
KINDS = {"grammar": "grammar", "kanji": "kanji", "radical": "radicals", "vocabulary": "vocabulary"}  # kind -> folder


@dataclass
class Baseline:
    source_commit: str
    items: list
    passages: list
    links: list
    jlpt_reference: dict


def _git(repo_root, *args):
    return subprocess.run(["git", *args], cwd=repo_root, check=True, capture_output=True, text=True, encoding="utf-8").stdout


def reading_of(item):
    return next((a["answer_text"] for a in item.get("accepted_answers", []) if a["answer_type"] == "reading"), item["primary_form"])


def _links(where, text, slugs, spans):
    """One row per linked word and spelling; the text is empty when the sentence marks no place for the word."""
    texts = defaultdict(set)
    for span in spans:
        texts[span["vocabulary_slug"]].add(text[span["start"]:span["end"]])
    return [{"where": where, "slug": slug, "text": t} for slug in {*slugs, *texts} for t in texts.get(slug) or {""}]


def capture(commit, repo_root):
    """Today's curriculum as it is in `commit`. It never reads the working tree."""
    def read(name):
        return json.loads(_git(repo_root, "show", f"{commit}:curriculum/{name}"))

    registry = read("id-registry.json")
    deps = defaultdict(list)
    for e in read("dependencies/graph.json")["edges"]:
        if e["relationship_type"] in ("builds_on", "requires"):
            deps[f"{e['to_type']}:{e['to_slug']}"].append(f"{e['from_type']}:{e['from_slug']}")
    items, links = [], []
    for kind, folder in KINDS.items():
        for x in read(f"{folder}/items.json")["items"]:
            key = f"{kind}:{x['slug']}"
            answers = [a["answer_text"] for a in x.get("accepted_answers", []) if a["answer_type"] == "meaning" and a["answer_text"] != x["meaning"]]
            items.append({"id": registry["items"]["ids"][key], "slug": x["slug"], "kind": kind, "level": x["level"],
                          "sort_order": x["sort_order"], "form": x["primary_form"], "reading": reading_of(x),
                          "meaning": x["meaning"], **({"accepted": answers} if kind == "vocabulary" else {}), "deps": sorted(deps[key])})
            for i, e in enumerate(x.get("example_sentences", [])):
                links += _links(f"{key}#{i}", e["japanese"], e["vocabulary_slugs"], e.get("word_spans", []))
    passages = []
    for p in read("readings/items.json")["passages"]:
        questions = registry["passage_questions"]["ids"]
        passages.append({"id": registry["passages"]["ids"][f"passage:{p['slug']}"], "slug": p["slug"], "level": p["level"],
                         "question_ids": [questions[f"{p['slug']}#{i}"] for i in range(len(p["questions"]))],
                         "vocabulary_slugs": sorted(p["vocabulary_slugs"])})
        links += _links(f"passage:{p['slug']}", p["body"], p["vocabulary_slugs"], p["word_spans"])
    return {"source_commit": _git(repo_root, "rev-parse", f"{commit}^{{commit}}").strip(),
            "items": sorted(items, key=lambda i: (i["kind"], i["slug"])),
            "passages": sorted(passages, key=lambda p: p["slug"]),
            "links": sorted(links, key=lambda k: (k["where"], k["slug"], k["text"])),
            "jlpt_reference": read("_build/jlpt_reference.json")}


def dumps(data):
    """JSON with one row per line, so git shows a change as a small diff."""
    line = lambda x: json.dumps(x, ensure_ascii=False)  # noqa: E731
    parts = [f"{line(k)}: [\n{(',' + chr(10)).join(map(line, v))}\n]" if isinstance(v, list) else f"{line(k)}: {line(v)}"
             for k, v in data.items()]
    return "{\n" + ",\n".join(parts) + "\n}\n"


def load_baseline(path=PATH):
    return Baseline(**json.loads(Path(path).read_text(encoding="utf-8")))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--commit", required=True)
    ap.add_argument("--replace", action="store_true", help="overwrite a baseline of another commit")
    ap.add_argument("--out", type=Path, default=PATH)
    ap.add_argument("--repo", type=Path, default=REPO_ROOT)
    args = ap.parse_args(argv)
    data = capture(args.commit, args.repo)
    if args.out.exists() and not args.replace and (old := load_baseline(args.out).source_commit) != data["source_commit"]:
        print(f"{args.out} is the baseline of {old}. Use --replace to overwrite it.", file=sys.stderr)
        return 1
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(dumps(data), encoding="utf-8")
    print(f"{args.out}: {len(data['items'])} items, {len(data['passages'])} passages, {len(data['links'])} links")
    return 0


if __name__ == "__main__":
    sys.exit(main())

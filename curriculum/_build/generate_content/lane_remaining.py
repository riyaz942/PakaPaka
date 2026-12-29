"""How many items a single-session lane still has to do at one level.

Prints one integer. `scripts/run-content-lane.sh` skips a level when it is 0.
Each count is the same selection as Step 1 of the lane's prompt in
docs/workflows/<workflow>-single-session-workflow-automation-prompt.md;
change both together.

    .venv/bin/python -m generate_content.lane_remaining --workflow <name> --level N [--type T]
"""
import argparse
import json
import os
import sys

BUILD_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BUILD_DIR)

from generate_content.context import level_dir  # noqa: E402


def _draft_names(path):
    if not os.path.isdir(path):
        return set()
    return {n[:-5] for n in os.listdir(path) if n.endswith(".json")} - {"requests-preview"}


def mnemonics(level, kind):
    from generate_content import worklist
    return len(worklist.open_slugs(kind, [level]))


def grammar_pool(level, _kind):
    from generate_content import worklist
    return len(worklist.open_slugs("pool", [level]))


def build_answers(level, _kind):
    import generate
    from generate_content import build_answers as ba
    return len(ba.select_slugs([level], None, generate.load_pool_sidecar()))


def reading_passages(level, _kind):
    from generate_content import reading_seeds
    drafts_dir = os.path.join(BUILD_DIR, "generate_content/drafts/readings", level_dir(level))
    done = set()
    for slug in _draft_names(drafts_dir):
        with open(os.path.join(drafts_dir, slug + ".json"), encoding="utf-8") as f:
            if json.load(f).get("status") == "draft":
                done.add(slug)
    try:
        slugs = reading_seeds.all_slugs(level)
    except KeyError as error:
        raise SystemExit(error.args[0])
    return len([s for s in slugs if s not in done])


def example_sentences(level, _kind):
    if os.environ.get("PAKA_GRAMMAR_HOLDS"):
        from generate_content import vocab_batch
        return len(vocab_batch.pending("examples", level))
    from generate_content import worklist
    return len(worklist.open_slugs("examples", [level]))


def content_review(level, lane):
    from generate_content import content_review as cr
    return len(cr.waiting([level], lane))


COUNTERS = {
    "radical-kanji-vocab-mnemonic": mnemonics,
    "grammar-pool": grammar_pool,
    "build-answers": build_answers,
    "reading-passages": reading_passages,
    "example-sentences": example_sentences,
    "content-review": content_review,
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workflow", required=True, choices=sorted(COUNTERS))
    parser.add_argument("--level", required=True, type=int)
    parser.add_argument("--type", help="radical | kanji | vocab | grammar (mnemonic lane); one lane of reviews.LANES (content-review, default all)")
    args = parser.parse_args()
    if args.workflow == "radical-kanji-vocab-mnemonic" and not args.type:
        raise SystemExit("--type is required for radical-kanji-vocab-mnemonic")
    print(COUNTERS[args.workflow](args.level, args.type))


if __name__ == "__main__":
    main()

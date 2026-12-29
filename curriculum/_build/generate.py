# -*- coding: utf-8 -*-
"""Generate curriculum JSON files from the authored datasets.

Writes one file per item type, every item with its ladder `level` (1..60):
  curriculum/radicals/items.json
  curriculum/kanji/items.json
  curriculum/vocabulary/items.json
  curriculum/grammar/items.json
  curriculum/readings/items.json   ({"passages": [...]})

The level and the in-level order come from `_build/ladder.json` (ladder.py,
levels.py); `sort_order` is global inside a file: by level, then the ladder's
sort_order. A dataset item the ladder does not name, or a ladder slug no
dataset holds, is a build error: re-run ladder.py.

The words a learner knows at a level are the words at or below it: their
readings override the tokenizer, and a passage links every one it contains.

A failing grammar pool exits 1.

Cross-references (grammar vocabulary_slugs, example vocabulary_slugs,
dependency edges) are validated against every item slug; unresolved references
abort generation with a clear error. A reference to an item at a later level is
not an error here: reports/ladder_report.py counts it.
"""

import argparse
import json
import os
import re
import sys

BUILD_DIR = os.path.dirname(os.path.abspath(__file__))
CURRICULUM_DIR = os.path.dirname(BUILD_DIR)

sys.path.insert(0, BUILD_DIR)

import furigana as furigana_lib  # noqa: E402
from generate_content import check_grammar_pool as pool_check  # noqa: E402
from generate_content.answer_units import answer_units  # noqa: E402
from generate_content import frontmatter as frontmatter_lib  # noqa: E402
from generate_content import grammar_sentences as grammar_sentences_lib  # noqa: E402
from generate_content import reviews  # noqa: E402
from generate_content import spans as spans_lib  # noqa: E402
from generate_content.mnemonic_context import reading_composition  # noqa: E402
from levels import MAX_LEVEL, load_ladder, slugs_at_or_below  # noqa: E402
from visually_similar import build_similar_map  # noqa: E402
from wordlist.cues import load_cues  # noqa: E402
from wordlist.entries import vocab_entries  # noqa: E402
from wordlist.references import draft_ids  # noqa: E402

#: Rev 1 look-alike pairs (R1.3), emitted as `visually_similar_slugs` on
#: radical/kanji items, keyed and valued by "<kind>:<slug>". compile-curriculum
#: resolves and hard-fails on any ref that is not a taught radical/kanji.
_SIMILAR_REFS = build_similar_map()

LESSONS_DIR = os.path.join(CURRICULUM_DIR, "grammar", "lessons")

#: Grammar sentence pool sidecar (docs/superpowers/plans/2026-10-14-grammar-pool-content.md):
#: a point with an entry takes all its pool sentences and meanings from here.
POOL_SIDECAR = os.path.join(CURRICULUM_DIR, "grammar", "pool.json")

#: The pool failures of 25 December 2026 that wait for new sentences: {slug: ["<sentence> — rule N"]}. See check_pool.
KNOWN_POOL_FAILURES = os.path.join(BUILD_DIR, "known_pool_failures.json")


def load_pool_sidecar():
    if not os.path.exists(POOL_SIDECAR):
        return {}
    with open(POOL_SIDECAR, encoding="utf-8") as f:
        return json.load(f)


def _pool_examples(slug, pool_entry, draft):
    """The sentences of a point, without those that wait in the reference draft."""
    return [
        {"jp": s["japanese"], "en": s["english"], "vocab": s["vocabulary_slugs"],
         "form": s.get("form"),
         "alts": [(a["japanese"], a["kind"]) for a in s.get("alternates", [])]}
        for i, s in enumerate(pool_entry["sentences"]) if f"grammar:{slug}#{i}" not in draft
    ]

#: Phase 2b/2d mnemonic sidecars (generate_content/generate_mnemonics.py),
#: one file per kind for every level, inlined into the radical/kanji/vocab
#: items below keyed by slug. Absent when the generator has not run for that
#: type.
KANJI_MNEMONICS_PATH = os.path.join(CURRICULUM_DIR, "kanji", "mnemonics.json")
RADICAL_MNEMONICS_PATH = os.path.join(CURRICULUM_DIR, "radicals", "mnemonics.json")
VOCAB_MNEMONICS_PATH = os.path.join(CURRICULUM_DIR, "vocabulary", "mnemonics.json")
#: Grammar mnemonic sidecar (docs/superpowers/specs/2026-10-17-grammar-mnemonics-design.md),
#: inlined into grammar items as `mnemonic_text`. Absent until the grammar
#: generator has run.
GRAMMAR_MNEMONICS_PATH = os.path.join(CURRICULUM_DIR, "grammar", "mnemonics.json")

#: Phase 2c example-sentence sidecar (generate_content/generate_examples.py),
#: inlined into the vocab items below keyed by slug. Absent when 2c has not
#: run. Kanji carry no example sentences: a kanji is taught through the
#: vocabulary that uses it, which the app lists instead.
VOCAB_EXAMPLES_PATH = os.path.join(CURRICULUM_DIR, "vocabulary", "examples.json")

#: Sidecar _meta keys carried through to the shipped item (matches grammar).
_SIDECAR_META_KEYS = ("generator_model", "prompt_version", "review_status", "reviewed_by")

#: Part of speech per vocabulary slug, distilled from JMdict by
#: `import/build_vocab_word_types.py`. Not every word has one — the compound
#: and derived forms taught as grammar (教えてもらう, 書ける) carry none, and the
#: file is absent entirely until that script has been run — so a missing entry
#: means the item ships with no `word_type`, never an empty or guessed one.
VOCAB_WORD_TYPES_PATH = os.path.join(BUILD_DIR, "vocab_word_types.json")

#: Conjugation class per vocabulary slug, from the same script (plus reviewed
#: overrides). A missing entry means the item ships with no `conjugation_class`
#: and the app shows no conjugation table for it.
VOCAB_CONJUGATION_CLASSES_PATH = os.path.join(BUILD_DIR, "vocab_conjugation_classes.json")

#: Hand-checked transitive / intransitive partner per verb slug, both directions
#: ({"akeru": "aku", "aku": "akeru"}), proposed by `import/find_transitivity_pairs.py`.
#: A verb with no entry ships with no `transitivity_partner`.
VOCAB_TRANSITIVITY_PAIRS_PATH = os.path.join(BUILD_DIR, "vocab_transitivity_pairs.json")

# Kanji/kana runs (incl. 々〆 and the long-vowel mark) for the lesson-markdown
# furigana pass below.
_JP_RUN_RE = re.compile(r"[぀-ヿ㐀-䶿一-鿿々〆ー]+")
_FENCE_RE = re.compile(r"^```([A-Za-z]*)\s*$")
_CODE_SPAN_RE = re.compile(r"`[^`]*`")


def write_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def _load_sidecar(path):
    """{slug: entry} from a sidecar file, or {} when the relevant Phase 2
    generator hasn't run.

    Each entry carries the generated mnemonic field(s) plus a `_meta` block
    (generator_model, prompt_version, review_status)."""
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _sidecar_meta(entry, lane, slug):
    """The `_meta` dict to attach to a shipped item, filtered to known keys. The status is the one that counts for the
    text of now: "reviewed" needs the record of a human for exactly this text (generate_content/reviews.py)."""
    meta = {**entry.get("_meta", {}), "review_status": reviews.status(lane, slug, entry)}
    return {k: meta[k] for k in _SIDECAR_META_KEYS if meta.get(k) not in (None, "")}


def _merge_sidecar_meta(item, meta):
    """Attach sidecar `_meta` to an item that may already carry one (a kanji
    can have both a 2b mnemonic sidecar and a 2c examples sidecar). The least
    reviewed status wins, so a draft sidecar always keeps the item behind
    compile-curriculum's draft gate."""
    if not meta:
        return
    existing = item.get("_meta")
    if not existing:
        item["_meta"] = meta
        return
    order = {"flagged_for_rewrite": 0, "draft": 1, "reviewed": 2}
    statuses = [m.get("review_status") for m in (existing, meta) if m.get("review_status")]
    if statuses:
        existing["review_status"] = min(statuses, key=lambda s: order.get(s, 0))


def _example_word_spans(japanese, vocabulary_slugs, vocab_forms):
    """Tappable occurrences of the sentence's linked vocabulary (feedback 14.1a).

    Derived, never authored: dictionary forms plus the taught inflections of the
    same linked words (来ます for 来る). Nothing positional was stored for
    examples before — the app located a link by the first literal `primary_form`
    match, which conjugated surfaces never hit."""
    forms_by_slug = {
        slug: vocab_forms[slug] for slug in vocabulary_slugs if slug in vocab_forms
    }
    return spans_lib.derive_spans(japanese, forms_by_slug)


def _inline_examples(item, entry, known_readings, vocab_forms, label, errors, draft):
    """Inlines a 2c example-sentence sidecar entry into a vocab item.
    Furigana comes from the tokenizer at build time (never the LLM); the 2c
    gate already rejected drafts the tokenizer can't annotate, so a failure
    here means a hand edit needs fixing and is only warned about."""
    reading = next((a["answer_text"] for a in item["accepted_answers"] if a["answer_type"] == "reading"), None)
    known_readings = furigana_lib.example_readings(known_readings, item["primary_form"], reading)
    target_suffix = furigana_lib.example_suffix(item)
    target_compound = furigana_lib.example_compound(item)
    sentences = []
    ready = [s for i, s in enumerate(entry.get("example_sentences", [])) if f"vocabulary:{item['slug']}#{i}" not in draft]
    for j, s in enumerate(ready):
        for vs in s.get("vocabulary_slugs", []):
            if vs not in vocab_forms:
                errors.append(f"{label} example {j} references unknown vocab '{vs}'")
        sentence = {
            "japanese": s["japanese"],
            "english": s["english"],
            "sort_order": j,
        }
        if s.get("vocabulary_slugs"):
            sentence["vocabulary_slugs"] = s["vocabulary_slugs"]
            word_spans = _example_word_spans(
                s["japanese"], s["vocabulary_slugs"], vocab_forms
            )
            if word_spans:
                sentence["word_spans"] = word_spans
        furigana = furigana_lib.annotate_sentence(
            s["japanese"], known_readings, target_suffix=target_suffix, target_compound=target_compound)
        if furigana:
            sentence["furigana"] = furigana
        elif any(furigana_lib.is_kanji(ch) for ch in s["japanese"]):
            print(f"warning: {label}: furigana failed for example: {s['japanese']}",
                  file=sys.stderr)
        sentences.append(sentence)
    if sentences:
        item["example_sentences"] = sentences
        _merge_sidecar_meta(item, _sidecar_meta(entry, "examples", item["slug"]))


def _first_words_first(words):
    """The first word of a spelling (家 いえ) comes before its other words (家 か)."""
    return sorted(words, key=lambda v: v["after"] is not None)


def _vocab_reading_map(words):
    """{form: reading} of the whole word list, for annotate_sentence's
    known_readings override (see furigana.py). All levels: how a word sounds
    does not depend on the level of the sentence."""
    mapping = {}
    for v in _first_words_first(words):
        if v["reading"]:
            mapping.setdefault(v["form"], v["reading"])
    return mapping


def _build_radical_items(radical_entries):
    """Items for one *source* dataset — n5, n4 or the derived corpus (`k`).

    No `sort_order` and no level: `write_items` assigns both from the ladder.
    The sidecar and the bundled art are keyed by slug alone, so neither moves
    when the level does."""
    mnemonics = _load_sidecar(RADICAL_MNEMONICS_PATH)
    items = []
    for r in radical_entries:
        item = {
            "slug": r["slug"],
            "primary_form": r["form"],
            "meaning": r["meaning"],
        }
        if r.get("mnemonic"):
            item["mnemonic_text"] = r["mnemonic"]
        if f"radical:{r['slug']}" in _SIMILAR_REFS:
            item["visually_similar_slugs"] = _SIMILAR_REFS[f"radical:{r['slug']}"]
        mnemonic = mnemonics.get(r["slug"])
        if mnemonic:
            # A radical carries two texts for one scene: `image_prompt` is the
            # stroke-walked story the Tier 2 art is drawn from, `mnemonic_text`
            # the shorter learner-facing summary of it; `description` is
            # optional and carries look-alike contrast or usage nuance. All
            # three paths are explicit. (`image_prompt` ships in the JSON for
            # the art pipeline; compile-curriculum's explicit column mapping
            # keeps it out of the bundled db.)
            if mnemonic.get("description"):
                item["description"] = mnemonic["description"]
            if mnemonic.get("mnemonic_text"):
                item["mnemonic_text"] = mnemonic["mnemonic_text"]
            if mnemonic.get("image_prompt"):
                item["image_prompt"] = mnemonic["image_prompt"]
            meta = _sidecar_meta(mnemonic, "radical", r["slug"])
            if meta:
                item["_meta"] = meta
        if item.get("mnemonic_text"):
            # Bundled asset ref, not a URL: art ships inside the app binary under
            # mobile/assets/radicals/. Missing files fall back to mnemonic text.
            # Radicals with no mnemonic text at all (raw or sidecar) carry
            # neither field rather than pointing at a file nobody has drawn.
            # The ref holds no level: a radical that moves level keeps its art.
            item["visual_mnemonic_url"] = f"radicals/{r['slug']}.webp"
        if r.get("accepted_meanings"):
            item["accepted_answers"] = [
                {"answer_type": "meaning", "answer_text": m} if j else
                {"answer_type": "meaning", "answer_text": m, "is_primary": True}
                for j, m in enumerate(r["accepted_meanings"])
            ]
        items.append(item)
    return items


def apply_kanji_cards(items):
    """The meanings and on'yomi of the reviewed cards (kanji_cards.json, AI review). The first on'yomi is the one that the
    reading mnemonic teaches; the app accepts each of them. A slug never changes."""
    with open(KANJI_CARDS_PATH, encoding="utf-8") as f:
        cards = json.load(f)
    by_form = {i["primary_form"]: i for i in items}
    if unknown := sorted(set(cards) - set(by_form)):
        raise SystemExit(f"kanji_cards.json names kanji that the course does not teach: {' '.join(unknown)}")
    for char, card in cards.items():
        item = by_form[char]
        if "meaning" in card:
            item["meaning"] = card["meaning"]
            item["accepted_answers"] = [
                {"answer_type": "meaning", "answer_text": card["meaning"], "is_primary": True},
                *(a for a in item["accepted_answers"] if a["answer_type"] == "reading"),
                *({"answer_type": "meaning", "answer_text": m} for m in card["also"]),
            ]
        if "onyomi" in card:
            rest = [r["reading"] for r in item["readings"] if r["reading_type"] != "onyomi"]
            rows = [("onyomi", r) for r in card["onyomi"]] + [("kunyomi", r) for r in rest]
            item["readings"] = [{"reading_type": t, "reading": r, "sort_order": n} for n, (t, r) in enumerate(rows)]
            next(a for a in item["accepted_answers"] if a["answer_type"] == "reading")["answer_text"] = card["onyomi"][0]
    return items


def _build_kanji_items(kanji_entries):
    """Items for one source dataset. See `_build_radical_items`."""
    mnemonics = _load_sidecar(KANJI_MNEMONICS_PATH)
    items = []
    for k in kanji_entries:
        readings = []
        ro = 0
        primary_reading = None
        if k["onyomi"]:
            readings.append({"reading_type": "onyomi", "reading": k["onyomi"], "sort_order": ro})
            primary_reading = primary_reading or k["onyomi"]
            ro += 1
        if k["kunyomi"]:
            readings.append({"reading_type": "kunyomi", "reading": k["kunyomi"], "sort_order": ro})
            primary_reading = primary_reading or k["kunyomi"]
            ro += 1
        accepted = [{"answer_type": "meaning", "answer_text": k["meaning"], "is_primary": True}]
        if primary_reading:
            accepted.append({"answer_type": "reading", "answer_text": primary_reading})
        for extra in k.get("extra_meanings", []):
            accepted.append({"answer_type": "meaning", "answer_text": extra})
        slug = k["slug"]
        item = {
            "slug": slug,
            "primary_form": k["char"],
            "meaning": k["meaning"],
        }
        # Skeleton kanji (plan Phase 2) carry no mnemonic of any kind; the app
        # renders around the absence (hasCurriculumMnemonic).
        if k.get("mnemonic"):
            item["mnemonic_text"] = k["mnemonic"]
        item["readings"] = readings
        item["accepted_answers"] = accepted
        if f"kanji:{slug}" in _SIMILAR_REFS:
            item["visually_similar_slugs"] = _SIMILAR_REFS[f"kanji:{slug}"]
        mnemonic = mnemonics.get(slug)
        if mnemonic:
            # Phase 2b split mnemonics (docs/content/content-pipeline-plan.md 2b): the
            # meaning mnemonic references the taught decomposition, the reading
            # mnemonic carries the target reading. The legacy one-line
            # mnemonic_text is kept as a fallback for pre-2b consumers.
            for field in ("meaning_mnemonic", "reading_mnemonic", "description"):
                if mnemonic.get(field):
                    item[field] = mnemonic[field]
            meta = _sidecar_meta(mnemonic, "kanji", slug)
            if meta:
                item["_meta"] = meta
        items.append(item)
    return items


def _load_vocab_word_types():
    """{slug: "adverb, noun"} from the checked-in JMdict distillation, or {}.

    The artifact stores the labels as a list so the ordering rule lives in one
    place; the shipped field is the display string, because that is the whole
    of what the app does with it."""
    if not os.path.exists(VOCAB_WORD_TYPES_PATH):
        return {}
    with open(VOCAB_WORD_TYPES_PATH, encoding="utf-8") as f:
        return {slug: ", ".join(labels) for slug, labels in json.load(f).items()}


def _load_vocab_conjugation_classes():
    """{slug: "godan"} from the checked-in distillation, or {} when absent."""
    if not os.path.exists(VOCAB_CONJUGATION_CLASSES_PATH):
        return {}
    with open(VOCAB_CONJUGATION_CLASSES_PATH, encoding="utf-8") as f:
        return json.load(f)


def _load_vocab_transitivity_pairs():
    """{slug: partner_slug} from the checked-in pair list, or {} when absent."""
    if not os.path.exists(VOCAB_TRANSITIVITY_PAIRS_PATH):
        return {}
    with open(VOCAB_TRANSITIVITY_PAIRS_PATH, encoding="utf-8") as f:
        return json.load(f)


#: Optional field of a vocabulary item -> its column in word_list.json.
WORD_FIELDS = {"register_label": "register_label", "register_note": "register_note", "prompt_group": "prompt_group",
               "shared_answers": "shared_answers", "starter_order": "starter"}


def _build_vocab_level(label, vocab_entries, known_readings=None,
                       extra_vocab_forms=None):
    mnemonics = _load_sidecar(VOCAB_MNEMONICS_PATH)
    examples = _load_sidecar(VOCAB_EXAMPLES_PATH)
    word_types = _load_vocab_word_types()
    conjugation_classes = _load_vocab_conjugation_classes()
    transitivity_pairs = _load_vocab_transitivity_pairs()
    cues = load_cues()
    draft = draft_ids()
    vocab_forms = {**(extra_vocab_forms or {}),
                   **{v["slug"]: v["form"] for v in vocab_entries}}
    errors = []
    items = []
    for i, v in enumerate(vocab_entries, start=1):
        accepted = [{"answer_type": "meaning", "answer_text": v["meaning"], "is_primary": True}]
        if v["reading"]:
            accepted.append({"answer_type": "reading", "answer_text": v["reading"]})
        for reading in v["also_read"]:
            accepted.append({"answer_type": "reading", "answer_text": reading})
        for extra in v["accepted"]:
            accepted.append({"answer_type": "meaning", "answer_text": extra})
        item = {
            "slug": v["slug"],
            "primary_form": v["form"],
            "meaning": v["meaning"],
        }
        cue = cues.get(v["slug"])
        if cue:
            item["review_cue"] = cue["text"]
            if cue["readings"]:
                item["review_cue_readings"] = cue["readings"]
        for field, column in WORD_FIELDS.items():
            if v[column]:
                item[field] = v[column]
        word_type = word_types.get(v["slug"])
        if word_type:
            item["word_type"] = word_type
        conjugation_class = conjugation_classes.get(v["slug"])
        if conjugation_class:
            item["conjugation_class"] = conjugation_class
        partner = transitivity_pairs.get(v["slug"])
        if partner:
            item["transitivity_partner"] = partner
        # Rev 6: how the reading is built, computed from the word's kanji and
        # their KANJIDIC readings rather than written. It replaces the derivation
        # note the reading mnemonic used to carry, which is why 745 of N5+N4's
        # words now ship no `reading_mnemonic` at all.
        if v["reading"]:
            item["reading_composition"] = reading_composition(v["form"], v["reading"])
        # Skeleton vocabulary (plan v2 Phase D) carries no mnemonic of any kind,
        # as skeleton kanji do; the app renders around the absence.
        if v.get("mnemonic"):
            item["mnemonic_text"] = v["mnemonic"]
        item["sort_order"] = i
        item["accepted_answers"] = accepted
        furigana = furigana_lib.annotate_word(v["form"], v["reading"])
        if furigana:
            item["furigana"] = furigana
        mnemonic = mnemonics.get(v["slug"])
        if mnemonic:
            # Phase 2d split mnemonics: the meaning mnemonic chains from the
            # component kanji's stories; the reading mnemonic is a full story, a
            # one-sentence pointer at the word that already taught the reading,
            # or (Rev 6, for the derivable majority) absent — see
            # `reading_composition` above, which states the derivation instead.
            # The legacy one-line mnemonic_text stays as the pre-2d fallback.
            for field in ("meaning_mnemonic", "reading_mnemonic", "description"):
                if mnemonic.get(field):
                    item[field] = mnemonic[field]
            _merge_sidecar_meta(item, _sidecar_meta(mnemonic, "vocab", item["slug"]))
        example_entry = examples.get(v["slug"])
        if example_entry:
            _inline_examples(item, example_entry, known_readings, vocab_forms,
                             f"vocabulary {v['slug']}", errors, draft)
        items.append(item)
    if errors:
        raise ValueError(f"{label} vocabulary reference errors:\n" + "\n".join(errors))
    return {"items": items}


# ---------------------------------------------------------------------------
# N5 builders
# ---------------------------------------------------------------------------

def build_n5_radicals():
    from n5_radicals import N5_RADICALS

    return _build_radical_items(N5_RADICALS)


def build_n5_kanji():
    from n5_kanji import N5_KANJI

    return _build_kanji_items(N5_KANJI)


_FURIGANA_BRACKET_RE = re.compile(r"\[([^\[\]]*)]")


def _is_group_kanji(ch):
    """Kanji for furigana grouping: parseFurigana also takes 々 into the run."""
    return ch == "々" or furigana_lib.is_kanji(ch)


def _wrap_spans(plain, annotated, spans, label):
    """`annotated` with each span wrapped as `{{slug|inflection|text}}`.

    `spans` are offsets into `plain` (`annotated` minus its `[readings]`). A
    reading belongs to the maximal kanji run before it, as in the app's
    parseFurigana; a span edge inside such a group would split a reading, so
    that span is dropped with a warning instead."""
    # Per plain char: where it starts in `annotated`, where it ends (a group's
    # last kanji ends after its bracket), and which offsets fall inside a group.
    starts, ends = [], []
    inside = set()
    cursor = 0
    for match in _FURIGANA_BRACKET_RE.finditer(annotated):
        group_start = match.start()
        while group_start > cursor and _is_group_kanji(annotated[group_start - 1]):
            group_start -= 1
        for i in range(cursor, group_start):
            starts.append(i)
            ends.append(i + 1)
        if group_start < match.start():
            inside.update(range(len(starts) + 1, len(starts) + match.start() - group_start))
            for i in range(group_start, match.start()):
                starts.append(i)
                ends.append(i + 1)
            ends[-1] = match.end()
        cursor = match.end()
    for i in range(cursor, len(annotated)):
        starts.append(i)
        ends.append(i + 1)

    out = []
    pos = 0  # annotated index already emitted
    for span in spans:
        if span["start"] in inside or span["end"] in inside:
            print(f"warning: {label}: span {span['vocabulary_slug']} cuts furigana "
                  f"group in {plain}", file=sys.stderr)
            continue
        begin, end = starts[span["start"]], ends[span["end"] - 1]
        out.append(annotated[pos:begin])
        out.append("{{%s|%s|%s}}" % (span["vocabulary_slug"], span.get("inflection") or "",
                                     annotated[begin:end]))
        pos = end
    out.append(annotated[pos:])
    return "".join(out)


_MNEMONIC_EXAMPLE_RE = re.compile(
    r"(?:^|\s)((?:[぀-ヿ㐀-䶿一-鿿々〆ー、]|</?reading>)+。)\s*$"
)
_READING_TAG_RE = re.compile(r"(<reading>.*?</reading>)")


def _link_mnemonic_example(text, forms_by_slug, label):
    """A grammar mnemonic with its example sentence's taught words wrapped in
    lesson word markers (grammar mnemonics spec §6a). Only the example links:
    the story is English. A `<reading>` tag holds the grammar form, so it is
    never linked, and the text between tags is tokenised on its own — a verb
    whose ending is the form (作っ|ておく) links as its stem."""
    if "{{" in text or "}}" in text:
        raise ValueError(f"grammar {label}: mnemonic_text must not contain word markers")
    match = _MNEMONIC_EXAMPLE_RE.search(text)
    if not match:
        raise ValueError(f"grammar {label}: mnemonic_text has no Japanese example sentence")
    parts = _READING_TAG_RE.split(match.group(1))
    linked = "".join(
        part if _READING_TAG_RE.fullmatch(part) or not part
        else _link_words(part, part, forms_by_slug, label)
        for part in parts
    )
    return text[:match.start(1)] + linked + text[match.end(1):]


def _link_words(plain, annotated, forms_by_slug, label, accepted_forms=()):
    """`annotated` with every taught word in `plain` wrapped in a lesson word
    marker. Candidates are the whole level's vocabulary; the spans are the
    same ones a grammar pool sentence carries. A span fully inside an
    occurrence of the lesson's own grammar form is the grammar, not a word
    (それで in それでも), so it is dropped; a partial overlap is kept."""
    if furigana_lib.strip_furigana(annotated) != plain:
        print(f"warning: {label}: annotation does not match text, words not linked: "
              f"{plain}", file=sys.stderr)
        return annotated
    spans = spans_lib.merge_spans(
        spans_lib.derive_spans(plain, forms_by_slug),
        spans_lib.build_stem_spans(plain, forms_by_slug),
    )
    occurrences = [
        (m.start(), m.end())
        for form in accepted_forms if form
        for m in re.finditer(re.escape(form), plain)
    ]
    spans = [
        span for span in spans
        if not any(start <= span["start"] and span["end"] <= end for start, end in occurrences)
    ]
    return _wrap_spans(plain, annotated, spans, label)


def _annotate_prose_line(line, known_readings, forms_by_slug, label, accepted_forms=()):
    """Annotates kanji-bearing Japanese runs embedded in prose and links the
    taught words in every run, kana-only ones included. Runs already followed
    by a bracket annotation are left alone, so reviewer hand-edits that carry
    notation survive a rebuild. Inline `code` spans are skipped — lessons use
    them for deliberately-incorrect forms, which the renderer shows without
    furigana."""
    code_spans = [m.span() for m in _CODE_SPAN_RE.finditer(line)]
    out = []
    pos = 0
    for match in _JP_RUN_RE.finditer(line):
        if any(start <= match.start() < end for start, end in code_spans):
            continue
        run = match.group(0)
        if match.end() < len(line) and line[match.end()] == "[":
            continue
        annotated = run
        if any(furigana_lib.is_kanji(ch) for ch in run):
            annotated = furigana_lib.annotate_sentence(run, known_readings) or run
        if forms_by_slug:
            annotated = _link_words(run, annotated, forms_by_slug, label, accepted_forms)
        if annotated == run:
            continue
        out.append(line[pos:match.start()])
        out.append(annotated)
        pos = match.end()
    out.append(line[pos:])
    return "".join(out)


def _annotate_lesson_markdown(body, known_readings, label, forms_by_slug, accepted_forms=()):
    """Build-time furigana pass over a lesson body: ```jp fence lines are
    annotated as whole sentences, prose lines per Japanese run. Authors and
    generators write plain Japanese; the tokenizer — never the LLM — supplies
    readings (docs/content/content-pipeline-plan.md Phase 0). Annotation failures
    leave the text plain and warn: for *generated* drafts the Phase 2 gate has
    already rejected them, so a warning here means a human edit needs fixing.
    Taught words are then wrapped in `{{slug|inflection|text}}` markers, which
    is why a lesson may not contain `{{` or `}}` itself."""
    if "{{" in body or "}}" in body:
        raise ValueError(f"{label}: lesson text contains '{{{{' or '}}}}'")
    lines = body.replace("\r\n", "\n").split("\n")
    out = []
    in_fence = False
    fence_is_jp = False
    for line in lines:
        fence = _FENCE_RE.match(line.strip())
        if fence:
            if in_fence:
                in_fence = False
            else:
                in_fence = True
                fence_is_jp = fence.group(1).lower() in ("jp", "japanese")
            out.append(line)
            continue
        if in_fence:
            if fence_is_jp and line.strip():
                stripped = line.strip()
                annotated = furigana_lib.annotate_sentence(stripped, known_readings)
                if annotated is None:
                    # Pedagogical non-sentences (conjugation arrows 食べる → 食べて)
                    # fail the whole-line round-trip; annotate per Japanese run.
                    annotated = _annotate_prose_line(stripped, known_readings, forms_by_slug,
                                                     label, accepted_forms)
                    if annotated == stripped and any(
                        furigana_lib.is_kanji(ch) for ch in stripped
                    ):
                        print(f"warning: {label}: furigana failed for jp line: {stripped}",
                              file=sys.stderr)
                else:
                    annotated = _link_words(stripped, annotated, forms_by_slug, label,
                                            accepted_forms)
                out.append(annotated)
            else:
                out.append(line)
        else:
            out.append(_annotate_prose_line(line, known_readings, forms_by_slug, label,
                                            accepted_forms))
    return "\n".join(out)


#: Lesson -> words that look the same in its text but mean something else there, so they get no link.
NOT_THIS_WORD = {
    "aida": ("uchi",),  # うちに "while", a later grammar point
    "moraru-ageru-kureru": ("uchi",),  # うち "the inner circle"
}


def _load_lesson(slug, known_readings, forms_by_slug, accepted_forms=()):
    """(sidecar_meta, annotated_body) for grammar/lessons/<slug>.md, or None
    when the grammar point has no long-form lesson yet."""
    path = os.path.join(LESSONS_DIR, f"{slug}.md")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        meta, body = frontmatter_lib.parse(f.read())
    meta["review_status"] = reviews.status("lesson", slug, reviews.lesson_entry(meta, body))
    label = f"grammar lesson {slug}"
    return meta, _annotate_lesson_markdown(body, known_readings, label, forms_by_slug,
                                           accepted_forms)


def _unit_json(unit):
    """An answer unit without its null vocabulary_slug."""
    return {k: v for k, v in unit.items() if k != "vocabulary_slug" or v is not None}


def _grammar_example(example, sort_order, g, vocab_forms, known_readings, errors):
    """One grammar example sentence with the Read/Build card fields
    (docs/superpowers/specs/2026-10-13-grammar-read-build-srs-design.md §4.2)."""
    jp, vslugs = example["jp"], example["vocab"]
    for vs in vslugs:
        if vs not in vocab_forms:
            errors.append(f"grammar {g['slug']} example {sort_order} references unknown vocab '{vs}'")
    sentence = {
        "japanese": jp,
        "english": example["en"],
        "sort_order": sort_order,
        "vocabulary_slugs": vslugs,
    }
    sentence_furigana = furigana_lib.annotate_sentence(jp, known_readings)
    if sentence_furigana:
        sentence["furigana"] = sentence_furigana
    word_spans = _example_word_spans(jp, vslugs, vocab_forms)
    # Pool sentences also link the stem in front of the grammar (行き of
    # 行きましょう), which the taught-inflection spans deliberately skip.
    forms_by_slug = {s: vocab_forms[s] for s in vslugs if s in vocab_forms}
    word_spans = spans_lib.merge_spans(word_spans, spans_lib.build_stem_spans(jp, forms_by_slug))
    if word_spans:
        sentence["word_spans"] = word_spans
    if example.get("start") is not None:
        # Cloze-derived: the blank is the grammar; do not search for it.
        span = {"start": example["start"], "end": example["start"] + len(example["form"])}
    else:
        try:
            span = grammar_sentences_lib.grammar_span(jp, g["accepted_forms"], example.get("form"))
        except ValueError as error:
            errors.append(f"grammar {g['slug']} example {sort_order}: {error}")
            span = None
    if span:
        sentence["grammar_span"] = span
    sentence["register"] = grammar_sentences_lib.register_of(jp)
    try:
        sentence["answer_units"] = [_unit_json(u) for u in answer_units(
            jp, sentence_furigana or jp, forms_by_slug, span)]
    except ValueError as error:
        errors.append(f"grammar {g['slug']} example {sort_order}: {error}")
    alternates = []
    for plain, kind in example.get("alts") or []:
        furigana = furigana_lib.annotate_sentence(plain, known_readings)
        if furigana is None or "[" in plain:
            errors.append(f"grammar {g['slug']} example {sort_order}: alternate "
                          f"{plain!r} cannot be annotated (write plain Japanese)")
            continue
        alternate = {"furigana": furigana, "kind": kind}
        if kind == "valid":
            try:
                alt_span = grammar_sentences_lib.grammar_span(
                    plain, g["accepted_forms"], example.get("form"))
            except ValueError:
                alt_span = None
            try:
                alternate["units"] = [_unit_json(u) for u in answer_units(
                    plain, furigana, forms_by_slug, alt_span)]
            except ValueError as error:
                errors.append(f"grammar {g['slug']} example {sort_order}: alternate: {error}")
        alternates.append(alternate)
    if alternates:
        sentence["build_alternates"] = alternates
    return sentence


def _cloze_derived_examples(g, known_vocab_forms):
    """Filled cloze variants as extra pool sentences (spec §4.1 source 2).
    Their vocabulary links are derived from the level's taught words, the
    same way a passage links every word it contains."""
    derived = []
    existing = {e["jp"] for e in g["examples"]}
    for example in grammar_sentences_lib.cloze_examples(g.get("cloze_variants", []), existing):
        grammar = {"start": example["start"], "end": example["start"] + len(example["form"])}
        slugs = []
        for span in spans_lib.derive_spans(example["jp"], known_vocab_forms):
            # A word inside the grammar is the grammar (います -> いる), not a
            # word the Build card should list.
            if grammar["start"] <= span["start"] and span["end"] <= grammar["end"]:
                continue
            if span["vocabulary_slug"] not in slugs:
                slugs.append(span["vocabulary_slug"])
        derived.append({**example, "vocab": slugs, "alts": []})
    return derived


def _build_grammar_level(label, grammar_entries, vocab_forms, known_readings=None,
                         all_grammar_slugs=(), known_vocab_forms=None, pool_entries=None,
                         mnemonic_entries=None, waiting=None):
    errors = []
    items = []
    forms = known_vocab_forms or {}
    known_slugs = {g["slug"] for g in grammar_entries} | set(all_grammar_slugs)
    draft = draft_ids() if waiting is None else waiting
    for slug in mnemonic_entries or {}:
        if slug not in known_slugs:
            errors.append(f"grammar mnemonic sidecar has an entry for unknown slug '{slug}'")
    for i, g in enumerate(grammar_entries, start=1):
        pool_entry = (pool_entries or {}).get(g["slug"])
        if pool_entry:
            examples = _pool_examples(g["slug"], pool_entry, draft)
        else:
            examples = list(g["examples"]) + _cloze_derived_examples(g, known_vocab_forms or {})
        example_sentences = [
            _grammar_example(example, j, g, vocab_forms, known_readings, errors)
            for j, example in enumerate(examples)
        ]
        for vs in g["vocabulary_slugs"]:
            if vs not in vocab_forms:
                errors.append(f"grammar {g['slug']} vocabulary_slugs references unknown vocab '{vs}'")
        item = {
            "slug": g["slug"],
            "primary_form": g["primary_form"],
            "meaning": g["meaning"],
            "structure": g["structure"],
            "sort_order": i,
            "conjugation_rules": g["conjugation_rules"],
            "accepted_forms": g["accepted_forms"],
            "example_sentences": example_sentences,
            "vocabulary_slugs": g["vocabulary_slugs"],
        }
        if "family" in g:
            item["family"] = g["family"]
        if g.get("read_once"):
            # Read once, never reviewed: no pool, no Read/Build cards.
            item["read_once"] = True
        meanings = pool_entry["accepted_meanings"] if pool_entry else g.get("accepted_meanings")
        if meanings:
            item["accepted_answers"] = [
                {"answer_type": "meaning", "answer_text": meaning, "is_primary": index == 0}
                for index, meaning in enumerate(meanings)
            ]
        if g.get("uses"):
            uses = []
            for use in g["uses"]:
                entry = dict(use)
                use_furigana = furigana_lib.annotate_sentence(use["japanese"], known_readings)
                if use_furigana:
                    entry["furigana"] = use_furigana
                word_spans = spans_lib.merge_spans(
                    spans_lib.derive_spans(use["japanese"], forms),
                    spans_lib.build_stem_spans(use["japanese"], forms),
                )
                if word_spans:
                    entry["word_spans"] = word_spans
                uses.append(entry)
            item["uses"] = uses
        lesson_forms = {s: f for s, f in forms.items() if s not in NOT_THIS_WORD.get(g["slug"], ())}
        lesson = _load_lesson(g["slug"], known_readings, lesson_forms, g["accepted_forms"])
        if lesson:
            meta, body = lesson
            item["explanation_markdown"] = body
            if meta.get("caution_notes"):
                item["caution_notes"] = meta["caution_notes"]
            related = meta.get("related_grammar_slugs") or []
            if related:
                # A lesson may point at another level's point: N4 lessons
                # relate to the N5 points their N4 duplicates were merged into.
                # One at a later level is a ladder problem for
                # reports/level_report.py, not a build error.
                grammar_slugs = {entry["slug"] for entry in grammar_entries} | set(
                    all_grammar_slugs
                )
                for rs in related:
                    if rs == g["slug"] or rs not in grammar_slugs:
                        errors.append(
                            f"grammar {g['slug']} lesson frontmatter references "
                            f"unknown/self related grammar '{rs}'"
                        )
                item["related_grammar_slugs"] = related
            sidecar = {
                key: meta[key]
                for key in ("generator_model", "prompt_version", "review_status", "reviewed_by")
                if meta.get(key)
            }
            if sidecar:
                item["_meta"] = sidecar
        mnemonic = (mnemonic_entries or {}).get(g["slug"])
        if mnemonic is not None:
            if not mnemonic.get("mnemonic_text"):
                errors.append(f"grammar {g['slug']} mnemonic sidecar entry has no mnemonic_text")
                continue
            try:
                item["mnemonic_text"] = _link_mnemonic_example(
                    mnemonic["mnemonic_text"], forms, g["slug"])
            except ValueError as error:
                errors.append(str(error))
                continue
            # The least reviewed of lesson and mnemonic wins, so a draft
            # mnemonic keeps a reviewed lesson behind compile's draft gate.
            _merge_sidecar_meta(item, _sidecar_meta(mnemonic, "grammar", g["slug"]))
        items.append(item)
    if errors:
        raise ValueError(f"{label} grammar reference errors:\n" + "\n".join(errors))
    return {"items": items}


#: Passage fields authored in the n5/n4 readings datasets and copied through
#: verbatim. The reader UI and passage unlock depend on them, and they are
#: optional in the schema, so a generator that dropped them would compile green
#: and silently lock every passage.
_PASSAGE_AUTHORED_KEYS = (
    "english_translation",
    "summary_ja",
    "summary_en",
    "grammar_slugs",
    "vocabulary_slugs",
    "word_spans",
    # Phase 4 derives word_count in _build alongside the spans; the shipped
    # hand-authored passages carry none, so this is a no-op until a generated
    # set is wired in (generate_content/generate_readings.py).
    "word_count",
)


def _passage_word_spans(body, authored_spans, vocab_forms):
    """The authored dictionary spans plus the taught inflections of every word
    the level teaches (feedback 14.1a, widened 2026-08-10).

    The dictionary layer is the shipped, reviewed data and wins every overlap.
    The candidate set is the whole level's vocabulary, not just the words the
    authored spans already link, so a word that appears *only* conjugated
    (食べます in a passage that never writes 食べる) gets a span too — and with it
    a place in `vocabulary_slugs`, which raises that passage's ≥90% Guru+ unlock
    bar on purpose. Re-running over a set that already carries inflected spans
    is a no-op."""
    merged = spans_lib.merge_spans(
        authored_spans, spans_lib.build_inflected_spans(body, vocab_forms)
    )
    # A word the passage newly links is tappable wherever it occurs, dictionary
    # form included (「増えている」 next to 「なっています」) — the authored span
    # layer never listed those, since the word was not linked when it was
    # written. Only the new slugs are re-scanned: the reviewed dictionary layer
    # of the words already linked stays exactly as authored.
    new_slugs = {s["vocabulary_slug"] for s in merged} - {
        s["vocabulary_slug"] for s in authored_spans
    }
    if not new_slugs:
        return merged
    new_forms = {}
    for slug, form in vocab_forms.items():
        if slug in new_slugs:
            new_forms.setdefault(form, slug)
    return spans_lib.merge_spans(merged, spans_lib.build_word_spans(body, new_forms))


def _build_readings_level(reading_entries, known_readings=None,
                          vocab_forms=None):
    passages = []
    for i, p in enumerate(reading_entries, start=1):
        questions = []
        for j, q in enumerate(p.get("questions", [])):
            question = {
                "prompt": q["prompt"],
                "accepted_answers": q["accepted_answers"],
                "sort_order": j,
            }
            prompt_furigana = furigana_lib.annotate_sentence(q["prompt"], known_readings)
            if prompt_furigana:
                question["prompt_furigana"] = prompt_furigana
            questions.append(question)
        passage = {
            # The passage's key in curriculum/id-registry.json: it must never
            # change once shipped, or the passage gets a new id.
            "slug": p["slug"],
            "title": p["title"],
            "body": p["body"],
            "sort_order": i,
            "questions": questions,
        }
        body_furigana = furigana_lib.annotate_sentence(p["body"], known_readings)
        if body_furigana:
            passage["body_furigana"] = body_furigana
        for key in _PASSAGE_AUTHORED_KEYS:
            if key in p:
                passage[key] = p[key]
        if passage.get("word_spans"):
            passage["word_spans"] = _passage_word_spans(
                p["body"], passage["word_spans"], vocab_forms or {}
            )
            # A conjugation-only word arrives with its span, so the link list is
            # re-derived from the merged spans (the convention validate_readings'
            # enrich() already follows) rather than copied from the authored JSON.
            passage["vocabulary_slugs"] = sorted(
                set(passage.get("vocabulary_slugs") or [])
                | {s["vocabulary_slug"] for s in passage["word_spans"]}
            )
        passages.append(passage)
    return {"passages": passages}


# ---------------------------------------------------------------------------
# N4 builders (mirror the N5 shape; datasets defined in n4_*.py)
# ---------------------------------------------------------------------------

def build_n4_radicals():
    from n4_radicals import N4_RADICALS

    return _build_radical_items(N4_RADICALS)


def build_n4_kanji():
    from n4_kanji import N4_KANJI

    return _build_kanji_items(N4_KANJI)


# ---------------------------------------------------------------------------
# Ladder
#
# Every item sits on a ladder level (ladder.py writes `_build/ladder.json`), and
# a level mixes every source dataset: a kanji hand-authored in n4_kanji.py can
# sit at level 3, and one derived from KANJIDIC at level 12.
#
# Slugs do not follow and name no level: `yen` is `yen` at whichever level it
# lands, because `user.db` and the id registry are keyed by it.
# ---------------------------------------------------------------------------

SKELETON_PATH = os.path.join(BUILD_DIR, "skeleton.json")
KANJI_CARDS_PATH = os.path.join(BUILD_DIR, "kanji_cards.json")
DECOMPOSITION_PATH = os.path.join(BUILD_DIR, "decomposition.json")


def load_skeleton():
    with open(SKELETON_PATH, encoding="utf-8") as f:
        return json.load(f)


def load_decomposition():
    """The KanjiVG-derived decomposition and the radicals it needs.

    Owns the derived radical inventory since the KanjiVG switch: a radical
    exists because some kanji is built from it, and that list is now this file's
    to state. `skeleton["radicals"]` was the KRADFILE-era answer to the same
    question and no longer feeds the build."""
    with open(DECOMPOSITION_PATH, encoding="utf-8") as f:
        return json.load(f)


def ladder_entries(ladder, kind, items):
    """ladder[kind], after checking it names exactly the slugs of `items`.

    ladder.json is checked in and rebuilt by hand (ladder.py), so it can fall
    behind the datasets. A slug on one side only is a build error, never a
    silent drop or an invented item."""
    entries = ladder[kind]
    slugs = {item["slug"] for item in items}
    missing = sorted(slugs - set(entries))
    extra = sorted(set(entries) - slugs)
    if missing or extra:
        raise ValueError(
            f"ladder.json and the {kind} datasets differ; re-run ladder.py. "
            f"Not in the ladder: {', '.join(missing) or '-'}. "
            f"In the ladder only: {', '.join(extra) or '-'}"
        )
    return entries


def _global_order(entries):
    """{slug: n}: 1..N by level, then the ladder's in-level sort_order."""
    ordered = sorted(entries, key=lambda s: (entries[s]["level"], entries[s]["sort_order"]))
    return {slug: n for n, slug in enumerate(ordered, start=1)}


def _with_level(item, entries, order):
    return {**item, "level": entries[item["slug"]]["level"], "sort_order": order[item["slug"]]}


def write_items(path, key, entries, items):
    """`{key: items}`, each with its `level` and global `sort_order`, in that
    order. `entries` is `ladder_entries(...)` for the same items."""
    order = _global_order(entries)
    write_json(path, {key: [_with_level(item, entries, order)
                            for item in sorted(items, key=lambda i: order[i["slug"]])]})


def _by_level(entries, raw_entries):
    """{level: [raw entry]} in dataset order."""
    by_level = {}
    for e in raw_entries:
        by_level.setdefault(entries[e["slug"]]["level"], []).append(e)
    return by_level


def _grammar_inputs():
    from n4_grammar import N4_GRAMMAR
    from n5_grammar import N5_GRAMMAR

    words = vocab_entries()
    grammar = list(N5_GRAMMAR) + list(N4_GRAMMAR)
    return {
        "words": words,
        "all_vocab_forms": {v["slug"]: v["form"] for v in words},
        "grammar": grammar,
        "all_grammar_slugs": {g["slug"] for g in grammar},
    }


def _known(words, level):
    """The words a learner knows at `level`: every word at or below it, the
    first word of a spelling first, so it gets the links of that spelling."""
    at_or_below = set(slugs_at_or_below("vocabulary", level))
    return _first_words_first(v for v in words if v["slug"] in at_or_below)


def build_grammar_point(slug, pool_entry, waiting=None):
    """One grammar item as generate would write it with `pool_entry` in the
    sidecar. The content lane validates this before writing anything. The
    draft ids (`waiting`) are places in the stored entry; for a new entry
    pass (), or a new sentence at the place of an old one is left out."""
    inputs = _grammar_inputs()
    entries = [g for g in inputs["grammar"] if g["slug"] == slug]
    if not entries:
        raise KeyError(f"unknown grammar slug {slug!r}")
    ladder = ladder_entries(load_ladder(), "grammar", inputs["grammar"])
    known = _known(inputs["words"], ladder[slug]["level"])
    item = _build_grammar_level(
        f"level {ladder[slug]['level']}", entries, inputs["all_vocab_forms"],
        _vocab_reading_map(inputs["words"]), inputs["all_grammar_slugs"],
        known_vocab_forms={v["slug"]: v["form"] for v in known},
        pool_entries={slug: pool_entry},
        mnemonic_entries=_load_sidecar(GRAMMAR_MNEMONICS_PATH),
        waiting=waiting,
    )["items"][0]
    return _with_level(item, ladder, _global_order(ladder))


def generate():
    """All five item files, from every source dataset."""
    from readings import READINGS

    ladder = load_ladder()
    radicals = (
        build_n5_radicals()
        + build_n4_radicals()
        + _build_radical_items(load_decomposition()["radicals"])
    )
    used = {form for parts in load_decomposition()["decomposition"].values() for form in parts}
    radicals = [r for r in radicals if r["primary_form"] in used]
    kanji = apply_kanji_cards(
        build_n5_kanji()
        + build_n4_kanji()
        + _build_kanji_items(load_skeleton()["kanji"])
    )
    for kind_dir, kind, items in (("radicals", "radical", radicals), ("kanji", "kanji", kanji)):
        write_items(os.path.join(CURRICULUM_DIR, kind_dir, "items.json"), "items",
                    ladder_entries(ladder, kind, items), items)

    inputs = _grammar_inputs()
    words, grammar = inputs["words"], inputs["grammar"]
    check_side_files(words)
    draft = draft_ids()
    passages = [p for p in READINGS if f"passage:{p['slug']}" not in draft]
    vocab_ladder = ladder_entries(ladder, "vocabulary", words)
    grammar_ladder = ladder_entries(ladder, "grammar", grammar)
    passage_ladder = ladder_entries(ladder, "passage", passages)
    words_at = _by_level(vocab_ladder, words)
    grammar_at = _by_level(grammar_ladder, grammar)
    passages_at = _by_level(passage_ladder, passages)
    pool_entries = load_pool_sidecar()
    mnemonic_entries = _load_sidecar(GRAMMAR_MNEMONICS_PATH)
    known_readings = _vocab_reading_map(words)
    vocab_items, grammar_items, passage_items = [], [], []
    for level in range(1, MAX_LEVEL + 1):
        known = _known(words, level)
        known_forms = {v["slug"]: v["form"] for v in known}
        label = f"level {level}"
        vocab_items += _build_vocab_level(label, words_at.get(level, []), known_readings,
                                          inputs["all_vocab_forms"])["items"]
        grammar_items += _build_grammar_level(
            label, grammar_at.get(level, []), inputs["all_vocab_forms"], known_readings,
            inputs["all_grammar_slugs"], known_vocab_forms=known_forms,
            pool_entries=pool_entries, mnemonic_entries=mnemonic_entries,
        )["items"]
        passage_items += _build_readings_level(passages_at.get(level, []), known_readings,
                                               known_forms)["passages"]
    write_items(os.path.join(CURRICULUM_DIR, "vocabulary", "items.json"), "items",
                vocab_ladder, vocab_items)
    write_items(os.path.join(CURRICULUM_DIR, "grammar", "items.json"), "items",
                grammar_ladder, grammar_items)
    write_items(os.path.join(CURRICULUM_DIR, "readings", "items.json"), "passages",
                passage_ladder, passage_items)
    print(f"Generated {len(radicals)} radicals, {len(kanji)} kanji, {len(vocab_items)} words, "
          f"{len(grammar_items)} grammar points and {len(passage_items)} passages. "
          f"{len(draft)} sentences and passages wait in reports/reference-draft.json.")
    check_pool()


def check_side_files(words):
    """Each word has a word type, and each verb pair names two words of the list. The two files come from their own scripts,
    so they can be older than the list."""
    slugs, types, pairs = {w["slug"] for w in words}, _load_vocab_word_types(), _load_vocab_transitivity_pairs()
    if old := sorted(slugs - set(types)):
        raise SystemExit(f"words with no word type (run import/build_vocab_word_types.py): {' '.join(old)}")
    if gone := sorted(s for pair in pairs.items() for s in pair if s not in slugs):
        raise SystemExit(f"vocab_transitivity_pairs.json names words that are not in the list: {' '.join(gone)}")


def _failure_key(error):
    """The sentence and the rule of a pool error, without its details: "寒い。 — rule 3"."""
    return re.match(r".*?rule \d+", error).group(0)


def check_pool():
    """Grammar Read + Build cards need every point's pool to pass (spec §4.4). A failure exits 1, except one that
    known_pool_failures.json holds: those wait for new sentences (content plan, Tasks 6 and 7). A repaired failure leaves
    that file here, and nothing adds one, so an old failure that comes back stops the build again. The release check
    (reports/content_marks.py --release) counts every failing point, known or not."""
    failing = {slug: errs for slug, errs in pool_check.check_level().items() if errs}
    with open(KNOWN_POOL_FAILURES, encoding="utf-8") as f:
        file = json.load(f)
    known = file["points"]
    new = {slug: errs for slug, all_errs in failing.items() if (errs := [e for e in all_errs if _failure_key(e) not in known.get(slug, [])])}
    left = {slug: keys for slug, was in known.items() if (keys := [k for k in was if k in {_failure_key(e) for e in failing.get(slug, [])}])}
    if left != known:
        write_json(KNOWN_POOL_FAILURES, {**file, "points": left})
    if new:
        raise SystemExit(f"grammar pool fails for {len(new)} point(s) that known_pool_failures.json does not hold — run "
                         "generate_content.check_grammar_pool for the full report:\n" + "\n".join(f"{slug}: {errs[0]}" for slug, errs in new.items()))
    if left:
        print(f"{len(left)} grammar points still have the pool failures of known_pool_failures.json. They wait for new sentences; nothing new fails.")


def main():
    argparse.ArgumentParser().parse_args()
    generate()


if __name__ == "__main__":
    main()

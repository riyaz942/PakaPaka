# -*- coding: utf-8 -*-
"""Mechanical validation gate for generated example sentences (Phase 2c).

Run on every batch output before any human sees it
(docs/content/content-pipeline-plan.md, "Mechanical validation gate", adapted for 2c):

  1. structural: 2-4 sentences, each with non-empty japanese + english, single
     line, plain prose (no markdown/furigana brackets), length bounds
  2. target presence — every sentence actually uses the item: a vocab item's
     dictionary form must appear (verbatim or as a token's lemma, so natural
     conjugations pass)
  3. every referenced vocabulary_slugs is in the item's allowed set
  4. tokenizer level-check: no out-of-level content words, and no grammar point
     above the word's level
  5. furigana annotation succeeds — annotate_sentence returning None is a
     REJECTION for generated content, not silent no-furigana

A starter card (the first ten) has its own rule in place of 3 and 4: only the
starter words up to that card, 1-3 sentences, and a translation as short as "No."

A stored set is judged sentence by sentence (`stored_problems`): the sentences
that still pass stay as they are, and a draft only replaces the others
(`with_stored`, `merge_kept`). A stored sentence may use every word of its level.

`validate-schema` after assembly is the pipeline's final backstop; this gate
catches everything that can be checked per-draft.

Standalone usage (re-check collected drafts):
    .venv/bin/python -m generate_content.validate_examples --level 6 --type vocab
"""

import argparse
import functools
import json
import os
import re
import sys

BUILD_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BUILD_DIR)

import furigana as furigana_lib  # noqa: E402
from generate_content import check_grammar_pool, context, example_context, grammar_detect, level_check, reviews  # noqa: E402
from generate_content import spans as spans_lib  # noqa: E402
from generate_content.validate_drafts import _known_readings  # noqa: E402
from levels import MAX_LEVEL  # noqa: E402
from wordlist.beginner import starter_example_check  # noqa: E402

DRAFTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "drafts", "examples")

#: Example sentences are displayed on the item detail card; keep them short
#: enough to read at a glance but long enough to be a real sentence.
JAPANESE_LEN_BOUNDS = (4, 55)
ENGLISH_LEN_BOUNDS = (4, 160)
SENTENCE_COUNT_BOUNDS = (2, 4)
#: はい。 and "No." are whole sentences on a starter card, and nowhere else.
STARTER_MIN_LEN = 3
STARTER_COUNT_BOUNDS = (1, 3)
#: How many sentences a full set has (the prompt asks for this many).
FULL_SET = 3

#: Markup we never want stored raw in a sentence string.
_MARKUP_RE = re.compile(r"[*_`#|<>]|\]\(|[ぁ-ヿ㐀-䶿一-鿿々〆ー]\[")


def _sentence_structural_errors(i, sentence, min_len=None):
    errors = []
    if not isinstance(sentence, dict):
        return [f"example_sentences[{i}] is not an object"]
    jp = sentence.get("japanese")
    en = sentence.get("english")
    if not isinstance(jp, str) or not jp.strip():
        errors.append(f"example_sentences[{i}].japanese is missing or empty")
    if not isinstance(en, str) or not en.strip():
        errors.append(f"example_sentences[{i}].english is missing or empty")
    if errors:
        return errors
    if "\n" in jp.strip():
        errors.append(f"example_sentences[{i}].japanese must be a single line")
    for label, text, (lo, hi) in (
        ("japanese", jp, JAPANESE_LEN_BOUNDS),
        ("english", en, ENGLISH_LEN_BOUNDS),
    ):
        n, lo = len(text.strip()), min_len or lo
        if n < lo:
            errors.append(f"example_sentences[{i}].{label} is too short ({n} chars; need >= {lo})")
        if n > hi:
            errors.append(f"example_sentences[{i}].{label} is too long ({n} chars; keep <= {hi})")
    if _MARKUP_RE.search(jp) or _MARKUP_RE.search(en):
        errors.append(
            f"example_sentences[{i}] contains markup (markdown/HTML/furigana brackets); "
            "sentences must be plain prose — the pipeline adds furigana itself"
        )
    return errors


def _contains_target(text, ctx):
    """Whether the sentence actually uses the item being exemplified."""
    if any(form in text for form in ctx["target_forms"]):
        return True
    # Conjugated usage: any token whose dictionary form is the target passes
    # (食べました exemplifies 食べる).
    tagger = furigana_lib.get_tagger()
    targets = set(ctx["target_forms"])
    tokens = list(tagger(text))
    for i, token in enumerate(tokens):
        candidates = {token.surface}
        for feat in ("orthBase", "lemma", "pronBase", "lForm"):
            value = getattr(token.feature, feat, None)
            if value and value != "*":
                candidates.add(value)
                candidates.add(furigana_lib.katakana_to_hiragana(value))
        # Words the tokenizer splits in two or three: する-verbs (感謝 +
        # しています), stem + auxiliary (知ら + せました → 知らせる) and
        # て-compounds (連れ + て + 行きます → 連れて行く). The kana join lets
        # 連れてきた match the target's reading つれてくる.
        for span in (2, 3):
            if i + span > len(tokens):
                break
            head, last = tokens[i:i + span - 1], tokens[i + span - 1]
            last_base = getattr(last.feature, "orthBase", None)
            if last_base and last_base != "*":
                candidates.add("".join(t.surface for t in head) + last_base)
            kanas = [getattr(t.feature, "kana", None) for t in head]
            last_kana = getattr(last.feature, "kanaBase", None)
            if all(k and k != "*" for k in kanas) and last_kana and last_kana != "*":
                candidates.add(furigana_lib.katakana_to_hiragana("".join(kanas) + last_kana))
        if candidates & targets:
            return True
    return False


@functools.lru_cache(maxsize=None)
def _level_words(level, _version):
    """(words, vocab slug -> form, allowed index, words inside the grammar patterns, grammar slugs) at or below a level."""
    vocab, grammar = context.vocab_through(level), context.grammar_through(level)
    return ({v["slug"]: v["primary_form"] for v in vocab}, level_check.build_allowed_index(vocab),
            frozenset(level_check.pattern_words(grammar)), frozenset(g["slug"] for g in grammar))


@functools.lru_cache(maxsize=None)
def _all_words(_version):
    return {v["slug"]: v for v in context.load_vocab()}


@functools.lru_cache(maxsize=None)
def _all_forms(version):
    return {v["primary_form"] for v in _all_words(version).values()}


def _at_level(level):
    return _level_words(level, context.version("vocabulary", "grammar"))


def _potential_forms(text, words):
    """読め in 読めます: grammar_detect sees only 〜える and 〜られる. The verb is 読める, and the list has 読む and no 読める."""
    for token in spans_lib.tokens_with_offsets(text):
        verb = token["orth_base"] or ""
        if (token["ctype"] or "").startswith("下一段") and len(verb) > 1 and verb[-2] in "えけげせてねべめれ":
            plain = verb[:-2] + "うくぐすつぬぶむる"["えけげせてねべめれ".index(verb[-2])]
            if plain in words and verb not in words:
                yield verb


#: Parts of speech that can be a word of the list. A particle, an ending, a prefix or a suffix is grammar.
WORD_POS = level_check.CONTENT_POS | {"代名詞", "連体詞", "接続詞", "感動詞"}


@functools.lru_cache(maxsize=None)
def _first_level(version):
    out = {}
    for v in _all_words(version).values():
        out[v["primary_form"]] = min(v["level"], out.get(v["primary_form"], v["level"]))
    return out


def words_above(text, form, level):
    """The words of the list in `text` that the learner meets after `level`, as "form (level N)", linked or not. level_check
    lets a pronoun and its allowlist (もう, よく) through at every level, because a passage needs them for its grammar."""
    _, index, patterns, _ = _at_level(level)
    first, out = _first_level(context.version("vocabulary")), {}
    tokens = spans_lib.tokens_with_offsets(text)
    for t in tokens:
        base = t["orth_base"] or t["surface"]
        if t["pos1"] in WORD_POS and t["pos2"] != "固有名詞" and first.get(base, 0) > level and base != form and base not in index and base not in patterns:
            # UniDic can split the target differently in a sentence. Only
            # exempt the 万年 inside 万年筆, never another 万年 in the sentence.
            if len(t["surface"]) < len(form) and any(
                    s["start"] <= t["start"] and t["end"] <= s["end"]
                    for s in spans_lib.build_word_spans(text, {form: form}, tokens)):
                continue
            out[f"{base} (level {first[base]})"] = True
    return list(out)


def grammar_above(sentence, level):
    """The grammar points of a sentence that the learner meets after `level`, as "form (slug)". A verb such as 変える looks
    like a potential form to the detector; a point that the dictionary form of the word shows too is the word itself."""
    forms, _, _, taught = _at_level(level)
    linked = {s: forms[s] for s in sentence.get("vocabulary_slugs", []) if s in forms}
    jp = sentence["japanese"]
    spans = spans_lib.merge_spans(spans_lib.derive_spans(jp, linked), spans_lib.build_stem_spans(jp, linked))
    words, out = _all_forms(context.version("vocabulary")), []
    for start, form, slugs in check_grammar_pool.later_hits({"japanese": jp, "word_spans": spans}, taught):
        own = [linked[s["vocabulary_slug"]] for s in spans if s["start"] <= start < s["end"]]
        own += [t["orth_base"] for t in spans_lib.tokens_with_offsets(jp) if t["start"] <= start < t["end"] and t["orth_base"] in words
                and (t["pos1"] == "形容詞" or (t["pos1"], t["pos2"]) == ("動詞", "一般"))]
        if not any(m["slug"] in slugs for w in own for m in grammar_detect.detect(w, MAX_LEVEL)["matches"]):
            out.append(f"{form} ({'/'.join(sorted(slugs))})")
    if "potential" not in taught:
        out += [f"{verb} (potential)" for verb in _potential_forms(jp, words) if not any(verb in x for x in out)]
    return sorted(out)


def _example_word_violations(jp, slug, index, extra):
    # UniDic treats か所 as a single noun. Only the 所 (しょ) counter card
    # teaches that token, and 作業所 alone does not demonstrate a count.
    if slug == "v-sho":
        counts = re.findall(r"[何〇一二三四五六七八九十百千万0-9０-９]か所", jp)
        if not counts or len(counts) != jp.count("か所"):
            return ["所 without a count (use a number or 何 directly before か所)"]
        extra = extra | {"か所"}
    return level_check.find_violations(jp, index, extra)


def stored_problems(sentence, item, starters=()):
    """[(kind, why)] for one stored sentence of the word `item`; kind is "link", "word", "grammar" or "starter"."""
    jp, level = sentence["japanese"], item["level"]
    if item.get("starter_order"):
        why = starter_example_check(jp, item["starter_order"], list(starters))
        return [] if why == "ok" else [("starter", why)]
    forms, index, patterns, _ = _at_level(level)
    everything = _all_words(context.version("vocabulary"))
    slugs = sentence.get("vocabulary_slugs", [])
    late = list(dict.fromkeys([*(f"{everything[s]['primary_form']} (level {everything[s]['level']})" for s in slugs if s in everything and s not in forms),
                               *words_above(jp, item["primary_form"], level)]))
    unlinked = [] if late else _example_word_violations(jp, item.get("slug"), index, {item["primary_form"]} | patterns)
    return ([("link", f"links {s}, which left the list") for s in slugs if s not in everything]
            + [("word", f"uses {', '.join(late or unlinked)}")] * bool(late or unlinked)
            + [("grammar", f"uses {', '.join(above)}") for above in [grammar_above(sentence, level)] if above])


def split_set(item, entry, findings=(), starters=()):
    """(slots, replace) of the stored set: `slots` has None where a new sentence must come, `replace` is [(sentence, why)].
    The operator flags a whole set; a reviewer quotes one sentence. A quote that is in no sentence is about the whole set."""
    flagged = (entry or {}).get("_meta", {}).get("review_status") == "flagged_for_rewrite"
    sentences = (entry or {}).get("example_sentences") or []
    quoted = lambda f, s: any(reviews.plain(f["quote"]) in reviews.plain(s[k]) for k in ("japanese", "english"))  # noqa: E731
    slots, replace = [], []
    for s in sentences:
        why = [w for _, w in stored_problems(s, item, starters)]
        why += [f"{f['code']}: {f['quote']} -> {f['fix']}" for f in findings if quoted(f, s) or not any(quoted(f, x) for x in sentences)]
        why += ["the operator flagged this set"] * flagged
        slots.append(None if why else s)
        if why:
            replace.append((s, "; ".join(why)))
    return slots, replace


def with_stored(ctx, entry, findings=()):
    """`ctx` with the sentences of today: `kept` stay, and `replace` go."""
    place, starters = ctx["starter"] or (None, ())
    item = {"slug": ctx["slug"], "primary_form": ctx["form"], "level": ctx["level"], "starter_order": place}
    slots, replace = split_set(item, entry, findings, starters)
    return {**ctx, "slots": slots, "kept": [s for s in slots if s], "replace": replace}


def merge_kept(ctx, draft):
    """The whole set: the kept sentences at their place, and the new ones in the empty places, then at the end."""
    kept, new = ctx.get("kept", []), draft.get("example_sentences")
    if not kept or not isinstance(new, list):
        return draft
    same = {s["japanese"] for s in kept}
    new = [s for s in new if not (isinstance(s, dict) and s.get("japanese") in same)]
    rest = iter(new)
    out = [s or next(rest, None) for s in ctx["slots"]]
    return {**draft, "example_sentences": [s for s in out if s is not None] + list(rest)}


def compound_reading_error(annotated, form, readings):
    """Check standalone kanji compounds against all readings on the card.
    A longer compound may change the sound (不足 in 運動不足), and a single
    character may be a counter or an inflected stem. Leave those to context.
    """
    if not readings or not re.fullmatch(r"[一-鿿々]{2,}", form):
        return None
    for run in re.findall(r"(?:[一-鿿々]+\[[^\]]+\])+", annotated):
        if furigana_lib.strip_furigana(run) != form:
            continue
        actual = "".join(re.findall(r"\[([^\]]+)\]", run))
        if actual not in readings:
            return f"{form} reads {actual}, expected {' or '.join(readings)}. Use a clear standalone example."
    return None


def validate_draft(kind, slug, draft, ctx=None):
    """List of error strings; empty means the draft passes the gate. A sentence of ctx["kept"] was judged before."""
    ctx = ctx or example_context.item_context(kind, slug)
    starter = ctx.get("starter")

    sentences = draft.get("example_sentences")
    if not isinstance(sentences, list) or not sentences:
        return ["missing or empty field example_sentences"]

    errors = []
    lo, hi = STARTER_COUNT_BOUNDS if starter else SENTENCE_COUNT_BOUNDS
    if not lo <= len(sentences) <= hi:
        errors.append(f"expected {lo}-{hi} example sentences, got {len(sentences)}")

    target_label = ctx["form"]
    known_readings = furigana_lib.example_readings(_known_readings(), target_label, ctx.get("reading"))

    texts = [s.get("japanese") for s in sentences if isinstance(s, dict)]
    errors += [f"the set has this sentence twice: {t}" for t in dict.fromkeys(texts) if texts.count(t) > 1]
    for i, sentence in enumerate(sentences):
        if sentence in ctx.get("kept", []):
            continue
        structural = _sentence_structural_errors(i, sentence, STARTER_MIN_LEN if starter else None)
        errors += structural
        if structural:
            continue
        jp = sentence["japanese"].strip()

        # 2. target presence
        if not _contains_target(jp, ctx):
            errors.append(
                f"example_sentences[{i}] never uses the target 「{target_label}」"
            )

        # 3. slug references
        unknown = [s for s in sentence.get("vocabulary_slugs", [])
                   if s not in ctx["allowed_slugs"]]
        if unknown:
            errors.append(
                f"example_sentences[{i}] references vocab outside the allowed list: {unknown}"
            )

        if starter:
            why = starter_example_check(jp, *starter)
            if why != "ok":
                errors.append(f"example_sentences[{i}] ({jp}): {why}")
            continue

        # 4. level-check
        above = grammar_above(sentence, ctx["level"])
        if above:
            errors.append(f"example_sentences[{i}] ({jp}): grammar above level {ctx['level']}: {', '.join(above)}")
        late = words_above(jp, ctx["form"], ctx["level"])
        if late:
            errors.append(f"example_sentences[{i}] ({jp}): words above level {ctx['level']}: {', '.join(late)}")
        violations = _example_word_violations(jp, slug, ctx["allowed_index"], ctx["extra_allowed"])
        if violations:
            errors.append(
                f"example_sentences[{i}] ({jp}): out-of-level words: {', '.join(violations)}"
            )

        # 5. furigana must annotate cleanly — a rejection, not a pass-through
        if any(furigana_lib.is_kanji(ch) for ch in jp):
            suffix = ctx.get("target_suffix")
            annotated = furigana_lib.annotate_sentence(
                jp, known_readings, target_suffix=suffix, target_compound=ctx.get("target_compound"))
            if annotated is None:
                errors.append(
                    f"example_sentences[{i}] ({jp}): furigana annotation failed "
                    "(tokenizer round-trip)"
                )
            elif suffix and f"{target_label}[" in annotated and suffix not in annotated:
                errors.append(f"example_sentences[{i}] ({jp}): expected the suffix {suffix}, got {annotated}")
            elif problem := compound_reading_error(annotated, target_label, ctx.get("target_readings")):
                errors.append(f"example_sentences[{i}] ({jp}): {problem}")

    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--level", type=int, required=True, help="ladder level, 1-60")
    parser.add_argument("--type", dest="kind", choices=["vocab"], required=True)
    args = parser.parse_args()

    level_dir = os.path.join(DRAFTS_DIR, context.level_dir(args.level), args.kind)
    if not os.path.isdir(level_dir):
        raise SystemExit(f"no drafts at {level_dir}")
    failed = 0
    for name in sorted(os.listdir(level_dir)):
        if not name.endswith(".json") or name == "requests-preview.json":
            continue
        with open(os.path.join(level_dir, name), encoding="utf-8") as f:
            record = json.load(f)
        if not isinstance(record, dict) or not record.get("tool_input"):
            continue
        errors = validate_draft(args.kind, record["slug"], record["tool_input"])
        print(f"{'PASS' if not errors else 'FAIL'} {record['slug']}")
        for e in errors:
            print(f"  - {e}")
        failed += bool(errors)
    raise SystemExit(1 if failed else 0)


if __name__ == "__main__":
    main()

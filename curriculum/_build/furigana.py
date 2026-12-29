# -*- coding: utf-8 -*-
"""Furigana generation: JmdictFurigana bracket-notation annotation.

Converts plain Japanese strings into the JmdictFurigana bracket format
(`私[わたし]は学生[がくせい]です。`) used throughout the app — see
docs/content/furigana-support-plan.md ground rule 1.

Two entry points:
  annotate_word(form, reading)   -- exact dictionary lookup, for vocabulary
                                     primary_form (reading is already known).
  annotate_sentence(text)        -- tokenizes with fugashi/unidic and looks
                                     up (or falls back for) each token, for
                                     example sentences and reading passages.

Both return None (never raise, never guess wrong) when an annotation can't
be produced or would fail the round-trip invariant that stripping the
brackets must reproduce the input exactly.
"""

import functools
import os
import re
import unicodedata

from wordlist import counters

BUILD_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_PATH = os.path.join(BUILD_DIR, "data", "JmdictFurigana.txt")

_KANJI_RE = re.compile(r"[一-鿿]")
_KANA_RE = re.compile(r"[぀-ヿ]")


def is_kanji(ch):
    return bool(_KANJI_RE.match(ch))


def is_kana(ch):
    return bool(_KANA_RE.match(ch))


def katakana_to_hiragana(text):
    out = []
    for ch in text:
        code = ord(ch)
        if 0x30A1 <= code <= 0x30F6:
            out.append(chr(code - 0x60))
        else:
            out.append(ch)
    return "".join(out)


def strip_furigana(annotated):
    """Mirrors scripts/validate-schema.ts stripFurigana — must stay in sync."""
    return re.sub(r"\[[^\[\]]*]", "", annotated)


def _parse_segments(segments):
    spans = []
    for part in segments.split(";"):
        if not part:
            continue
        idx_part, kana = part.split(":", 1)
        if "-" in idx_part:
            start_s, end_s = idx_part.split("-")
            start, end = int(start_s), int(end_s)
        else:
            start = end = int(idx_part)
        spans.append((start, end, kana))
    spans.sort(key=lambda s: s[0])
    return spans


def _to_bracket_notation(word, spans):
    result = []
    pos = 0
    for start, end, kana in spans:
        result.append(word[pos:start])
        result.append(word[start:end + 1])
        result.append(f"[{kana}]")
        pos = end + 1
    result.append(word[pos:])
    return "".join(result)


@functools.lru_cache(maxsize=1)
def _load_dataset():
    """Two indexes over JmdictFurigana.

    `by_word_reading` — {(word, reading): notation}, and the only one the
    annotator's main path uses. A reading is settled from context first and
    then looked up, because JmdictFurigana lists *every* reading a word has:
    a surface-keyed lookup resolves to whichever line sorts first rather than
    the one this sentence means (来 → 来[らい], never 来[き]).

    `primary_by_word` — {word: notation} for the first line per word, which is
    JMdict's primary reading. Safe only where context has already been shown
    to produce a reading that cannot be right — `_suffix_compound_notation`
    and `_split_compound_notation`, each of which establishes that first.
    """
    by_word_reading = {}
    primary_by_word = {}
    if not os.path.exists(DATASET_PATH):
        raise FileNotFoundError(
            f"JmdictFurigana dataset not found at {DATASET_PATH}. "
            "Run curriculum/_build/fetch_furigana_dataset.sh first."
        )
    with open(DATASET_PATH, "r", encoding="utf-8-sig") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line or "|" not in line:
                continue
            parts = line.split("|")
            if len(parts) != 3:
                continue
            word, reading, segments = parts
            spans = _parse_segments(segments)
            notation = _to_bracket_notation(word, spans)
            key = (word, reading)
            if key not in by_word_reading:
                by_word_reading[key] = notation
            if word not in primary_by_word:
                primary_by_word[word] = notation
    return by_word_reading, primary_by_word


def annotate_word(form, reading):
    """Exact (form, reading) lookup for vocabulary primary_form, falling back
    to tokenized annotation for compound/conjugated forms not in the
    dictionary as a whole string (e.g. suru-verbs like 勉強する, potential
    forms like 買える) — each piece (勉強, する) is looked up individually,
    same as annotate_sentence. No further guessing: a wrong reading is worse
    than no furigana for a curated word list."""
    if not reading:
        return None
    by_word_reading, _primary = _load_dataset()
    notation = by_word_reading.get((form, reading))
    if notation is not None and strip_furigana(notation) == form:
        return notation
    return annotate_sentence(form, {form: reading})


_TAGGER = None


def get_tagger():
    """Public accessor for the shared fugashi/unidic tagger. Phase 2 tooling
    (generate_content/level_check.py) must level-check with the *same*
    tokenizer that produces shipped furigana — see the "one tokenizer, not
    two" rule in docs/content/content-pipeline-plan.md."""
    return _get_tagger()


def _get_tagger():
    global _TAGGER
    if _TAGGER is None:
        import fugashi

        _TAGGER = fugashi.Tagger()
    return _TAGGER


def _token_reading(token):
    feature = token.feature
    kana = getattr(feature, "kana", None) or getattr(feature, "pron", None)
    if not kana or kana == "*":
        return None
    return katakana_to_hiragana(kana)


def _fused_to_previous(tokens, i, primary_by_word):
    """Whether `tokens[i]` is a suffix genuinely bound to the token before it.

    unidic tags a suffix from its own lemma rather than from context, so an
    ordinary noun gets mislabelled when it happens to follow a counter: in
    三回犬と歩きます it calls 犬 a suffix and reads it けん. Requiring the pair
    to be a compound the dictionary actually knows keeps the real cases
    (日本人, 三人, 何冊) and drops the accidents — 回犬 is not a word.
    """
    if i == 0 or getattr(tokens[i].feature, "pos1", None) != "接尾辞":
        return False
    return (tokens[i - 1].surface + tokens[i].surface) in primary_by_word


#: 何 is なん before these particles, before です, だ and their forms, and before a counter. In all other places it is なに.
_NAN_BEFORE = frozenset({"と", "の", "で", "て", "って", "なん"})

_THIS_PERSON = frozenset({"この", "その", "あの", "どの"})


def _known_reading(tokens, i, known_readings, primary_by_word):
    """The curriculum's own reading for this token, where it legitimately wins.

    `known_readings` is keyed by surface alone, so left unchecked it hijacks
    any token that looks like a vocabulary entry regardless of what the token
    actually is. Two exclusions keep it to the case it exists for — 私 → わたし
    rather than unidic's isolated-form わたくし — and leave the rest to the
    tokenizer, which reads its tokens in context:

      * a suffix fused into a compound is not the word the curriculum teaches
        (the 人 of 日本人 is じん, not the noun ひと)
      * either half of a numeral compound is read as part of that compound,
        and those readings are irregular: 三日 is みっか, not the taught
        さん + ひ; the 日 of 一日中 is にち; 十日 とおか; 一本 いっぽん

    unidic tags some counters as ordinary nouns rather than as suffixes — the
    時 of 何時 is 普通名詞 — so the suffix test alone lets the curriculum's
    isolated reading through and 何時 ships as なにじ. Requiring the pair to be
    a compound the dictionary knows is the same test `_fused_to_previous` uses
    on the other side of the numeral, and it leaves a numeral that merely
    precedes an unrelated noun (何を食べましたか) with its taught reading.
    """
    feature = tokens[i].feature
    if _fused_to_previous(tokens, i, primary_by_word):
        return None
    # 中 in 中学校 is the prefix ちゅう. The standalone noun 中 is なか.
    if getattr(feature, "pos1", None) == "接頭辞" and i + 1 < len(tokens):
        if tokens[i].surface + tokens[i + 1].surface in primary_by_word:
            return None
    if getattr(feature, "pos2", None) == "数詞" and i + 1 < len(tokens):
        if getattr(tokens[i + 1].feature, "pos1", None) == "接尾辞":
            return None
        if (tokens[i].surface + tokens[i + 1].surface) in primary_by_word:
            return None
    if i > 0 and getattr(tokens[i - 1].feature, "pos2", None) == "数詞":
        return None
    # 来 of 来ました is a form of 来る, not the taught 来 (らい).
    if getattr(feature, "orthBase", None) not in (None, "*", tokens[i].surface):
        return None
    after = tokens[i + 1].surface if i + 1 < len(tokens) else None
    if tokens[i].surface == "何" and len(tokens) > 1:
        is_nan = getattr(feature, "pos2", None) == "数詞" or after in _NAN_BEFORE or (
            after and getattr(tokens[i + 1].feature, "pos1", None) == "助動詞")
        return "なん" if is_nan else "なに"
    # あの方は先生です is a person (かた); その方がいい compares two things (ほう).
    if tokens[i].surface == "方" and i > 0 and tokens[i - 1].surface in _THIS_PERSON and after != "が":
        return "かた"
    return known_readings.get(tokens[i].surface)


def _counter_notation(number, counter, host_reading, suffix_reading):
    """Fill dictionary gaps from the reviewed counter table. Split only
    when one side keeps its reading, as in 十冊 or 三匹."""
    if not host_reading or not suffix_reading:
        return None
    if len(number) != 1 or len(counter) != 1 or not is_kanji(number) or not is_kanji(counter):
        return None
    choices = counters.readings(counters.parse_number(number), counter)
    if not choices or any(r.kind != "change" or r.text == host_reading + suffix_reading for r in choices):
        return None
    reading = choices[0].text
    if reading.endswith(suffix_reading):
        return f"{number}[{reading.removesuffix(suffix_reading)}]{counter}[{suffix_reading}]"
    if reading.startswith(host_reading):
        return f"{number}[{host_reading}]{counter}[{reading.removeprefix(host_reading)}]"
    return None


def _suffix_compound_notation(tokens, i, by_word_reading, primary_by_word):
    """Notation for a word fused to a suffix, where the tokenizer can't win.

    unidic reads a host and its suffix as two independent lemmas and does not
    model the sound change between them: 一 + 本 comes back イチ + ポン though
    一本 is いっぽん, 四 + つ comes back ヨン + ツ though 四つ is よっつ, and
    日本 + 人 comes back ニッポン + ニン though 日本人 is にほんじん. Neither
    `pron` nor `kanaBase` carries the fused form, so there is nothing better
    to read off the tokens themselves.

    The tell is that the composed reading is not one JmdictFurigana lists for
    the compound at all — the tokenizer glued two readings together and made a
    non-word. Only then is the dictionary's primary reading taken for the
    pair, which also gets the segmentation right (一[いっ]本[ぽん]).

    Returns None whenever the composed reading *is* a real reading of the
    compound, so anything genuinely ambiguous keeps what context chose. The
    lexicalised compounds never reach here at all — unidic emits 一人 and 二人
    as single tokens.
    """
    if i + 1 >= len(tokens):
        return None
    host, suffix = tokens[i], tokens[i + 1]
    if getattr(suffix.feature, "pos1", None) != "接尾辞":
        # UniDic also tags the counters 回 and 階 as ordinary nouns. The
        # table allows both じっかい and じゅっかい for 十回. Other nouns
        # such as 分 can change meaning (minutes or fractions).
        if (getattr(host.feature, "pos2", None) == "数詞"
                and suffix.surface in ("回", "階") and _token_reading(suffix) == "かい"):
            return _counter_notation(host.surface, suffix.surface, _token_reading(host), "かい")
        return None
    # Don't read 日中 inside 一日中 as a separate dictionary word. A final
    # digit can still undergo a counter sound change (九十 + 八 + 歳).
    after_number = i > 0 and getattr(tokens[i - 1].feature, "pos2", None) == "数詞"
    if after_number and host.surface not in counters.DIGIT:
        return None

    host_reading = _token_reading(host)
    suffix_reading = _token_reading(suffix)
    if host_reading is None or suffix_reading is None:
        return None

    compound = host.surface + suffix.surface
    if (compound, host_reading + suffix_reading) in by_word_reading:
        return None

    notation = primary_by_word.get(compound)
    if notation is None and getattr(host.feature, "pos2", None) == "数詞":
        return _counter_notation(host.surface, suffix.surface, host_reading, suffix_reading)
    if after_number or notation is None or strip_furigana(notation) != compound:
        return None
    return notation


def _devoiced(reading):
    """`reading` with every dakuten and handakuten removed (びょう -> ひょう).

    NFD splits a voiced kana into its base plus a combining mark, so dropping
    the two marks is the whole operation and it covers katakana for free."""
    return (unicodedata.normalize("NFD", reading)
            .replace("゙", "").replace("゚", ""))


@functools.lru_cache(maxsize=1)
def _readings_by_word():
    """{form: frozenset(readings)} — how many readings the dictionary lists.

    The count is the safety guard for `_split_compound_notation`: a form the
    dictionary reads exactly one way cannot be the ambiguous case."""
    by_word_reading, _primary = _load_dataset()
    acc = {}
    for form, reading in by_word_reading:
        acc.setdefault(form, set()).add(reading)
    return {form: frozenset(rs) for form, rs in acc.items()}


def _solid_compound(text):
    """Whether `text` is kanji throughout — ヶ counts, as the 一ヶ月 kind of
    counter is written that way and behaves as one solid word.

    Okurigana inside a span is the tell that the two halves are separate words
    that happen to sit next to each other, not one compound the tokenizer
    broke: 日 + 待ち is a passage saying "waits for the day", and 日待ち, the
    folk vigil the dictionary knows, is not what is on the page."""
    return all(is_kanji(ch) or ch == "ヶ" for ch in text)


def _split_compound_notation(tokens, i, primary_by_word, target_compound=None, known_readings=None):
    """Notation for a compound the tokenizer broke and then misread.

    `_suffix_compound_notation` handles this failure when unidic tags the
    second half 接尾辞. It does not when both halves are plain nouns: 月曜日
    comes back as 月曜 + 日 and unidic reads that 日 from its own lemma, ひ,
    though the compound is げつようび. The dictionary had the right reading all
    along — nothing was consulting it for a noun+noun pair.

    Guards, in the order they matter:

      * every token in the span must carry kanji, so a following particle
        cannot be swallowed (今日 + は is not the greeting 今日は こんにちは)
      * unless a vocabulary card supplies the reading of its own compound,
        or two spellings give the duration suffix じゅう, the dictionary
        must list **exactly one** reading for the compound.
        This is the load-bearing one. 三分 is both さんぷん (three minutes) and
        さんぶん (a third); its primary is さんぶん, and forcing that onto a
        passage about three minutes would replace a wrong reading with another
        wrong reading. 十分, 三十分, 四時, 日本人, 一昨日 and 二十歳 are held
        back the same way, and `suspect_compound_readings` reports them for a
        person instead.
      * and then either the span is solid kanji (`_solid_compound`), or the two
        readings differ only by voicing. One reading and no okurigana is
        already strong evidence of a broken compound, which is what lets the
        counters through — 九時 くじ, 七時 しちじ, 二日 ふつか, 外国人
        がいこくじん. The voicing test additionally admits the rare compound
        that does carry kana, without admitting 日待ち, whose reading here
        (かまち) is a different mora, not a sound change.

    Returns (notation, tokens_consumed), or (None, 0).
    """
    readings_by_word = _readings_by_word()
    # 生年月日 can arrive as four nouns. Repair the whole word before a
    # taught reading of 生 (なま) can win over the token's せい.
    for span_len in (4, 3, 2):
        if i + span_len > len(tokens):
            continue
        span = tokens[i:i + span_len]
        if not all(any(is_kanji(ch) for ch in t.surface) for t in span):
            continue
        compound = "".join(t.surface for t in span)
        readings = readings_by_word.get(compound)
        if not readings:
            continue
        # In 一日中 the dictionary lists じゅう and its spelling variant
        # ぢゅう. Only use the duration reading for a suffix. In 一日中学校
        # the prefix 中 belongs to 中学校 instead.
        if len(readings) != 1:
            if span[-1].feature.pos1 == "接頭辞" or (i and tokens[i - 1].feature.pos2 == "数詞"):
                continue
            if target_compound and compound == target_compound[0]:
                # Even if the tokens agree now, annotating them one by one
                # can replace the 筆 of 万年筆 with its standalone reading ふで.
                parts = [_known_reading(tokens, i + j, known_readings or {}, primary_by_word)
                         or _token_reading(t) or "" for j, t in enumerate(span)]
                if "".join(parts) == target_compound[1]:
                    continue  # Preserve the existing segmentation, e.g. 二十[はつ]日[か].
                return target_compound[2], span_len
            if compound == "一日中" and span[-1].feature.pos1 == "接尾辞":
                return primary_by_word[compound], span_len
            continue
        parts = [_token_reading(t) for t in span]
        if any(part is None for part in parts):
            continue
        composed = "".join(parts)
        correct = next(iter(readings))
        if composed == correct:
            continue
        if not _solid_compound(compound) and _devoiced(composed) != _devoiced(correct):
            continue
        notation = primary_by_word.get(compound)
        if notation is None or strip_furigana(notation) != compound:
            continue
        return notation, span_len
    return None, 0


def suspect_compound_readings(text):
    """Spans that look like a compound the tokenizer read wrong — the detector.

    Reports only what `_split_compound_notation` does *not* already repair —
    the cases that need a person, because the reading the dictionary prefers is
    not certainly the reading the sentence means: 九時 read きゅうじ rather than
    くじ, 三分 read さんふん where the dictionary's primary さんぶん means "a
    third". Anything the repair handles is already right by the time a caller
    annotates, so flagging it would fail a passage that has nothing wrong.

    The gate calls this so a wrong reading fails a passage instead of shipping.
    Round-tripping is not enough on its own: brackets that strip back to the
    input are consistent, not correct.

    Returns [(compound, composed_reading, correct_notation)].
    """
    by_word_reading, primary_by_word = _load_dataset()
    tokens = list(_get_tagger()(text))
    found = []
    repaired_until = 0
    for i in range(len(tokens)):
        # Both repair paths, or the detector fails a passage that annotates
        # correctly: 日本人 has two dictionary readings so the split repair
        # holds off, but `_suffix_compound_notation` already gets it right.
        repaired, repaired_len = _split_compound_notation(tokens, i, primary_by_word)
        if repaired is None and _suffix_compound_notation(
            tokens, i, by_word_reading, primary_by_word
        ) is not None:
            repaired, repaired_len = True, 2
        if repaired is not None and i >= repaired_until:
            # Do not report an inner word such as 日中 in a repaired 一日中.
            repaired_until = i + repaired_len
        for span_len in (2, 3, 4):
            if i + span_len > len(tokens):
                continue
            if i + span_len <= repaired_until:
                continue
            span = tokens[i:i + span_len]
            if not all(any(is_kanji(ch) for ch in t.surface) for t in span):
                continue
            compound = "".join(t.surface for t in span)
            if compound not in primary_by_word:
                continue
            parts = [_token_reading(t) for t in span]
            if any(part is None for part in parts):
                continue
            composed = "".join(parts)
            if (compound, composed) in by_word_reading:
                continue
            notation = primary_by_word[compound]
            if strip_furigana(notation) != compound:
                continue
            found.append((compound, composed, notation))
    return found


def _surface_runs(surface):
    """`surface` split into ("kanji" | "kana" | "other", text) runs.

    々 and ヶ stay inside a kanji run, as they read as part of it (時々, 一ヶ月).
    "other" is punctuation the tokenizer kept inside a token (二、三), which
    has no sound in the reading."""
    runs = []
    for ch in surface:
        if is_kanji(ch) or ch in "々ヶ":
            kind = "kanji"
        elif is_kana(ch):
            kind = "kana"
        else:
            kind = "other"
        if runs and runs[-1][0] == kind:
            runs[-1] = (kind, runs[-1][1] + ch)
        else:
            runs.append((kind, ch))
    return runs


def _alignments(runs, reading):
    """Every way to give each kanji run a non-empty slice of `reading`, with
    the kana runs matching the reading literally. Yields one list of
    per-kanji-run readings per alignment."""
    if not runs:
        if not reading:
            yield []
        return
    kind, text = runs[0]
    if kind == "other":
        yield from _alignments(runs[1:], reading)
    elif kind == "kana":
        kana = katakana_to_hiragana(text)
        if reading.startswith(kana):
            yield from _alignments(runs[1:], reading[len(kana):])
    else:
        for cut in range(1, len(reading) + 1):
            for rest in _alignments(runs[1:], reading[cut:]):
                yield [reading[:cut]] + rest


def _fallback_annotate_token(surface, reading):
    """No dataset entry for this exact surface. Align the reading to each
    kanji run, using the kana inside the token as anchors, so 召し上がり gets
    召[め]し上[あ]がり rather than one bracket over the inner し.

    Where more than one alignment fits (二、三 read にさん could split as
    に/さん or にさ/ん), only the one whose every kanji run carries a reading
    the dictionary lists for it is taken. A token still ambiguous after that,
    or with no alignment at all, is left bare: no furigana is better than
    furigana over the wrong kanji."""
    runs = _surface_runs(surface)
    if not any(kind == "kanji" for kind, _text in runs):
        return surface

    candidates = list(_alignments(runs, katakana_to_hiragana(reading)))
    if len(candidates) > 1:
        readings_by_word = _readings_by_word()
        kanji_runs = [text for kind, text in runs if kind == "kanji"]
        candidates = [
            c for c in candidates
            if all(r in readings_by_word.get(run, ()) for run, r in zip(kanji_runs, c))
        ]
    if len(candidates) != 1:
        return surface

    readings = iter(candidates[0])
    return "".join(
        f"{text}[{next(readings)}]" if kind == "kanji" else text
        for kind, text in runs
    )


def example_readings(known_readings, form, reading):
    """Use the card's reading in its examples. 背 has separate noun cards for
    せ and せい. Other single kanji can be counters (人 in 人が五人いる)."""
    if reading and (len(form) > 1 or form == "背"):
        return {**(known_readings or {}), form: reading}
    return known_readings


def example_suffix(item):
    """The single-kanji suffix taught by this card, in bracket notation."""
    form = item.get("primary_form", "")
    if item.get("word_type") == "suffix" and len(form) == 1 and is_kanji(form):
        return item.get("furigana")
    return None


def example_compound(item):
    """A card can disambiguate its own split compound (一月, one month).
    Only use a dictionary reading, and only for a whole sequence of tokens.
    """
    form = item.get("primary_form", "")
    if len(form) < 2 or not _solid_compound(form):
        return None
    reading = next((a["answer_text"] for a in item.get("accepted_answers", [])
                    if a["answer_type"] == "reading"), None)
    notation = _load_dataset()[0].get((form, reading))
    if notation and strip_furigana(notation) == form:
        return form, reading, notation
    return None


def annotate_sentence(text, known_readings=None, *, target_suffix=None, target_compound=None):
    """Tokenizes `text` and annotates each kanji-bearing token, falling back
    to the tokenizer's own reading when a token isn't in the dataset. Returns
    None (never a wrong/partial result) if the round-trip invariant fails.

    `known_readings` is an optional {surface: reading} map (built from the
    curriculum's own vocab list — see generate.py) checked before the
    tokenizer's guess: unidic's default reading for a word in isolation
    (e.g. 私 -> わたくし) can differ from the reading the curriculum actually
    teaches for it (わたし), even when both are valid dictionary readings.
    See `_known_reading` for where that override stops applying.

    For vocabulary examples, a suffix card can confirm the tokenizer's
    reading even when the full compound has no dictionary entry. A compound
    card may select its own dictionary reading via example_compound.
    """
    by_word_reading, primary_by_word = _load_dataset()
    tagger = _get_tagger()
    known_readings = known_readings or {}

    tokens = list(tagger(text))
    pieces = []
    i = 0
    while i < len(tokens):
        token = tokens[i]
        surface = token.surface

        compound = _suffix_compound_notation(
            tokens, i, by_word_reading, primary_by_word
        )
        if compound is not None:
            pieces.append(compound)
            i += 2
            continue

        # The same repair where both halves are plain nouns and unidic read
        # the second from its own lemma: 月曜 + 日[ひ] for げつようび.
        rendaku, span_len = _split_compound_notation(tokens, i, primary_by_word, target_compound, known_readings)
        if rendaku is not None:
            pieces.append(rendaku)
            i += span_len
            continue

        index = i
        i += 1

        if not any(is_kanji(ch) for ch in surface):
            pieces.append(surface)
            continue

        reading = _token_reading(token)
        if reading is None:
            pieces.append(surface)
            continue

        # The reading is settled first, from context, and only then looked up:
        # many kanji are homographs (本 "ほん"/"もと", 彼 "かれ"/"あれ", 来
        # "らい"/"き"), so a surface-keyed lookup cannot be the tiebreaker.
        # The curriculum's own reading wins where it applies, otherwise the
        # tokenizer's reading of this token in this sentence.
        # In 安全上 the suffix card and tokenizer agree on じょう. A global
        # override for 上 would also change the noun in 机の上 in the same text.
        if (target_suffix and index > 0 and token.feature.pos1 == "接尾辞"
                and target_suffix == f"{surface}[{reading}]"):
            chosen = reading
        else:
            chosen = _known_reading(tokens, index, known_readings, primary_by_word) or reading

        # The dataset is consulted only for its *segmentation* (大[だい]学[がく]
        # rather than 大学[だいがく]); a miss costs granularity, not accuracy,
        # so the fallback keeps the same reading in one bracket.
        dataset_notation = by_word_reading.get((surface, chosen))
        if dataset_notation is not None:
            pieces.append(dataset_notation)
            continue

        pieces.append(_fallback_annotate_token(surface, chosen))

    annotated = "".join(pieces)
    if strip_furigana(annotated) != text:
        return None
    return annotated

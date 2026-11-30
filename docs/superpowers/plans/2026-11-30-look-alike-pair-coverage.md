# Look-alike Pair Coverage Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** More radicals and kanji show an "Easily confused with" section, starting with 口 (mouth) / 囗 (enclosure) / 日 (sun) and their kanji counterparts, by promoting reviewed candidate pairs into the look-alike dataset.

**Architecture:** No new schema or UI. `LookAlikeSection.tsx` already renders `visually_similar_slugs` on both radical and kanji details. That field is generated from `VISUALLY_SIMILAR_PAIRS` in `curriculum/_build/visually_similar.py`, so this work is content: review candidates, add confirmed pairs, regenerate, validate.

**Tech Stack:** Python (`curriculum/_build`, unittest), `generate.py`, `audit_shipped.py`, TypeScript `compile-curriculum` and `validate-schema`.

**Spec:** None written. This plan comes from a short conversation on 2026-11-29/30. Background: `docs/content/content-pipeline-plan.md` (R1.3 look-alike rows), and the header of `curriculum/_build/visually_similar.py`.

## Global Constraints

- Pairs are symmetric `("<kind>:<slug>", "<kind>:<slug>")` tuples, kind is `radical` or `kanji`. A radical and a kanji can share a slug, so the kind prefix is mandatory.
- Never add a pair the derivation report has not surfaced or a reviewer has not confirmed (rule in the header of `visually_similar.py`). Task 1 is that review and cannot be skipped.
- No self-pairs and no duplicate pairs in either orientation (`build_similar_map` raises).
- Every ref must be a taught radical or kanji. `compile-curriculum` hard-fails otherwise.
- Do not edit `curriculum/radicals/items.json` or `curriculum/kanji/items.json` by hand. `generate.py` writes them, and CI fails if regenerating changes a committed file.
- Radical meaning and kanji meaning pairs that share a glyph (radical 口 and kanji 口) are not look-alikes of each other. Do not pair them.

## Review Focus

- Pair added in one orientation only: the symmetry check must still pass (the map builder makes both directions, the audit proves it).
- A pair whose ref does not exist, for example a typo like `radical:kunigame`: must fail loudly, not be dropped.
- Duplicate pair in reverse order (`A,B` and `B,A`): `build_similar_map` must reject it.
- Chip count on a heavily confused glyph such as 日: it may gain 5+ chips. The section should still render and wrap (`flex-wrap`), with no truncation.
- Mnemonic prose that already warns about the same look-alike: must not be contradicted by a new pair (see Open Questions).

## Open Questions (answer before or during Task 1)

1. Your message cut off after "and same with kanji if its not mentioned there. just". Which "there" did you mean: the mnemonic/description prose, or the "Easily confused with" section? This plan assumes the section. If it is the prose, add Task 5 below.
2. Scope. Coverage is 32 of 817 radicals and 42 of 2000 kanji, but the derive script only considers the taught N5+N4 set. Should this stay N5+N4, or should later levels be included? The plan assumes N5+N4 only.

## File Structure

- Modify `curriculum/_build/visually_similar.py`: add confirmed pairs to `VISUALLY_SIMILAR_PAIRS`.
- Create `curriculum/_build/test_visually_similar.py`: unittest for dataset shape and for the specific pairs added.
- Regenerated, never hand-edited: `curriculum/radicals/items.json`, `curriculum/kanji/items.json`, and the report `curriculum/_build/reports/visually-similar-candidates.md`.
- No mobile change. `mobile/src/components/learn/LookAlikeSection.tsx` is read-only context.

---

### Task 1: Review candidates and pick the pairs to add

**Files:**
- Read: `curriculum/_build/reports/visually-similar-candidates.md` (206 candidates, 154 unchecked)
- Create: `docs/superpowers/plans/2026-11-30-look-alike-pair-coverage-decisions.md` (the decision record)

**Interfaces:**
- Produces: a list of `(ref_a, ref_b)` tuples marked confirmed, each with a one-line reason. Task 2 consumes it.

- [ ] **Step 1: Regenerate the report so it is current**

Run (from `curriculum/_build`): `.venv/bin/python import/derive_visually_similar.py`
Expected: prints candidate and unresolved counts, rewrites the report with no unexpected diff.

- [ ] **Step 2: Decide each candidate for the 口 / 囗 / 日 family first**

Unchecked candidates from the report that touch this family. Confirm or reject each with a reason:
- radical `kuchi` 口 ↔ `hi-sun` 日
- radical `kuchihen` 口 ↔ `hi-sun` 日
- radical `kunigamae` 囗 ↔ `hi-sun` 日
- kanji `mouth` 口 ↔ `day` 日
- kanji `mouth` 口 ↔ `middle` 中, `five` 五, `up` 上, `old` 古 (weaker: likely reject 五/上/古, which share only a component or stroke class)

Already in the dataset and not to be re-added: `kuchi`↔`kunigamae`, `keigamae`↔`kunigamae`.

- [ ] **Step 3: Review the rest of the unchecked list**

Record a decision per row. Prefer pairs where a learner would answer one with the other's meaning. Reject pairs that only share a component (many `graph` rows, such as 姉/好, are related, not confusable). Write confirmed pairs and rejects (with reasons) into the decision record so the next regeneration does not reopen them.

- [ ] **Step 4: Get the reviewer's confirmation on the list**

A person who can read the glyphs signs off on the decision record. Nothing moves to Task 2 without it.

### Task 2: Add the confirmed pairs, with a dataset test

**Files:**
- Create: `curriculum/_build/test_visually_similar.py`
- Modify: `curriculum/_build/visually_similar.py` (append to `VISUALLY_SIMILAR_PAIRS`, grouped under the existing `# --- radical ↔ radical ---` and kanji comment headers, each line with a `# 口 / 日` style glyph comment like its neighbours)

**Interfaces:**
- Consumes: the confirmed list from Task 1.
- Produces: `VISUALLY_SIMILAR_PAIRS` extended. `build_similar_map() -> dict[str, list[str]]` is unchanged.

- [ ] **Step 1: Write the failing tests** in `test_visually_similar.py` (unittest, same header style as `test_levels.py`):
  - `test_map_is_symmetric`: for every `a` and each `b` in `build_similar_map()[a]`, `a in build_similar_map()[b]`.
  - `test_kuchi_lists_hi_sun`: `"radical:hi-sun" in build_similar_map()["radical:kuchi"]`.
  - `test_kanji_mouth_lists_day`: `"kanji:day" in build_similar_map()["kanji:mouth"]`.
  - `test_every_ref_resolves_to_a_taught_item`: load all slugs from `curriculum/radicals/items.json` and `curriculum/kanji/items.json` as `"<kind>:<slug>"`, assert every ref in the dataset is in that set.
  - Add one assertion per other pair confirmed in Task 1.

- [ ] **Step 2: Run to confirm the new-pair tests fail**

Run: `curriculum/_build/.venv/bin/python -m unittest curriculum/_build/test_visually_similar.py -v`
Expected: the pair tests FAIL, the symmetry and resolve tests PASS.

- [ ] **Step 3: Append the confirmed pairs** to `VISUALLY_SIMILAR_PAIRS` in `visually_similar.py`. Update the file's header comment only if the review rule or the derivation source changed.

- [ ] **Step 4: Run the tests to confirm they pass**

Run: same command as Step 2. Expected: all PASS.

- [ ] **Step 5: Commit**

```bash
git add curriculum/_build/visually_similar.py curriculum/_build/test_visually_similar.py docs/superpowers/plans/2026-11-30-look-alike-pair-coverage-decisions.md
git commit -m "content: add reviewed look-alike pairs (口/囗/日 family and others)"
```

### Task 3: Regenerate and validate the curriculum

**Files:**
- Regenerated: `curriculum/radicals/items.json`, `curriculum/kanji/items.json`, `curriculum/_build/reports/visually-similar-candidates.md`

- [ ] **Step 1: Regenerate**

Run:
```bash
curriculum/_build/.venv/bin/python curriculum/_build/generate.py
curriculum/_build/.venv/bin/python curriculum/_build/generate_deps.py
curriculum/_build/.venv/bin/python curriculum/_build/import/derive_visually_similar.py
```
Expected: `git diff --stat` shows only `visually_similar_slugs` additions in the two item files, plus the report's `[ ]` to `[x]` flips. Any other change means something unrelated drifted: stop and find out why.

- [ ] **Step 2: Run the symmetry audit**

Run: `curriculum/_build/.venv/bin/python curriculum/_build/generate_content/audit_shipped.py` (add `--level n5` or `--level n4` if the full run is too slow; check `--help` first).
Expected: no `ERROR` lines about `visually_similar_slugs`.

- [ ] **Step 3: Validate and compile**

Run: `npm run validate-schema && npm run compile-curriculum`
Expected: both exit 0. A dangling ref fails here.

- [ ] **Step 4: Run the existing suites that touch look-alikes**

Run: `npm test -- compile-curriculum` and, from `mobile/`, `npx jest src/data/curriculum/itemRepository.test.ts src/components/learn/RadicalDetail.test.tsx src/components/learn/KanjiDetail.test.tsx`
Expected: PASS.

- [ ] **Step 5: Commit the regenerated files**

```bash
git add curriculum/radicals/items.json curriculum/kanji/items.json curriculum/_build/reports/visually-similar-candidates.md
git commit -m "content: regenerate items with new visually_similar_slugs"
```

### Task 4: Check it in the app

- [ ] **Step 1: Launch the mobile app** (use the `run` skill, or `cd mobile && npx expo start`) and open the detail screens for radical 口, radical 囗, radical 日 and kanji 口.
Expected: each shows "Easily confused with", the new chips are present, and tapping one opens Compare with this item on the left.

- [ ] **Step 2: Check the busiest screen** (日): the chips wrap and nothing is clipped.

- [ ] **Step 3: Note any screen that still shows no section** in the PR description, so a missing pair can be told apart from a rendering bug.

### Task 5 (only if Open Question 1 means the prose)

Add look-alike warnings to the mnemonic or description text for radicals and kanji whose prose does not mention their partner. That is a different pipeline (`generate_mnemonics.py`, with `review_status` and possibly image-prompt coupling for radicals), and the audit plus the pair data already feed `mnemonic_context.py`. Scope it as its own plan once the question is answered. Do not edit `mnemonic_text` by hand.

---

## Self-Review Notes

- Spec coverage: 口/囗 example (Task 1 Step 2, Task 2 tests), kanji counterparts (kanji `mouth` ↔ `day`), "if not mentioned" (Open Question 1, Task 5).
- Not planned on purpose: new UI, a new schema field, auto-generating pairs without review.
- Commands marked "check `--help` first" or "adjust" were not run while writing this plan. Confirm them in Task 3.

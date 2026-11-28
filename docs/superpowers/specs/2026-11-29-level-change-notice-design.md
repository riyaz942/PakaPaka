# Level-change notice for returning learners (short design)

Status: approved by the operator in conversation, 2026-11-29. Size: small change.

## Intent and why

Returning learners studied on the JLPT structure (N5 / N4). The app now uses 60 numbered levels
in a WaniKani-style order (radical → kanji → vocabulary, with grammar and reading passages in every
level). A returning learner who opens Home must be told once, so the new Home does not surprise them.
New learners never knew the old structure, so they do not get the notice.

## Goals

- One modal on Home, shown once per device, only to a learner converted from the JLPT version.
- The modal says: JLPT levels are gone; levels are numbered 1–{max}; each level has radicals, kanji,
  vocabulary, grammar and reading; JLPT stays as a guide, with the level ranges, e.g. "Levels 1–16 ≈ N5,
  17–22 ≈ N4, 23+ beyond N4"; every item shows its level and JLPT range; and the learner's new
  starting level.
- Item detail header shows the JLPT range next to the level: "Level 7 · N5 range" (level beyond the
  last row shows "Beyond N4").

## Non-goals and anti-goals

- No new database column, table or migration. No server change. No change to the level rules.
- No JLPT value in app logic. JLPT stays display text (ladder spec §7.5).
- Never show the modal to a new learner, and never a second time after dismiss.

## Approaches considered

1. **Mark during the JLPT conversion (chosen).** `convertJlptPreference` already runs once per
   old-shape learner (start-up, backup restore, sync pull) and only does work when `active_level` is
   missing. It writes `level_change_notice = 'pending'` there, but only when onboarding is already
   completed. A new install also takes that branch at its first start-up (it sets level 1), with
   onboarding not completed, so it is skipped. Small, and no new "is this user returning" rule.
2. Show to everyone with onboarding done and no "seen" flag, and set the flag at the end of onboarding
   for new users. Rejected: more code, and a new learner who leaves onboarding half way can see the
   wrong message.

## Design

- **Storage:** new key `level_change_notice` in `user_preferences` (`PREFERENCE_KEYS`), values
  `'pending'` | `'seen'`. Device only: add it to the device-only list in `core/sync/syncTables.ts`
  (same place as `last_level_card_shown`). Add repository getters/setters in
  `data/user/preferencesRepository.ts`.
- **Write point:** in the `active_level`-missing branch of `convertJlptPreference`, after the level is
  set, write `'pending'` when `isOnboardingCompleted(userDb)` is true and the key is not already
  `'seen'`. A new install (onboarding not completed) writes nothing. The branch where `active_level`
  is already set never writes it. The call stays idempotent.
- **Show point:** Home (`app/(tabs)/dashboard.tsx`). When the key is `'pending'` and Home has loaded,
  show the modal. Dismiss writes `'seen'`.
- **Numbers:** the ranges, the top level number and the learner's start level are read at run time
  from `getJlptEquivalence(curriculumDb)`, `getMaxLevel(curriculumDb)` and `getActiveLevel(userDb)`.
  The copy says "levels 1–{max}", not a fixed "60" (content before release may stop below 60). Do not hard-code. Today's rows are
  N5 = 1–16 and N4 = 17–22 (`curriculum/_build/ladder.json`), so 23+ is "Beyond N4".
- **Range text:** a pure helper in `core/level/` builds the lines from the rows, so the modal and tests
  share it. Reuse `jlptLabelForLevel` for single levels.
- **Item header:** `components/learn/ItemDetailHeaderBar.tsx` gets the JLPT label from
  `jlptLabelForLevel` and the equivalence rows.
- **Copy and style:** plain, short; semantic NativeWind tokens; follow the existing Home card and
  modal patterns; a11y labels (lint blocks merge otherwise).

## Tests

- Conversion writes `'pending'` for an old-shape user (onboarding completed, `active_level` missing),
  and not for a new install (onboarding not completed) or a user with `active_level` set.
- Home shows the modal on `'pending'`, hides it after dismiss, never shows it with no key.
- Range helper: today's rows, a level inside N5, N4, and beyond.
- Item header shows "Level 7 · N5 range" and "Beyond N4".

## Left to the builder

Exact copy, modal component choice, and where the equivalence rows are loaded for the item header.
Update `docs/working-history.md` when done.

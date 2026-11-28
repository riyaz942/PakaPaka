# Level-change notice Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Show a returning learner one "levels have changed" modal on Home, and show the JLPT range next to the level on every item page.

**Architecture:** `convertJlptPreference` writes a device-only `level_change_notice = 'pending'` preference for a converted returning learner. Home reads it with `getPreference` (as it does for `last_level_card_shown`), shows a new `LevelChangeNotice` modal, and writes `'seen'` on dismiss. Numbers come from the curriculum at run time. No migration, no new column.

**Tech Stack:** Expo / React Native, NativeWind semantic tokens, expo-sqlite (mocked in Jest), Jest + Testing Library. Commands run in `mobile/`.

**Spec:** `docs/superpowers/specs/2026-11-29-level-change-notice-design.md`

## Global Constraints

- No new table, column or migration. The key lives in `user_preferences`.
- No JLPT value in app logic: JLPT is display text only, from `getJlptEquivalence` and `jlptLabelForLevel` (`core/level/jlptLabel.ts`).
- Device-only key: add it to the device-only list in `core/sync/syncTables.ts` (next to `PREFERENCE_KEYS.lastLevelCardShown`).
- Never hard-code ranges or the top level. Today's rows are N5 = 1–16, N4 = 17–22 (`curriculum/_build/ladder.json`); a level beyond the last row is "Beyond N4".
- Styling: semantic NativeWind tokens only, no raw hex. a11y lint blocks merge: every Pressable needs role and label.
- A failed preference write on dismiss must not throw (copy `dismissLevelUp` in `dashboard.tsx`).
- Do not commit unless the operator asks. The "Commit" steps below are for when they do.

## Review Focus

- Brand-new install: first start-up takes the `active_level`-missing branch with onboarding not completed → must write no notice (Task 1).
- Returning learner who already has completed levels: Home would show the level-up card too → the notice goes first, never two modals at once (Task 4).
- Content shorter than the JLPT rows (max level 20, N4 row ends at 22) → range text clamps to the max level; a row that starts above it is dropped (Task 2).
- No JLPT rows at all → the modal still opens, without range lines (Tasks 2 and 4).
- Notice already `'seen'`, then a restore or sync pull runs the conversion again → must not become `'pending'` again (Task 1).
- Dismiss write throws → the modal closes for this visit and Home does not crash (Task 4).

---

### Task 1: Preference key and conversion write

**Files:**
- Modify: `mobile/src/data/user/preferencesRepository.ts` (add to `PREFERENCE_KEYS`)
- Modify: `mobile/src/core/sync/syncTables.ts:279` (device-only list)
- Modify: `mobile/src/data/level/convertJlptPreference.ts` (the `active_level`-missing branch)
- Test: `mobile/src/data/level/convertJlptPreference.test.ts`

**Interfaces:**
- Produces: `PREFERENCE_KEYS.levelChangeNotice = 'level_change_notice'`; values `'pending'` | `'seen'`; read and written with `getPreference` / `setPreference`.

- [ ] **Step 1: Write the failing tests** in the `convertJlptPreference` describe, using the file's `setup()`, and `setOnboardingCompleted` / `setPreference` from `preferencesRepository`:
  - `'marks the notice pending for a returning learner (onboarding completed, no active level)'`: complete onboarding, store `starting_jlpt_level = 'N5'`, convert → `getPreference(userDb, PREFERENCE_KEYS.levelChangeNotice)` is `'pending'`.
  - `'writes no notice for a new install (onboarding not completed)'`: convert on the bare setup → the preference is `null`.
  - `'writes no notice when active_level is already set'`: `setActiveLevel(userDb, 3)`, complete onboarding, convert → `null`.
  - `'does not set the notice pending again once it is seen'`: complete onboarding, set the key to `'seen'`, convert → still `'seen'`.
- [ ] **Step 2: Run** `npx jest src/data/level/convertJlptPreference.test.ts` → the four new tests FAIL (`levelChangeNotice` is undefined).
- [ ] **Step 3: Implement.** Add `levelChangeNotice: 'level_change_notice'` to `PREFERENCE_KEYS` with a doc comment ("Returning-learner notice: 'pending' until the Home modal is dismissed, then 'seen'. Device only."). Add the key to the device-only list with a one-line comment. In `convertJlptPreference`, in the `active_level`-missing branch, write `'pending'` when `isOnboardingCompleted(userDb)` is true and the stored value is not `'seen'`. Place the write **before** `setActiveLevel`, so a failure leaves `active_level` missing and a later call repairs it (the file's write-order rule). Update the function's doc comment with the new rule.
- [ ] **Step 4: Run** the same file → PASS. Run `npx jest src/core/sync` → PASS (if a test lists the device-only keys, add the new key to it).
- [ ] **Step 5: Commit** `feat(level): mark a converted returning learner for the level-change notice`

### Task 2: Range text helper

**Files:**
- Create: `mobile/src/core/level/jlptRangeLines.ts`
- Test: `mobile/src/core/level/jlptRangeLines.test.ts`

**Interfaces:**
- Consumes: `JlptEquivalenceRow` from `@/data/curriculum/levelRepository`.
- Produces: `jlptRangeLines(rows: readonly JlptEquivalenceRow[], maxLevel: number): string[]`

- [ ] **Step 1: Write the failing tests** with rows N5 = 1–16, N4 = 17–22:
  - `maxLevel 60` → `['Levels 1–16: N5 range', 'Levels 17–22: N4 range', 'Levels 23–60: beyond N4']`
  - `maxLevel 20` → `['Levels 1–16: N5 range', 'Levels 17–20: N4 range']` (clamped, no beyond line)
  - `maxLevel 10` → `['Levels 1–10: N5 range']` (the N4 row is dropped)
  - `maxLevel 23` → last line is `'Level 23: beyond N4'` (a single level uses "Level", not "Levels")
  - `rows = []` → `[]`
- [ ] **Step 2: Run** `npx jest src/core/level/jlptRangeLines.test.ts` → FAIL (module missing).
- [ ] **Step 3: Implement** the function. Lines use an en dash. Rows are used in the order given. Doc comment: display text only.
- [ ] **Step 4: Run** → PASS.
- [ ] **Step 5: Commit** `feat(level): JLPT range lines for the level-change notice`

### Task 3: JLPT range on the item header

**Files:**
- Modify: `mobile/src/data/hooks/useItemHeaderMeta.ts`
- Modify: `mobile/src/components/learn/ItemDetailHeaderBar.tsx`
- Test: `mobile/src/components/learn/ItemDetailHeaderBar.test.tsx`

**Interfaces:**
- Consumes: `getJlptEquivalence(curriculumDb)` from `@/data/curriculum/levelRepository`, `jlptLabelForLevel(rows, level)`.
- Produces: `ItemHeaderMeta` gains `jlptLabel: string | null` (null while `level` is null).

- [ ] **Step 1: Write the failing tests.** Update `'names the type, the level and the SRS stage'`: `mockMeta` gains `jlptLabel: 'N5 range'`; expect `getByText('Level 7 · N5 range')` and `getByLabelText('Level 7, N5 range')`; **delete** the line `expect(screen.queryByText(/N[1-5]/)).toBeNull()` (it asserts the old behavior). Add `'shows Beyond N4 for a later level'` (`level: 30`, `jlptLabel: 'Beyond N4'` → text `'Level 30 · Beyond N4'`). Every other `mockMeta` literal gains `jlptLabel: null`.
- [ ] **Step 2: Run** `npx jest src/components/learn/ItemDetailHeaderBar.test.tsx` → FAIL.
- [ ] **Step 3: Implement.** In the hook, compute `jlptLabel` inside the existing `useMemo` from `getJlptEquivalence(curriculumDb)` and `jlptLabelForLevel`; `null` when there is no item. In the bar, the badge text becomes `Level ${level} · ${jlptLabel}` and the `accessibilityLabel` becomes `Level ${level}, ${jlptLabel}`. When `jlptLabel` is null, keep today's `Level ${level}`. Update the two doc comments that say the bar carries only "Level 7". If `useItemHeaderMeta` has its own test (`ls src/data/hooks | grep useItemHeaderMeta`), add one case for `jlptLabel`.
- [ ] **Step 4: Run** the header test (and the hook test if present) → PASS.
- [ ] **Step 5: Commit** `feat(level): show the JLPT range next to the level on item pages`

### Task 4: Modal and Home wiring

**Files:**
- Create: `mobile/src/components/engagement/LevelChangeNotice.tsx`
- Test: `mobile/src/components/engagement/LevelChangeNotice.test.tsx`
- Modify: `mobile/src/app/(tabs)/dashboard.tsx` (state, focus read, dismiss, render order)
- Test: `mobile/src/app/(tabs)/dashboard.test.tsx`

**Interfaces:**
- Consumes: `jlptRangeLines` (Task 2), `PREFERENCE_KEYS.levelChangeNotice` (Task 1), `getMaxLevel`, `getJlptEquivalence`, `getActiveLevel`.
- Produces: `LevelChangeNotice({ maxLevel: number; startLevel: number; rangeLines: readonly string[]; onDismiss: () => void })` with `testID="level-change-notice"`.

- [ ] **Step 1: Write the failing component tests** (model on `LevelUpCard.test.tsx`). With `maxLevel 60`, `startLevel 5` and three range lines: the title `Levels have changed`, the text `Your progress is kept. You start at Level 5.`, each range line and the item sentence are shown. With `rangeLines = []`: no range text, the rest still shown. Pressing the button named `Close the levels have changed notice` calls `onDismiss` once.
- [ ] **Step 2: Implement `LevelChangeNotice`.** Same shell as `LevelUpCard` (`Modal visible animationType="fade"`, `accessibilityViewIsModal`, `onRequestClose={onDismiss}`). Exact copy, in order:
  - Title (header role): `Levels have changed`
  - `We moved from JLPT levels to our own numbered levels, 1–{maxLevel}, like WaniKani.`
  - `Each level teaches radicals, then kanji, then vocabulary, with grammar and reading in the same level.`
  - `JLPT is still a guide:` then one line per entry of `rangeLines` (the whole group is hidden when `rangeLines` is empty)
  - `Each item page shows its level and JLPT range.`
  - `Your progress is kept. You start at Level {startLevel}.`
  - A `Button` labelled `Got it` with `accessibilityLabel="Close the levels have changed notice"`.

  Run `npx jest src/components/engagement/LevelChangeNotice.test.tsx` → PASS.
- [ ] **Step 3: Write the failing Home tests** in `dashboard.test.tsx`, reusing `mockPreferences`, `mockSetPreference`, `mockActiveLevel`, `mockMaxLevel`:
  - `'shows the level-change notice once; after dismiss it does not show again'`: `mockPreferences.set('level_change_notice', 'pending')`, `mockActiveLevel = 5` → `Levels have changed` and `Your progress is kept. You start at Level 5.` are visible. Press the close button → `mockSetPreference` is called with `(mockDatabaseContext.userDb, 'level_change_notice', 'seen')`. A fresh render then shows no `level-change-notice`.
  - `'shows no notice when the key is missing (a new learner)'` → no `level-change-notice`.
  - `'shows the notice before the level-up card'`: pending key, `mockCompletedLevels = [1, 2, 3]`, `last_level_card_shown = '0'` → `level-change-notice` is present and `level-up-card` is absent; after dismiss, `level-up-card` is present.
  - `'a failed dismiss write still closes the notice'`: make `mockSetPreference` throw once → the notice is gone and nothing throws.
- [ ] **Step 4: Run** the new Home tests → FAIL.
- [ ] **Step 5: Implement the Home wiring.** In `HomeScreen`: new state `levelNotice: { maxLevel: number; startLevel: number; rangeLines: string[] } | null`. In the focus effect, next to `setLevelUp(...)`: when `getPreference(userDb, PREFERENCE_KEYS.levelChangeNotice) === 'pending'`, set it from `maxLevel`, `active` and `jlptRangeLines(nextHome.jlptRows, maxLevel)`; set `null` otherwise and in the `catch`. Add `dismissLevelNotice`: try `setPreference(..., 'seen')`, empty catch with the same comment style as `dismissLevelUp`, then `setLevelNotice(null)`. Render `LevelChangeNotice` before `LevelUpCard`, and render `LevelUpCard` only when `levelUp && !levelNotice`. Make sure `mockPreferences` is cleared between tests (check the file's `beforeEach`).
- [ ] **Step 6: Run** `npx jest "src/app/\(tabs\)/dashboard.test.tsx"` → PASS (all, including the existing level-up tests).
- [ ] **Step 7: Verify the whole change.** From `mobile/`: `npx tsc --noEmit` → no errors; `npm run lint` → clean; `npx jest` → PASS. Update `docs/working-history.md`: read the level-ladder row first, then add one line in its style ("Level-change notice for returning learners: done").
- [ ] **Step 8: Commit** `feat(home): one-time level-change notice for returning learners`

## Self-review

- **Spec coverage:** device-only key (Task 1), write only for returning learners (Task 1), once and dismiss (Task 4), JLPT ranges in the modal from live rows and max level (Tasks 2 and 4), item header JLPT (Task 3), no migration (Global Constraints), docs (Task 4 Step 7).
- **Types:** `jlptRangeLines` (Task 2) is called in Task 4 with `(JlptEquivalenceRow[], number)`; `jlptLabel` (Task 3) is its own field; `LevelChangeNotice` props match the Home state.

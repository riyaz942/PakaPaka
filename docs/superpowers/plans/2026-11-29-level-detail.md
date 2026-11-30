# Level Detail Screen Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Tapping a level on the Levels screen opens a screen for that level with counts and item lists per category; tapping an item opens its existing detail page.

**Architecture:** One new Expo Router screen `app/levels/[level].tsx`, used by native and the web build. It reads progress from `useAllLevelsProgress` and the item/passage lists from a new small hook. `LevelOverviewCard` stops picking the level and only opens the screen; "Make active" moves to the new screen. Desktop is the web build in a wide window (`useWideLayout()`).

**Tech Stack:** Expo Router, React Native, NativeWind classes, expo-sqlite (mocked in Jest via `mobile/__mocks__/expo-sqlite.ts`), Jest + `@testing-library/react-native`.

**Spec:** `docs/superpowers/specs/2026-11-29-level-detail-design.md`

All paths below are under `~/Projects/japanese-learning/mobile/` unless they start with `docs/`. Run tests from `mobile/` with `npx jest <path>`. Run type-check with `npx tsc --noEmit`.

## Global Constraints

- Level detail route is `/levels/[level]`; item rows push `/browse/item/{id}`, passage rows push `/browse/passage/{id}`.
- Completed levels stay openable and readable; "Make active" is hidden for `completed` and `active` levels and uses the existing `pickActiveLevel(curriculumDb, userDb, level)`.
- Category order is radical, kanji, vocabulary, grammar, passage. Labels: Radicals, Kanji, Vocabulary, Grammar, Passages (from `ITEM_TYPE_LABELS` plus `passage: 'Passages'`).
- Header title is `Level N · <jlptLabelForLevel(...)>`.
- No search, filters or sorting on the screen. No change to Browse, gating or completion rules.
- Phone: single column. Desktop (`useWideLayout()` true): content centered, summary beside the lists. Rows are `Pressable`s (focusable, Enter/Space on web).
- Use a virtualized `SectionList`, not a `ScrollView` of mapped rows.
- Match the repo's `CLAUDE.md`: surgical changes, no extra features.
- Work on a new branch `feat/level-detail` created from the current branch.

## Review Focus

- Level param that is non-numeric, `0`, negative, above the max level, or an array: show the not-found state with a working back button.
- Direct load or refresh of `/levels/N` on web while data is still loading: show nothing/loading, never flash "not found".
- A level with zero items in a category (for example no passages): the category header still renders with a count of 0, no crash.
- A completed level: opens, lists rows, has no "Make active" button.
- Pressing "Make active" on a skipped level: the badge becomes Active and the button disappears without leaving the screen.
- Browse-only web mode: `/levels/5` is already blocked by first segment (`levels`); keep it that way.

---

### Task 1: Card opens the level instead of picking it

**Files:**
- Create: `src/components/engagement/levelCategories.ts`
- Modify: `src/components/engagement/LevelOverviewCard.tsx`
- Test: `src/components/engagement/LevelOverviewCard.test.tsx`

**Interfaces:**
- Produces: `LEVEL_CATEGORY_ORDER: LevelProgressCategory[]`, `LEVEL_CATEGORY_LABELS: Record<LevelProgressCategory, string>`, `LEVEL_CATEGORY_DOTS: Record<LevelProgressCategory, string>` exported from `levelCategories.ts`.
- Produces: `LevelOverviewCard` prop `onOpen: (level: number) => void` (replaces `onPick`). The card is never disabled. Accessibility hint is `'Opens this level'`.

- [ ] **Step 1: Create branch**

Run: `cd ~/Projects/japanese-learning && git checkout -b feat/level-detail`

- [ ] **Step 2: Update the card tests (failing first)**

In `LevelOverviewCard.test.tsx`: rename every `onPick` prop to `onOpen`; replace the "a completed row is disabled and does not call onPick" test with `it('a completed row is pressable and calls onOpen with its level')` asserting `fireEvent.press(row)` calls `onOpen` once with `3` and that `row.props.accessibilityState` is not `disabled: true`; add `it('every state calls onOpen with its level')` using `it.each` over the four states; assert `accessibilityHint` is `'Opens this level'`. Remove any test asserting the old "Makes this your active level" hint or pick behavior.

- [ ] **Step 3: Run to verify failure**

Run: `npx jest src/components/engagement/LevelOverviewCard.test.tsx`
Expected: FAIL (`onOpen` not called / disabled still true).

- [ ] **Step 4: Implement**

Move `CATEGORY_ORDER`, `CATEGORY_LABELS`, `CATEGORY_DOTS` out of `LevelOverviewCard.tsx` into `levelCategories.ts` under the exported names above and import them back. In the card: rename `onPick` to `onOpen`, drop `disabled`, drop `accessibilityState` disabled and the `completed` hint branch, set `accessibilityHint="Opens this level"`, and update the doc comment ("Pressing it opens the level").

- [ ] **Step 5: Run to verify pass**

Run: `npx jest src/components/engagement/LevelOverviewCard.test.tsx`
Expected: PASS. (`levels/index.tsx` will fail type-check until Task 2.)

- [ ] **Step 6: Commit**

```bash
git add src/components/engagement/levelCategories.ts src/components/engagement/LevelOverviewCard.tsx src/components/engagement/LevelOverviewCard.test.tsx
git commit -m "feat(levels): level card opens the level instead of picking it"
```

---

### Task 2: Levels screen navigates to the detail route

**Files:**
- Modify: `src/app/levels/index.tsx`
- Test: `src/app/levels/index.test.tsx`

**Interfaces:**
- Consumes: `LevelOverviewCard` `onOpen` (Task 1).
- Produces: pressing a card calls `router.push('/levels/{level}')`. The caption reads `Tap a level to see what is in it.`

- [ ] **Step 1: Update tests (failing first)**

In `index.test.tsx`: add `push: (...args) => mockPush(...args)` to the mocked `router`; remove `mockPickActiveLevel` and the `levelGate` mock; replace the caption assertion with `Tap a level to see what is in it.`; replace the two press tests with `it('pressing a completed row opens /levels/1')`, `it('pressing a skipped row opens /levels/2 and does not change the active level')` asserting `mockPush` called with `'/levels/1'` / `'/levels/2'` and `getActiveLevel(mockUserDb)` still `3`.

- [ ] **Step 2: Run to verify failure**

Run: `npx jest src/app/levels/index.test.tsx`
Expected: FAIL.

- [ ] **Step 3: Implement**

In `index.tsx`: delete `handlePick` and the `pickActiveLevel`/`levelGate` import; add `const handleOpen = useCallback((level: number) => router.push(`/levels/${level}` as Href), [])` (import `router`, `type Href` from `expo-router`); pass `onOpen={handleOpen}`; change the caption text. Keep the seeded scroll behavior untouched.

- [ ] **Step 4: Run to verify pass**

Run: `npx jest src/app/levels src/components/engagement/LevelOverviewCard.test.tsx && npx tsc --noEmit`
Expected: PASS, no type errors.

- [ ] **Step 5: Commit**

```bash
git add src/app/levels/index.tsx src/app/levels/index.test.tsx
git commit -m "feat(levels): Levels screen opens /levels/[level] on tap"
```

---

### Task 3: `useLevelContents` hook

**Files:**
- Create: `src/data/hooks/useLevelContents.ts`
- Test: `src/data/hooks/useLevelContents.test.tsx`

**Interfaces:**
- Consumes: `listItemsByLevelAndType(db, level, itemType): CurriculumListItem[]`, `listPassagesByLevel(db, level): PassageListItem[]`, `useDatabase()`.
- Produces: `useLevelContents(level: number | null): { itemsByType: Record<ItemType, CurriculumListItem[]>; passages: PassageListItem[]; isLoading: boolean }`. With `level === null` it returns empty lists and `isLoading: false`.

- [ ] **Step 1: Write the failing test**

Follow the mock setup of `useAllLevelsProgress.test.tsx`. Seed with `__mockSetItems('curriculum.db', ...)` two kanji and one radical at level 1, one vocabulary at level 2, and `__mockSetReadingPassages` with one passage at level 1. Tests:
`it('returns the items of that level grouped by type, in sort order')`, `it('returns that level's passages')`, `it('returns empty lists for a level with nothing in a category')` (grammar `[]`), `it('returns empty lists for a null level')`.

- [ ] **Step 2: Run to verify failure**

Run: `npx jest src/data/hooks/useLevelContents.test.tsx`
Expected: FAIL (module not found).

- [ ] **Step 3: Implement**

Use `useMemo` over `[curriculumDb, level]` calling the two repository functions for `radical`, `kanji`, `vocabulary`, `grammar`; the reads are synchronous so `isLoading` is `false` once computed (keep the field so the screen's loading rule stays uniform). Catch errors and return empty lists.

- [ ] **Step 4: Run to verify pass**

Run: `npx jest src/data/hooks/useLevelContents.test.tsx`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/data/hooks/useLevelContents.ts src/data/hooks/useLevelContents.test.tsx
git commit -m "feat(levels): useLevelContents hook for a level's items and passages"
```

---

### Task 4: Level detail screen (phone and desktop)

**Files:**
- Create: `src/components/engagement/LevelDetailSummary.tsx`
- Create: `src/app/levels/[level].tsx`
- Modify: `src/app/levels/_layout.tsx` (add `<Stack.Screen name="[level]" />`)
- Modify: `src/components/engagement/index.ts` (export `LevelDetailSummary`)
- Modify: `src/core/tabs/browseOnlyRoutes.test.ts` (add one assertion)
- Test: `src/app/levels/[level].test.tsx`

**Interfaces:**
- Consumes: `useAllLevelsProgress()` (`levels`, `activeLevel`, `completedLevels`, `jlptRows`, `isLoading`, `refetch`), `useLevelContents(level)` (Task 3), `levelState`, `jlptLabelForLevel`, `pickActiveLevel`, `getMaxLevel`, `useWideLayout()`, `ContentListRow`, `ScreenHeader`, `LEVEL_CATEGORY_*` (Task 1).
- Produces: `LevelDetailSummary` props `{ level: number; jlptLabel: string; state: LevelState; perCategory: Record<LevelProgressCategory, CategoryProgress>; overallPercent: number; onMakeActive?: () => void; testID?: string }`. It shows state badge, percent, the five `started/total` count rows and, when `onMakeActive` is given, a button labelled `Make active` (testID `level-detail-make-active`).
- Produces testIDs on the screen: `level-detail-back`, `level-detail-summary`, `level-detail-not-found`, `level-detail-section-{radical|kanji|vocabulary|grammar|passage}`, `level-detail-item-{id}`, `level-detail-passage-{id}`.

- [ ] **Step 1: Write the failing screen tests**

Copy the mock setup of `levels/index.test.tsx` (expo-router with `router.back`/`router.push`, `useLocalSearchParams` returning `{ level: '2' }`, SyncProvider, safe-area, `useDatabase`) and add `jest.mock('@/hooks/useWideLayout', () => ({ useWideLayout: () => mockWide }))` with `let mockWide = false`. Seed items so level 2 holds one radical, two kanji, one vocabulary, one grammar and one passage; level 1 completed, active level 3 (as in the Levels test). Tests:

- `it('shows the title, state and the five category counts for the level')`: `Level 2 · N5 range`, `Skipped`, section headers `Radicals · 1`, `Kanji · 2`, `Vocabulary · 1`, `Grammar · 1`, `Passages · 1`.
- `it('lists every item and passage of the level')`: rows `level-detail-item-<id>` for each, none from other levels.
- `it('an item row pushes /browse/item/{id}')` and `it('a passage row pushes /browse/passage/{id}')`.
- `it('shows a category with no content as a header with count 0')` (level with no passages → `Passages · 0`).
- `it('Make active on a skipped level makes it active and removes the button')`: press `level-detail-make-active`, expect `getActiveLevel(mockUserDb)` is `2`, `Active` badge shown, button gone.
- `it('a completed level has rows and no Make active button')` (param `'1'`).
- `it('the active level has no Make active button')` (param `'3'`).
- `it.each(['0', '-1', 'abc', '99'])('level param %s shows the not-found state')` and `it('an array param uses its first value')` (`['2']` renders level 2); not-found has a working back button (`router.back` called).
- `it('does not flash not-found while progress is loading')`: assert `level-detail-not-found` is absent on the first synchronous render for a valid level.
- `it('renders the same content in the wide layout')`: `mockWide = true`, same counts and rows present, `level-detail-summary` present.
- Back button `level-detail-back` calls `router.back`.

In `src/core/tabs/browseOnlyRoutes.test.ts` add `expect(isBlockedInBrowseOnly('/levels/5')).toBe(true)`.

- [ ] **Step 2: Run to verify failure**

Run: `npx jest "src/app/levels/\[level\].test.tsx" src/core/tabs/browseOnlyRoutes.test.ts`
Expected: FAIL (module not found).

- [ ] **Step 3: Implement `LevelDetailSummary`**

Presentational. Reuse `LEVEL_CATEGORY_*` for the count rows and the same badge colors as `LevelOverviewCard` (pull the `STATE_LABELS`/`STATE_BADGES` maps into `levelCategories.ts` if you need them in both, and import them back in the card). The button is a `Pressable` with `accessibilityRole="button"` and label `Make active`; hint `Makes this your active level`.

- [ ] **Step 4: Implement `app/levels/[level].tsx`**

Default export `LevelDetailScreen`. Parse the param with the first element of an array, require `/^\d+$/` and `1 <= n <= getMaxLevel(curriculumDb)`; otherwise render the not-found state (text `Level not found`, `ScreenHeader` back) once `isLoading` is false. Summary data comes from `levels.find(l => l.level === n)`. Sections are `SectionList` data for the five categories in `LEVEL_CATEGORY_ORDER`, section header text `${label} · ${count}`, always rendered even when empty. Item rows: `ContentListRow` with `rowType`, `glyph={primaryForm}`, `title={meaning}`, `caption={label}`, `onPress` pushing `/browse/item/${id}`. Passage rows: `ContentListRow rowType="passage"`, `title`, `caption={`${questionCount} questions`}`, `onPress` pushing `/browse/passage/${id}`. Add `useFocusEffect` to `refetch()` like `levels/index.tsx`. `handleMakeActive` calls `pickActiveLevel`, then `refetch()` on `ok`; pass `onMakeActive` only when state is not `completed` and not `active`.

Layout: phone renders the summary as `ListHeaderComponent` of the `SectionList`, centered at `MaxContentWidth`. When `useWideLayout()` is true, render a row centered at a local `WIDE_MAX_WIDTH = 1100`: the summary in a fixed 320-wide left panel and the `SectionList` filling the rest. Register the route in `_layout.tsx`.

- [ ] **Step 5: Run to verify pass**

Run: `npx jest "src/app/levels" src/core/tabs src/components/engagement && npx tsc --noEmit && npx eslint src/app/levels src/components/engagement src/data/hooks/useLevelContents.ts`
Expected: all PASS, no type or lint errors.

- [ ] **Step 6: Commit**

```bash
git add src/app/levels src/components/engagement src/core/tabs/browseOnlyRoutes.test.ts
git commit -m "feat(levels): level detail screen with item and passage lists"
```

---

### Task 5: Verify in the web build at phone and desktop widths

**Files:** none (verification only; fix anything found in the files above and re-run Task 4's tests).

- [ ] **Step 1: Full test run**

Run: `npx jest`
Expected: PASS with no new failures versus the branch base (note any failures that were already there).

- [ ] **Step 2: Start the web build and check it**

Run: `npm run web` (from `mobile/`). In a browser open Home, tap the level progress bar, tap a level, tap an item, then use browser Back twice. Check at about 390px wide and at 1280px wide: counts match the card, desktop shows the summary beside the lists, rows react to hover and open with Enter/Space, a hard refresh on `/levels/<N>` loads the screen directly.
Expected: all of the above work. If the web app is in browse-only mode, `/levels/N` shows the "Browse only" screen, which is the existing behavior.

- [ ] **Step 3: Check native layout if a simulator is available**

Run: `npm run ios` (or `npm run android`). Open a level and an item, then go back.
Expected: back from the item returns to the level screen. If no simulator is available, say so in the hand-off instead of claiming it works.

- [ ] **Step 4: Report**

State what was run and seen for each step, including anything skipped.

# Word-list restructure, Part B: compile schema 3 and app migration — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make the app safe for the restructured curriculum: retired items never block reviews,
schema 3 installs on every device, merged words keep progress, level-test progress survives
regenerated passages, catch-up lessons do not stop level-ups, and learners can skip known words.

**Architecture:** The compile adds `curriculum_metadata.schema_version` and an `item_replacements`
table (from `curriculum/replacements.json`, written by Part A). The app reads them: a schema check
when it opens or downloads a curriculum, a one-time repeat-safe merge step after open / sync / restore,
and a level-test rule. The due-review queries join the attached curriculum. The lesson planner gives
catch-up items at most `CATCH_UP_LESSON_SHARE` of a lesson. No new `user.db` table.

**Tech Stack:** TypeScript, Expo / React Native, expo-sqlite (sync API), Jest (`mobile/`), better-sqlite3
compile (`scripts/`), NativeWind tokens.

**Spec:** `docs/superpowers/specs/2026-12-12-curriculum-word-list-restructure-design.md` (revision 3),
§5.6, §5.9, §5.11. Part A: `docs/superpowers/plans/2026-12-14-word-list-build.md`.

## Global Constraints

- `Result<T, AppError>` for fallible operations; no throws across async boundaries.
- Never write to `curriculum.db`. No new `user.db` table; `word_list_notice` is a device-only preference (add it to `NEVER_SYNCED_PREFERENCE_KEYS`).
- Raise `CURRICULUM_SCHEMA_VERSION` (`scripts/curriculum-schema.ts`) and `REQUIRED_CURRICULUM_SCHEMA_VERSION` (`mobile/src/data/curriculum/curriculumConfig.ts`) to **3** in one commit.
- Sync: merge decisions use row content, never `updatedAt`. The merge copy writes the retiring row's values verbatim (including `updated_at`), so every device produces the same row content.
- A query that joins `curriculum.*` must not run on the native exclusive-transaction connection (it has no ATTACH; see `test-support/sqliteTestDb.ts`).
- Styling: semantic NativeWind tokens only; no raw hex; no system alert (use a sheet like `components/settings/ClearProgressSheet.tsx`). Lint a11y rules apply.
- `CATCH_UP_LESSON_SHARE = 0.5` is an internal constant in `mobile/src/config/constants.ts`, not a learner setting.
- Tests: co-located `*.test.ts(x)`; real SQLite through `openTestUserDb()` + `seedCurriculum()` (`mobile/test-support/sqliteTestDb.ts`).
- Commit messages end with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## Review Focus

- A device that never ran the merge step pulls a sync file from a device that did: the step runs again after the sync apply and changes nothing (kept rows already exist). Test in Task 4.
- A lesson size of 1 or 2 (Light preset near the daily limit): `floor(size × 0.5)` can be 0, so catch-up must still get the slot when the active level has nothing ready. Test in Task 6.
- "Mark all as Known" while the list also matches passages: only items get `known`; passages are not touched. Test in Task 7.
- A web browse-only tab gets its curriculum from the owner tab's snapshot; the schema check must not run there and must not reopen OPFS. Test in Task 3.
- A downloaded file whose `schema_version` column is missing (an old s2 file served by mistake under s3): rejected, the installed curriculum stays. Test in Task 3.

---

### Task 1: Gate A — due-review queries skip retired items

**Files:**
- Modify: `mobile/src/data/user/srsStateRepository.ts` (`getDueSrsStates`, `getDueItemIds`, `getUpcomingDueItems`)
- Test: `mobile/src/data/user/srsStateRepository.sqlite.test.ts` (create)

**Interfaces:**
- Produces: the same signatures; each query adds `JOIN ${CURRICULUM_ATTACH_ALIAS}.items i ON i.id = srs_states.item_id`.

- [ ] **Step 1: Write the failing test** `due queries ignore rows of retired items`: `openTestUserDb()`, `seedCurriculum` with 10 items; insert 150 due `srs_states` rows for ids 1001–1150 (not in curriculum) with older due dates, and 10 due rows for the live ids. Assert `getDueSrsStates(db, now).length === 10`, `getDueItemIds(db, now).length === 10`, `getUpcomingDueItems(db, future).length === 10`. Add to `mobile/src/data/lessonPlan.test.ts`: with the same rows, `buildLessonPlan(...).reviewsDueCount === 10` and the lesson size is not throttled (`< LESSON_BACKLOG_THROTTLE_START`).
- [ ] **Step 2: Run** `cd mobile && npx jest src/data/user/srsStateRepository.sqlite.test.ts` → FAIL (150 + 10 rows, limit 100).
- [ ] **Step 3: Implement** the joins. Grep that no caller runs inside `withExclusiveTransactionAsync` (`src/data/sync/syncTransaction.ts`).
- [ ] **Step 4: Run** the test and `npx jest src/data` → PASS.
- [ ] **Step 5: Commit** `fix(review): due queries skip items the curriculum no longer has`.

### Task 2: Schema 3 — metadata column, replacements table, compile

**Files:**
- Modify: `scripts/curriculum-schema.ts` (DDL, `CURRICULUM_SCHEMA_VERSION = 3`), `scripts/compile-curriculum.ts`, `mobile/src/data/curriculum/curriculumConfig.ts` (`REQUIRED_CURRICULUM_SCHEMA_VERSION = 3`), `_bmad-output/planning-artifacts/db-schema-diagram.md`, `docs/curriculum-releases.md`
- Create: `curriculum/replacements.json` (`{"items": {}, "passages": {}}` until Part A writes it)
- Test: `scripts/compile-curriculum.test.ts`

**Interfaces:**
- Produces:
  - DDL: `curriculum_metadata.schema_version INTEGER NOT NULL`; `CREATE TABLE item_replacements (old_id INTEGER NOT NULL, new_id INTEGER NOT NULL, kind TEXT NOT NULL CHECK (kind IN ('merge', 'passage')), old_question_ids TEXT, PRIMARY KEY (kind, old_id))`. For `merge`, ids are `items.id`; for `passage`, `reading_passages.id`, and `old_question_ids` is a JSON array of the old passage's `passage_questions` ids.
  - `curriculum/replacements.json`: `{"items": {"<type>:<old slug>": "<type>:<new slug>"}, "passages": {"<old slug>": "<new slug>"}}`. The content project adds a `passages` entry when it regenerates a passage.
  - `resolveReplacements(file, registry) -> Array<{ oldId: number; newId: number; kind: 'merge' | 'passage'; oldQuestionIds: number[] | null }>` in `compile-curriculum.ts`: the old key must be in the registry's `retired`, the new key in `ids`; passage question ids are the retired `passage_questions` keys that start with `<old slug>#`.
  - `curriculum-seed.json`: `{ "version": …, "schema": 3 }`.

- [ ] **Step 1: Write the failing tests:** metadata has `schema_version = 3`; a merge entry resolves to the two ids; a passage entry carries its old question ids; an old key that is still live fails the compile with the key in the message; an unknown new key fails; the seed JSON has `schema: 3`. Update `scripts/curriculum-schema-sync.test.ts` only if it needs the new value.
- [ ] **Step 2: Run** `npm test -- scripts/compile-curriculum.test.ts` → FAIL.
- [ ] **Step 3: Implement.** Docs: `curriculum-releases.md` says the s3 manifest path starts with this release; `db-schema-diagram.md` gets the new column and table.
- [ ] **Step 4: Run** `npm test`, `npm run validate-schema`, `npm run compile-curriculum` → PASS.
- [ ] **Step 5: Commit** `feat(curriculum): schema 3 with schema_version and item_replacements`.

### Task 3: Schema check when the app installs a curriculum

**Files:**
- Modify: `mobile/src/data/curriculum/curriculumVersion.ts`, `mobile/src/data/database.ts` (`openCurriculumDatabase`, `BUNDLED_SEED` type), `mobile/test-support/curriculum-seed.json` (add `schema`), `mobile/src/data/curriculum/curriculumUpdate.ts` (`validateDownloadedCurriculumFile`), `mobile/src/data/curriculum/curriculumUpdate.web.ts` (`probeMemoryDb`)
- Test: `curriculumVersion.test.ts`, `database.test.ts`, `curriculumUpdate.test.ts`, `curriculumUpdate.web.test.ts`, `mobile/src/data/snapshotDatabases.test.ts`

**Interfaces:**
- Produces:
  - `readCurriculumSchema(db: SQLiteDatabase): number` — `schema_version` of the first `curriculum_metadata` row; a file without the column is `2`.
  - `shouldInstallBundledSeed(installed: { version: string; schema: number } | null, seed: { version: string; schema: number }): boolean` — true when nothing is installed, when the schemas differ, or when the seed version is newer.
  - `openCurriculumDatabase(userDb)` returns `Result<{ curriculumDb: SQLiteDatabase; replacedSchema: number | null }, AppError>` — `replacedSchema` is the schema of a curriculum that the seed replaced (null when none). Update its one caller in `initializeDatabases`.

- [ ] **Step 1: Write the failing tests:** `shouldInstallBundledSeed({version:'99', schema:2}, {version:'80', schema:3}) === true`; `({version:'80', schema:3}, {version:'80', schema:3}) === false`; `({version:'79', schema:3}, {version:'80', schema:3}) === true`; `(null, …) === true`. `database.test.ts`: an installed schema-2 OTA curriculum with version 99 and a schema-3 seed version 80 → the seed is imported with `forceOverwrite`, install metadata source `bundled`, `replacedSchema === 2`; a first install → `replacedSchema === null`. Native and web download validation: a file with `schema_version` 2, or with no such column, is rejected with `CURRICULUM_SQLITE_INVALID` and the installed curriculum stays. Snapshot open does not call the seed import.
- [ ] **Step 2: Run** `cd mobile && npx jest src/data/curriculum src/data/database.test.ts src/data/snapshotDatabases.test.ts` → FAIL.
- [ ] **Step 3: Implement.** Replace `bundledSeedIsNewer` with `shouldInstallBundledSeed`; `BUNDLED_SEED` gains `schema: number`; downloads compare `schema_version` with `REQUIRED_CURRICULUM_SCHEMA_VERSION`.
- [ ] **Step 4: Run** → PASS.
- [ ] **Step 5: Commit** `fix(curriculum): install the bundled seed when the installed schema differs`.

### Task 4: Merge step — progress moves to the kept word

**Files:**
- Create: `mobile/src/data/curriculum/replacementRepository.ts`, `mobile/src/data/level/applyItemMerges.ts`
- Modify: `mobile/src/data/database.ts` (after `convertJlptPreference`), `mobile/src/providers/SyncProvider.tsx` (after `applySyncMerge`, beside `convertJlptPreference`), `mobile/src/data/user/restoreBackup.ts` (inside the restore transaction, after `convertJlptPreference`)
- Test: `mobile/src/data/level/applyItemMerges.test.ts`

**Interfaces:**
- Produces:
  - `listReplacements(curriculumDb, kind: 'merge' | 'passage'): Array<{ oldId: string; newId: string; oldQuestionIds: string[] }>`.
  - `applyItemMerges(curriculumDb: SQLiteDatabase, userDb: SQLiteDatabase): Result<{ copied: number }, AppError>` — one transaction; for each merge pair: when `user.db` has an `srs_states` or `item_study_status` row for `oldId` and neither table has a row for `newId`, copy each existing old row to `newId` with every column verbatim. Otherwise do nothing. Old rows stay.

- [ ] **Step 1: Write the failing tests:** only old started → both rows copied, values equal; both started → kept rows unchanged; neither → `copied === 0`; second run → `copied === 0`; two separate user databases with the same old rows → identical new rows (compare every column); a curriculum with no `item_replacements` rows → `copied === 0`.
- [ ] **Step 2: Run** → FAIL. **Step 3: Implement** and wire the three call sites (a failure after sync or restore follows the `convertJlptPreference` pattern there).
- [ ] **Step 4: Run** `npx jest src/data/level src/data/user/restoreBackup src/providers` → PASS.
- [ ] **Step 5: Commit** `feat(migration): move progress from a merged word to the kept word`.

### Task 5: Level test — a regenerated passage keeps its pass

**Files:**
- Modify: `mobile/src/data/level/levelGate.ts` (`isPassagePassed`)
- Test: `mobile/src/data/level/levelGate.test.ts`

**Interfaces:**
- Consumes: `listReplacements(curriculumDb, 'passage')` (Task 4).
- Produces: `isPassagePassed` is true when every question of the passage has a correct row, **or** a `passage` replacement has `newId === passageId` and every one of its `oldQuestionIds` has a correct row for `oldId` in `passage_practice_results`.

- [ ] **Step 1: Write the failing tests:** old passage fully passed → new passage counts as passed and `getLevelTestProgress` counts it; old passage partly answered → not passed, new questions start empty; a kept passage's correct answers still count; `completed_levels` is not changed by any of this.
- [ ] **Step 2: Run** → FAIL. **Step 3: Implement.** **Step 4: Run** → PASS.
- [ ] **Step 5: Commit** `feat(level): count a regenerated passage as passed when its old passage was`.

### Task 6: Catch-up share in the lesson planner

**Files:**
- Modify: `mobile/src/config/constants.ts` (`CATCH_UP_LESSON_SHARE = 0.5`), `mobile/src/core/lesson/lessonPlanner.ts`, `mobile/src/data/lessonPlan.ts` (`buildInput`), `mobile/src/data/curriculum/itemRepository.ts` (`listLessonCandidatePool` also returns `level`)
- Test: `mobile/src/core/lesson/lessonPlanner.test.ts`, `mobile/src/data/lessonPlan.test.ts`

**Interfaces:**
- Produces:
  - `LessonCandidate.catchUp?: { priority: 1 | 2; level: number }` — set for an unstarted pool item with level below the active level that is neither `lowerLevelPart` nor `optedIn`. Priority 1: a word of the active level's test passages (`listPassagesByLevel` + `getPassageWordIds`), or a gate parent of one, two steps deep (kanji, then their radicals). Priority 2: the rest.
  - `LessonPlanInput.catchUpShare: number`.
  - `planLesson`: opt-ins and grammar as today; `quota = min(floor(size × catchUpShare), ready catch-up count)`; the type mix (`allocateTypeSlots`) fills `left() − quota` slots from non-catch-up candidates only, with `remaining` counted from non-catch-up items only; then catch-up fills every slot still left, sorted by priority, type order, level, sort order. The heavy cap applies to both.

- [ ] **Step 1: Write the failing tests:** 1,700 ready catch-up words + 30 ready active kanji, size 21 → at most 10 catch-up items and at least one kanji; priority-1 words come before priority-2 words; no ready active item → 21 catch-up items; size 1 with no ready active item → 1 catch-up item; size 1 with a ready active kanji → the kanji; with no catch-up items the plan is the same as before (existing tests pass unchanged); `buildInput` marks a below-level unstarted word as catch-up and a D3 part as not catch-up.
- [ ] **Step 2: Run** `npx jest src/core/lesson src/data/lessonPlan` → FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run** → PASS; also `src/data/lessonPlan.ladder.test.ts`.
- [ ] **Step 5: Commit** `feat(lessons): cap catch-up lessons at half of the day, test words first`.

### Task 7: Browse — "Below your level, not started" and "Mark all as Known"

**Files:**
- Modify: `mobile/src/core/browse/browseFilters.ts` (new facet), `mobile/src/data/curriculum/browseRepository.ts` (condition, `listBrowseItemIds`), `mobile/src/app/(tabs)/browse/index.tsx`, `mobile/src/components/browse/FilterDrawer.tsx`
- Create: `mobile/src/components/browse/MarkKnownSheet.tsx`
- Test: `browseFilters.test.ts`, `browseRepository.test.ts`, `MarkKnownSheet.test.tsx`, `app/(tabs)/browse/index.test.tsx`

**Interfaces:**
- Produces:
  - `BrowseFilters.catchUp: BrowseCatchUpValue[]`, `BrowseCatchUpValue = 'below-level'`, label "Below your level, not started" (spec §5.6 calls the list "Added below your level"; the app cannot tell added from left-over items, so the label says what it shows).
  - `BrowseQueryInput.activeLevel: number`; condition `i.level < ? AND s.item_id IS NULL AND r.item_id IS NULL` (no study status, no SRS row); passages are excluded while this facet is on.
  - `listBrowseItemIds(userDb, input: BrowseQueryInput): string[]` — every matching item id, no paging.
  - `MarkKnownSheet({ count, visible, onConfirm, onCancel })` — title "Mark N items as Known?", body "They leave your lessons. You can change each one back on its page.", buttons "Mark as Known" / "Cancel".
  - The Browse screen shows a "Mark all as Known" button when the facet is on and the count is > 0; confirm calls `bulkSetStudyStatusKnown(userDb, ids)` (one transaction) and refreshes.

- [ ] **Step 1: Write the failing tests:** the facet returns only unstarted items below the active level (a started one, a known one, an active-level one and a passage are excluded); with search and type filters also on, `listBrowseItemIds` returns the narrowed set; the sheet renders the count and calls `onConfirm`; the screen with 300 matching items writes 300 `known` rows and the list refreshes to empty.
- [ ] **Step 2: Run** → FAIL. **Step 3: Implement.** **Step 4: Run** → PASS; `cd mobile && npm run lint`.
- [ ] **Step 5: Commit** `feat(browse): list unstarted items below your level and mark them all known`.

### Task 8: One-time word-list notice

**Files:**
- Modify: `mobile/src/data/user/preferencesRepository.ts` (`wordListNotice: 'word_list_notice'`), `mobile/src/core/sync/syncTables.ts` (`NEVER_SYNCED_PREFERENCE_KEYS`), `mobile/src/data/database.ts` (set `pending`), `mobile/src/app/(tabs)/dashboard.tsx`
- Create: `mobile/src/components/engagement/WordListNotice.tsx`
- Test: `WordListNotice.test.tsx`, `mobile/src/app/(tabs)/dashboard.test.tsx`, `database.test.ts`

**Interfaces:**
- Consumes: `replacedSchema` (Task 3), `isOnboardingCompleted(userDb)`.
- Produces: `initializeDatabases` sets `word_list_notice = 'pending'` when `replacedSchema === 2` and onboarding is completed (never on a new install). The dashboard shows `WordListNotice` when the preference is `pending` and the level-change notice is not pending; dismiss sets `seen`. Copy: "We updated the word list. You may get lessons for new words below your level. Mark words 'Known' to skip them, one at a time or all at once in Browse. Some words in levels 11–20 do not have mnemonics yet. They show 'Meaning mnemonic coming soon'." (the existing `ContentPlaceholderNotice` text; no new mark).

- [ ] **Step 1: Write the failing tests:** new install → no preference row; schema-2 replaced + onboarding done → `pending`; schema-2 replaced + onboarding not done → none; the key is in `NEVER_SYNCED_PREFERENCE_KEYS`; dashboard shows the notice once and dismiss writes `seen`; with both notices pending, only the level-change notice shows.
- [ ] **Step 2: Run** → FAIL. **Step 3: Implement** (copy `LevelChangeNotice` structure). **Step 4: Run** → PASS; lint.
- [ ] **Step 5: Commit** `feat(home): one-time notice for the new word list`.

### Task 9: Upgrade fixture — gate A tests 2–9

Runs after Part A Task 13 (needs the compiled schema-3 `curriculum.db`).

**Files:**
- Create: `mobile/test-support/fixtures/level15-progress.json` (built once from today's ids by a small script in the test file's header comment: SRS rows for every item of levels 1–14 and half of level 15, `completed_levels` 1–14, `active_level` 15, correct answers for one kept and one regenerated passage of level 15, one partly answered passage), `mobile/src/data/upgrade.restructure.test.ts`

**Interfaces:**
- Consumes: Tasks 1–8, the compiled seed `mobile/assets/curriculum-seed/curriculum.db`, `openTestCurriculumDb`, `openTestUserDb`.

- [ ] **Step 1: Write the tests** (one `it` per spec §5.11 gate A item): (2) open + `applyItemMerges` with no error; every kept id keeps its SRS row; completed levels and active level stay; `buildLessonPlan` has catch-up items ≤ `floor(size × 0.5)` when active items are ready; the review queue builds; the level gate counts the new active-level kanji. (3) partial level-test progress as Task 5, on real ids. (4) changed prerequisites: a started kanji whose radicals changed is still servable (`filterServableItemIds`); its new radical is planned before an unstarted kanji that needs it; every started word is servable; an unstarted word whose kanji moved above the active level is not in the pool. (5) merges on real merge pairs. (6) new learner: empty `user.db` + seed → no notice, no catch-up, level-1 lessons. (7) schema-2 install with an equal or higher version → covered by Task 3; assert here the end state (notice pending, merge step ran). (8) catch-up and mark-all-known on 300 real catch-up items. (9) backup export → restore → equal rows; sync encode → decode → equal rows.
- [ ] **Step 2: Run** `npx jest src/data/upgrade.restructure.test.ts` → fix any failure in the owning task's code, not in the test.
- [ ] **Step 3: Run** the whole suite `cd mobile && npx jest` and `npm run lint` → PASS.
- [ ] **Step 4: Commit** `test(migration): upgrade fixture for the restructured curriculum`.

## Release (operator; not part of this plan's code)

Before the release (spec §5.11): run `app-usage-report` again; content gate (levels 1–10 complete and reviewed, test passages in levels 2–20, grammar sentences of levels 1–20 fixed); `content_marks.py --release` exits 0; gate A tests pass; app update with the schema-3 seed and the web deploy go out together; then the operator signs and publishes the first `s3` release offline.

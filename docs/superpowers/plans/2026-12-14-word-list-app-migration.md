# Word-list restructure, Part B: compile schema 3 and app migration — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make the app safe for the restructured curriculum: retired items never block reviews,
schema 3 installs and releases on every device, merged words keep progress (also from an old backup
or sync file on a fresh install), level-test progress survives regenerated passages, catch-up
lessons do not stop level-ups, learners can skip known words, two words with one spelling get
review prompts that tell them apart, and a new learner's first lesson is a greeting (revision 5).

**Architecture:** The compile adds `curriculum_metadata.schema_version`, an `item_replacements`
table (from `curriculum/replacements.json`, written by Part A) and the word columns
`review_cue`, `review_cue_readings`, `register_label`, `register_note`, `prompt_group`,
`shared_answers` and `starter_order` (the last four in revision 5). The app reads them: a schema check when it opens
or downloads a curriculum, a merge step that runs once per learner (at first start, inside the sync merge and in restore; revision 9), old refs in
the restore and sync lookups, a level-test rule, and review cards that show a cue and a register
label. The due-review queries join the attached curriculum. The lesson planner gives catch-up items
at most `CATCH_UP_LESSON_SHARE` of the day, from the synced items-started count. No new `user.db`
table or column; one empty migration raises the schema number (decision 63).

**Tech Stack:** TypeScript, Expo / React Native, expo-sqlite (sync API), Jest (`mobile/`), better-sqlite3
compile (`scripts/`), NativeWind tokens.

**Spec:** `docs/superpowers/specs/2026-12-12-curriculum-word-list-restructure-design.md` (revision 13, 2026-12-23: §23.3 holds the migration rule and replaces §20.1, §21.3 and §22; §20.5 replaces the hint proposal in §19.2),
§5.1 (review prompts), §5.2 (first session), §5.6, §5.9, §5.11. Revision 5 adds Task 6a and changes
Tasks 1, 2, 4–7, 10 and 11. Revision 6 changes Task 6a (the operator's starter order, 1- and 3-item
lessons) and Task 10 (the order of the answer checks, the fuzzy cases, the 何 なに cue). No new
production rule beyond these; the other revision 6 proposals (audio and romaji on starter cards,
no-lesson-day activities) wait for the operator and have no task. Revision 7 changes Task 4 (the
multi-reading merges and the four migration cases, with restore and sync), Task 10 (四, 七, 九, 昨夜 and
毎年 are one item with several accepted readings, not a group) and Task 11 (the starter order of step
(11), the multi-reading items of step (10)). The proposal "one item for 四 / 七 / 九 / 昨夜" (decision 21)
now has these tasks; they run only when the operator approves it. Revision 8 changes Task 4 (three
merges, not five: 昨夜 and 毎年 only gain accepted readings; a synced done marker so that a reset is
never undone; one owner of the step on each path) and Task 6 (one heavy cap for active and catch-up
items). Revision 9 changes Task 4 (the step runs on base, local and remote before the sync merge and on
the result; with no base an unmodified copy gives way; every device runs it at first start: spec §18.1) and
the references to it in Tasks 9 and 11 and the Review Focus. Revision 10's pair records fail on three devices. Revision 11 proposed per-table origins, exact apply and bounded retry. Revision 12 replaced that rule (spec §22). Revision 13 replaces it again with a one-time copy (spec §23.3, decision 64) and shortens Task 4, the references in Tasks 9 and 11, and the Review Focus. Task 7 documents the wording-only hint. Shopping B was selected for preview on 19 December 2026 (decision 57, §21). Decision 64 (23 December 2026) replaces 55 and 60–62; decision 63 stays. Decisions 56, 58 and 59 remain pending. Implementation is not approved. The copy passed on a temporary copy of the app; phones and live sync are not verified.
Part A: `docs/superpowers/plans/2026-12-14-word-list-build.md`.

**Execution** (operator, 2026-12-14): subagent-driven, one fresh implementer per task and an
independent reviewer after each task, then a whole-branch review. One owner orders the migration
and rebuild steps across Parts A and B (Part A, Execution). Implementation starts only after the
operator approves the current preview **and** gives explicit approval to start this plan (not
given yet, 2026-12-23). Revisions 6–13 remain proposals, except decisions 57 and 63–66.

## Global Constraints

- `Result<T, AppError>` for fallible operations; no throws across async boundaries.
- Never write to `curriculum.db`. No new `user.db` table or column (`daily_lesson_log` is synced: a new column would change the sync and backup format); `word_list_notice` is a device-only preference (add it to `NEVER_SYNCED_PREFERENCE_KEYS`).
- No content is regenerated by this plan. Content regeneration starts only after the operator approves the final preview in Studio (Part A Task 13).
- Raise `CURRICULUM_SCHEMA_VERSION` (`scripts/curriculum-schema.ts`) and `REQUIRED_CURRICULUM_SCHEMA_VERSION` (`mobile/src/data/curriculum/curriculumConfig.ts`) to **3** in one commit.
- Sync: merge decisions use row content, never `updatedAt`. The merge copy writes the retiring row's values verbatim (including `updated_at`), and preserves the complete chosen row on apply, including timestamp-only differences.
- A query that joins `curriculum.*` must not run on the native exclusive-transaction connection (it has no ATTACH; see `test-support/sqliteTestDb.ts`).
- Styling: semantic NativeWind tokens only; no raw hex; no system alert (use a sheet like `components/settings/ClearProgressSheet.tsx`). Lint a11y rules apply.
- `CATCH_UP_LESSON_SHARE = 0.5` is an internal constant in `mobile/src/config/constants.ts`, not a learner setting.
- Tests: co-located `*.test.ts(x)`; real SQLite through `openTestUserDb()` + `seedCurriculum()` (`mobile/test-support/sqliteTestDb.ts`).
- Commit messages end with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## Review Focus

- A sync file or backup from before the update has no marker. The step must run on base, local and remote, or a reset on one device comes back from the other. Test in Task 4 (spec §23.3).
- One-item lessons all day: a per-lesson `floor(size × 0.5)` is 0 for ever. The quota comes from the day's synced items-started count, so 21 one-item lessons give 10 catch-up items, as one 21-item lesson does. Test in Task 6.
- A new phone restores a backup (or pulls a sync file) made on a schema-2 device: the rows of a merged-away word and the answers of a regenerated passage must map through `item_replacements`, not drop as unknown ids. Test in Task 9.
- Both 本 items due in one session: each card shows its own cue, and the other word's answer gets a retry hint, not a fail. Test in Task 10.
- A downloaded file whose `schema_version` column is missing (an old s2 file served by mistake under s3): rejected, the installed curriculum stays. Test in Task 3.
- A failure in the merge step during a restore must roll the whole restore back (one transaction owner). Test in Task 4.
- A learner who studied only メガネ must not get 眼鏡 reviews before 眼 and 鏡 are started, and the step must write no kanji progress. Test in Task 4.
- A sync or a lesson that starts an item while the "Mark all as Known" sheet is open: the bulk write skips it and returns the real count. Test in Task 7.
- An empty device's first lesson is the first starter words, in the operator's order, as many as the lesson size (revision 6); a device with any started item sees no change. Test in Task 6a.
- A same-spelling answer that the group does not share is a retry with no grade, at every level; there is no "correct when there is no cue" path. Test in Task 10.

---

### Task 1: Gate A — due-review queries skip retired items

**Files:**
- Modify: `mobile/src/data/user/srsStateRepository.ts` (`getDueSrsStates`, `getDueItemIds`, `getUpcomingDueItems`, `getSrsStageCounts`; revision 5 adds the last: a merge copy would otherwise count twice on the dashboard)
- Test: `mobile/src/data/user/srsStateRepository.sqlite.test.ts` (create)

**Interfaces:**
- Produces: the same signatures; each query adds `JOIN ${CURRICULUM_ATTACH_ALIAS}.items i ON i.id = srs_states.item_id`.

- [ ] **Step 1: Write the failing test** `due queries ignore rows of retired items`: `openTestUserDb()`, `seedCurriculum` with 10 items; insert 150 due `srs_states` rows for ids 1001–1150 (not in curriculum) with older due dates, and 10 due rows for the live ids. Assert `getDueSrsStates(db, now).length === 10`, `getDueItemIds(db, now).length === 10`, `getUpcomingDueItems(db, future).length === 10`, and the sum of `getSrsStageCounts(db)` is 10. Add to `mobile/src/data/lessonPlan.test.ts`: with the same rows, `buildLessonPlan(...)` returns the same `allowance` and the same planned `items` as with only the 10 live rows (revision 5: `LessonPlan` has no due count, so the test reads what it returns).
- [ ] **Step 2: Run** `cd mobile && npx jest src/data/user/srsStateRepository.sqlite.test.ts` → FAIL (150 + 10 rows, limit 100).
- [ ] **Step 3: Implement** the joins. Grep that no caller runs inside `withExclusiveTransactionAsync` (`src/data/sync/syncTransaction.ts`).
- [ ] **Step 4: Run** the test and `npx jest src/data` → PASS.
- [ ] **Step 5: Commit** `fix(review): due queries skip items the curriculum no longer has`.

### Task 2: Schema 3 — metadata column, replacements table, word columns, compile and release

**Files:**
- Modify: `scripts/curriculum-schema.ts` (DDL, `CURRICULUM_SCHEMA_VERSION = 3`), `scripts/compile-curriculum.ts`, `scripts/curriculum-release.ts` (`checkSeedShape`), `scripts/release-curriculum.ts` (pass the new shape), `mobile/src/data/curriculum/curriculumConfig.ts` (`REQUIRED_CURRICULUM_SCHEMA_VERSION = 3`), `_bmad-output/planning-artifacts/db-schema-diagram.md`, `docs/curriculum-releases.md`
- Create: `curriculum/replacements.json` (`{"items": {}, "passages": {}}` until Part A writes it)
- Test: `scripts/compile-curriculum.test.ts`, `scripts/curriculum-release.test.ts`

**Interfaces:**
- Produces:
  - DDL: `curriculum_metadata.schema_version INTEGER NOT NULL`; `CREATE TABLE item_replacements (old_id INTEGER NOT NULL, new_id INTEGER NOT NULL, kind TEXT NOT NULL CHECK (kind IN ('merge', 'passage')), old_slug TEXT NOT NULL, old_question_ids TEXT, PRIMARY KEY (kind, old_id))`. For `merge`, ids are `items.id`, `old_slug` is the retired word's slug, and its item type is the kept item's (a merge joins one word); for `passage`, ids are `reading_passages.id`, `old_slug` is the old passage's slug, and `old_question_ids` is a JSON array of the old passage's `passage_questions` ids (the compile rejects a passage entry whose list is empty). `items` gains `review_cue TEXT`, `review_cue_readings TEXT` (JSON), `register_label TEXT`, `register_note TEXT`, `prompt_group TEXT`, `shared_answers TEXT` (JSON array of `meaning` / `reading`), `starter_order INTEGER` (vocabulary only, null elsewhere; filled from the `vocabulary/items.json` fields of the same names that Part A writes).
  - `curriculum/replacements.json`: `{"items": {"<type>:<old slug>": "<type>:<new slug>"}, "passages": {"<old slug>": "<new slug>"}}`. The content project adds a `passages` entry when it regenerates a passage.
  - `resolveReplacements(file, registry) -> Array<{ oldId: number; newId: number; kind: 'merge' | 'passage'; oldSlug: string; oldQuestionIds: number[] | null }>` in `compile-curriculum.ts` (revision 5: the typed output carries `oldSlug`): the old key must be in the registry's `retired`, the new key in `ids`; passage question ids are the retired `passage_questions` keys that start with `<old slug>#`.
  - `curriculum-seed.json`: `{ "version": …, "schema": 3 }`.
  - `checkSeedShape(schema: number, shape: { tables: string[]; itemColumns: string[]; metadataColumns: string[]; schemaVersion: number | null }): void` (was three arrays). Schema 3: `items.level`, the seven word columns above, `level_jlpt_equivalence`, `item_replacements`, `curriculum_metadata.schema_version` present and equal to 3. Schema 2 now also fails on a schema-3 file (`item_replacements` present), so a `--schema 2 --seed` release from `main` can never ship the new word list. `release-curriculum.ts` reads `PRAGMA table_info(curriculum_metadata)` and `schema_version` (when the column exists) and passes them.

- [ ] **Step 1: Write the failing tests:** metadata has `schema_version = 3`; a merge entry resolves to the two ids and carries the old slug; a passage entry carries its old question ids and old slug; a passage entry with no old questions fails the compile; an old key that is still live fails the compile with the key in the message; an unknown new key fails; the seed JSON has `schema: 3`; a word's `review_cue`, `review_cue_readings`, `register_label`, `register_note`, `prompt_group`, `shared_answers` and `starter_order` reach the compiled row; `checkSeedShape(3, …)` fails naming `prompt_group` when that column is missing. `curriculum-release.test.ts`: `checkSeedShape(3, …)` passes a schema-3 shape; it fails naming `item_replacements` when the table is missing, and naming `schema_version` when the column is missing or holds 2; `checkSeedShape(2, …)` fails on a schema-3 shape; `resolveReleaseTarget([], 3)` → `{ schema: 3, seedFile: undefined }` and `resolveReleaseTarget(['--schema', '2', '--seed', 'old.db'], 3)` → schema 2 with the file. Update `scripts/curriculum-schema-sync.test.ts` only if it needs the new value.
- [ ] **Step 2: Run** `npm test -- scripts/compile-curriculum.test.ts scripts/curriculum-release.test.ts` → FAIL.
- [ ] **Step 3: Implement.** Docs: `curriculum-releases.md` says the s3 manifest path starts with this release, and that a content fix for old apps is `--schema 2 --seed <a db compiled on main>`; `db-schema-diagram.md` gets the new columns and table.
- [ ] **Step 4: Run** `npm test`, `npm run validate-schema`, `npm run compile-curriculum` → PASS.
- [ ] **Step 5: Commit** `feat(curriculum): schema 3 with schema_version, item_replacements and word cue columns`.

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

Revision 13 (spec §23.3, decision 64) replaces the earlier versions of this task. It is a one-time copy; the sync merge keeps its rules.

**Files:**
- Create: `mobile/src/data/curriculum/replacementRepository.ts`, `mobile/src/core/sync/itemMerges.ts` (the pure step), `mobile/src/data/user/itemMergesAtStart.ts` (the same step in SQL), `mobile/src/data/migrations/023_item_merges.ts` (empty; it only raises the schema number, decision 63)
- Modify: `mobile/src/data/database.ts` (first start, after `convertJlptPreference`, on every device), `mobile/src/core/sync/syncRunner.ts` (step on base, local and remote before `mergeSyncData`), `mobile/src/data/sync/syncSnapshot.ts` (`lookup.itemMerges`), `mobile/src/data/user/restoreBackup.ts` (step before `writeRestore`)
- No change: `mergeSyncData.ts`, `mergeSpecial.ts`, `syncApply.ts`, `backupValidator.ts`, the dialog and every learner write
- Reference: `.workbench/level-preview/migration/r13/` holds a tested draft (`app/`, `app.patch`, `run.sh`). It is local and git-ignored. Review it as a draft.
- Test: `mobile/src/core/sync/itemMerges.test.ts`, `mobile/src/data/sync/itemMerges.sqlite.test.ts`

**Interfaces:**
- Produces:
  - `listReplacements(curriculumDb, kind: 'merge' | 'passage'): Array<{ oldId: string; newId: string; oldSlug: string; oldQuestionIds: string[] }>`.
  - `applyItemMergesToData(data: BackupData, pairs: readonly MergePair[], now?: string): BackupData` (pure, `MergePair = { oldRef: ItemRef; keptRef: ItemRef }`). With no pairs, or with the preference `item_merges_applied` present, it returns the same object. Else, for each pair whose kept word has no status row and no SRS row, it copies the retiring word's rows with only the item reference changed, and it adds the preference (value `1`). The retiring rows stay. No kanji writes.
  - `applyItemMergesAtStart(userDb, pairs): Result<{ copied: number }, AppError>` — the same rule on `user.db`: every column copied by SQL, rows and preference in one `withTransactionSync`.
  - In `syncRunner.ts`: `input = { base: mergeBase && step(mergeBase), local: step(local), remote: step(remoteData) }`. The stored base stays the raw file from the server.
  - **One transaction owner for restore:** `restoreBackup.ts` already runs `writeRestore` and `convertJlptPreference` in one `withTransactionSync`. The pure step changes the parsed backup before that, so there is no nested transaction.
- **The pairs** come from `item_replacements` (`kind = 'merge'`): three number words (四 し `shi-num` → `yon-v`, 七 しち `shichi-num` → `nana-v`, 九 く `ku-num` → `kyuu-v`; decision 21, pending) and the merges of Part A Task 3. 昨夜 and 毎年 have no pair: they only gain an accepted reading. Two retiring words never share a kept word (Part A Task 5 checks the map).
- **Old app versions** (decision 63): the raised schema number makes an old app stop with `sync_update_required` and refuse a new backup with `BACKUP_SCHEMA_TOO_NEW`. Both checks exist today.
- **Known limit** (spec §23.3): two devices, unsynced own progress on the same kept word from before the update, and only one device has it → the status of that word or the copied reviews can disappear with no dialog. The learner's own reviews of the kept word do not. One test pins this limit; do not add a rule for it.

- [ ] **Step 1: Write the failing tests.** Start from `r13/app/itemMerges.sqlite.test.ts` (16 tests on real SQLite with the real repositories, codec and sync runner): every column copied once and no other table touched; a word with its own row left alone, also at a relaunch after a reset; rollback when any write fails; one device studies or resets and the other has untouched copies, both sync orders → no dialog; own progress from before the update wins over a copy; both studied → one dialog, and the choice survives a failed push; a new device; an old backup gets the copies and a backup made after a reset keeps the reset; the schema stop; the known limit. Give each device its own item ids. Add:
  - the pure step: no pairs → the same object; the marker present → the same object; two runs → equal results;
  - an empty account (revision 0) and an unchanged remote (204) on a signed-in device → the pushed file holds the copies and the marker;
  - **only the kana form studied** (メガネ → 眼鏡): the row is copied, no `srs_states` row appears for 眼 or 鏡, and `filterServableItemIds` leaves 眼鏡 out until both kanji are started;
  - **no duplicate credit:** after the copy, `getSrsStageCounts` and the level gate count the pair once (Task 1 skips the retired id);
  - a restore whose write fails leaves `user.db` exactly as before.
- [ ] **Step 2: Run** → FAIL. **Step 3: Implement** and wire the three paths.
- [ ] **Step 4: Run** `npx jest src/core/sync src/core/backup src/data/sync src/data/level src/data/user/restoreBackup src/providers` → PASS. The existing `mergeSyncData`, `mergeScenarios` and `syncRunner` tests must pass unchanged.
- [ ] **Step 5: Commit** `feat(migration): move progress from a merged word to the kept word`.

### Task 5: Level test — a regenerated passage keeps its pass

**Files:**
- Modify: `mobile/src/data/level/levelGate.ts` (`isPassagePassed`)
- Test: `mobile/src/data/level/levelGate.test.ts`

**Interfaces:**
- Consumes: `listReplacements(curriculumDb, 'passage')` (Task 4).
- Produces: `isPassagePassed` is true when every question of the passage has a correct row, **or** a `passage` replacement has `newId === passageId`, a **nonempty** `oldQuestionIds` (revision 5: an empty list would pass vacuously), and a correct row for `oldId` in `passage_practice_results` for every one of them.

- [ ] **Step 1: Write the failing tests:** old passage fully passed → new passage counts as passed and `getLevelTestProgress` counts it; a replacement with an empty `oldQuestionIds` gives no credit; old passage partly answered → not passed, new questions start empty; a kept passage's correct answers still count; `completed_levels` is not changed by any of this.
- [ ] **Step 2: Run** → FAIL. **Step 3: Implement.** **Step 4: Run** → PASS.
- [ ] **Step 5: Commit** `feat(level): count a regenerated passage as passed when its old passage was`.

### Task 6: Catch-up share in the lesson planner

**Files:**
- Modify: `mobile/src/config/constants.ts` (`CATCH_UP_LESSON_SHARE = 0.5`), `mobile/src/core/lesson/lessonPlanner.ts`, `mobile/src/data/lessonPlan.ts` (`buildInput`), `mobile/src/data/curriculum/itemRepository.ts` (`listLessonCandidatePool` also returns `level`)
- Test: `mobile/src/core/lesson/lessonPlanner.test.ts`, `mobile/src/data/lessonPlan.test.ts`

**Interfaces:**
- Produces:
  - `LessonCandidate.catchUp?: { priority: 1 | 2; level: number }` — set for an unstarted pool item with level below the active level that is neither `lowerLevelPart` nor `optedIn`. Priority 1: a word of the active level's test passages (`listPassagesByLevel` + `getPassageWordIds`), or a gate parent of one, two steps deep (kanji, then their radicals), or a gate parent of a **started** word that is not servable (revision 5: a merged kana word, spec §5.6). Priority 2: the rest.
  - `LessonPlanInput.catchUpShare: number`; `LessonPlanInput.startedToday: number` (today's `daily_lesson_log.items_started`, which `lessonPlan.ts` already reads for the allowance; it is synced, so two devices share it).
  - `catchUpQuota(startedToday: number, size: number, share: number): number` = `floor((startedToday + size) × share) − floor(startedToday × share)`. Over one day the quotas add up to `floor(day total × share)` for any lesson size (review, 2026-12-14: a per-lesson `floor(size × 0.5)` gives 2 + 2 + 2 + 2 + 0 = 8 of 21 with 5-item lessons, and 0 for ever with 1-item lessons). No stored catch-up count: a lesson that took more catch-up because the active level had nothing ready is the allowed fill case.
  - `planLesson`: opt-ins and grammar as today; `quota = min(catchUpQuota(...), ready catch-up count)`; the type mix (`allocateTypeSlots`) fills `left() − quota` slots from non-catch-up candidates only, with `remaining` counted from non-catch-up items only; then catch-up fills every slot still left, sorted by priority, type order, level, sort order. **The heavy cap is one cap for the whole lesson** (revision 8): `heavyCap = max(1, round(size / LESSON_HEAVY_PER_ITEMS))`; a catch-up item that is heavy is taken only while the lesson holds fewer than `heavyCap` heavy items (active and catch-up together), with the same `LESSON_HEAVY_LOOKAHEAD`; slots that catch-up cannot fill (none left, or only heavy ones) go back to active work under the same cap; a slot that nothing can fill stays empty (as `planLesson` does today). Revision 7's preview added catch-up items after planning with no heavy check: at level 20, 231 of 3,000 lessons held more heavy items than allowed (spec §17.1); the preview's `planCatchUp` (`simcore.mjs`) is the reference.

- [ ] **Step 1: Write the failing tests:** (revision 8) the heavy cap holds over active and catch-up items together for lesson sizes 1, 3, 5, 10 and 21 at `startedToday` 0, 1, 2, 5 and 13, with ready active work, with no ready active work and with no active candidates; only heavy catch-up items and no ready active work, size 5 → exactly 1 item; `catchUpQuota` with size 5 at `startedToday` 0, 5, 10, 15 and size 1 at 20 → 2, 3, 2, 3, 0 (sum 10); 21 one-item lessons (startedToday 0…20) → sum 10; one 21-item lesson → 10. `planLesson`: 1,700 ready catch-up words + 30 ready active kanji, size 21, startedToday 0 → exactly 10 catch-up items and at least one kanji; a day of 5-item lessons replayed through `planLesson` with `startedToday` advancing → 10 catch-up items in total; priority-1 words come before priority-2 words; no ready active item → 21 catch-up items; size 1 with no ready active item → 1 catch-up item; size 1 at startedToday 0 with a ready active kanji → the kanji; with no catch-up items the plan is the same as before (existing tests pass unchanged); `buildInput` marks a below-level unstarted word as catch-up and a D3 part as not catch-up, and passes `startedToday`.
  Revision 5 adds three cases on the real planner (`buildLessonPlan` with `openTestUserDb` + `seedCurriculum`, not `planLesson` alone): active work available (a day of 5-item lessons gives 10 catch-up items of 21); active work used up after the second lesson (catch-up fills the rest of the day); a partial day (a 5-item lesson closed after 2 items, then lessons go on: the day still gives `floor(total × 0.5)`). And: the 眼 and 眼鏡 case above makes 眼 a priority-1 catch-up item.
- [ ] **Step 2: Run** `npx jest src/core/lesson src/data/lessonPlan` → FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run** → PASS; also `src/data/lessonPlan.ladder.test.ts`.
- [ ] **Step 5: Commit** `feat(lessons): cap catch-up lessons at half of the day, test words first`.

### Task 6a: First session — starter words (revision 5)

**Files:**
- Modify: `mobile/src/core/lesson/lessonPlanner.ts` (`isReadyToLearn`, the pick order), `mobile/src/core/lesson/lessonPlanner.types.ts` (or the file that holds `LessonCandidate`), `mobile/src/data/curriculum/itemRepository.ts` (`listLessonCandidatePool` returns `starter_order`), `mobile/src/data/lessonPlan.ts` (`buildInput`)
- Test: `mobile/src/core/lesson/lessonPlanner.test.ts`, `mobile/src/data/lessonPlan.test.ts`

**Interfaces:**
- Produces:
  - `LessonCandidate.starterOrder: number | null` (from `items.starter_order`).
  - `isReadyToLearn`: a vocabulary candidate with `starterOrder` and no gate parents is ready while the active level is 1, with no `LESSON_VOCAB_OPEN_MIN_KANJI` wait. Every other rule stays: kanji wait for their radicals, grammar for `LESSON_GRAMMAR_OPEN_MIN_VOCAB` words. A starter word has no kanji, so the review rule serves it (the planner stays at least as strict as the review rule).
  - `LessonPlanInput.learner.nothingStarted: boolean` (no SRS row and no study status). When it is true, the plan puts the ready starter words first, by `starterOrder`, up to the lesson size; the type mix fills the rest. Otherwise the starter words take normal word slots.

- [ ] **Step 1: Write the failing tests:** on an empty device at Steady with the real ten starter words, the first planned lesson is こんにちは, はじめまして, よろしく, ありがとう, すみません, in that order (revision 6: the operator's order); with lesson size 3 it is こんにちは, はじめまして, よろしく; with lesson size 1 it is こんにちは, and the next nine one-item lessons still start the starter words in their order (other items may come between them); replaying a Steady day of 5-item lessons starts all 10 starter words in order (the preview's `starter_sizes.mjs` gives the expected lessons); after that lesson the next plan has radicals and the other starter words by the type mix; at level 2 a starter word that is not started waits for 5 kanji as today; a device with one started radical gets today's first-lesson rules; grammar is not planned before 10 words are started; no kanji is planned before its radicals reach Guru; a curriculum with no `starter_order` gives today's plan (existing tests pass unchanged).
- [ ] **Step 2: Run** `cd mobile && npx jest src/core/lesson src/data/lessonPlan` → FAIL.
- [ ] **Step 3: Implement.** **Step 4: Run** → PASS.
- [ ] **Step 5: Commit** `feat(lessons): a new learner's first lesson is the starter greetings`.

### Task 7: Browse — "Below your level, not started" and "Mark all as Known"

**Pending wording only (§20.5, decisions 54 and 59).** In `mobile/src/components/learn/StudyStatusControl.tsx` and its tests, read current SRS presence after the write. With a row show “Your review history is saved. This item stays on its review schedule.” Without one keep “Waiting in your lessons.” Cover Known with and without SRS and In progress with SRS. Assert due date, stage, history and eligibility unchanged by the hint. Do not change the reset action, scheduler, planner or filters.

**Files:**
- Modify: `mobile/src/core/browse/browseFilters.ts` (new facet), `mobile/src/data/curriculum/browseRepository.ts` (condition, `listBrowseItemIds`), `mobile/src/app/(tabs)/browse/index.tsx`, `mobile/src/components/browse/FilterDrawer.tsx`
- Create: `mobile/src/components/browse/MarkKnownSheet.tsx`
- Test: `browseFilters.test.ts`, `browseRepository.test.ts`, `MarkKnownSheet.test.tsx`, `app/(tabs)/browse/index.test.tsx`

**Interfaces:**
- Produces:
  - `BrowseFilters.catchUp: BrowseCatchUpValue[]`, `BrowseCatchUpValue = 'below-level'`, label "Below your level, not started" (spec §5.6 calls the list "Added below your level"; the app cannot tell added from left-over items, so the label says what it shows).
  - `BrowseQueryInput.activeLevel: number`; condition `i.level < ? AND s.item_id IS NULL AND r.item_id IS NULL` (no study status, no SRS row); passages are excluded while this facet is on. The list also holds the parts that active-level items need (D3): the app cannot tell them apart (220 items at level 5, of which 183 are under the catch-up quota).
  - `listBrowseItemIds(userDb, input: BrowseQueryInput): string[]` — every matching item id, no paging.
  - `MarkKnownSheet({ count, visible, onConfirm, onCancel })` — title "Mark N items as Known?", body "They leave your lessons. You can change each one back on its page.", buttons "Mark as Known" / "Cancel".
  - `markKnownIfUnstarted(userDb, ids: string[]): Result<{ updated: number; skipped: number }, AppError>` in `itemStudyStatusRepository.ts` (revision 5): one transaction; inside it, each id is read again and written `known` only when it still has no study status and no SRS row; a changed item is skipped. Record Task 4 origins only for IDs actually written. (`bulkSetStudyStatusKnown` overwrites a changed status, so the sheet does not use it.)
  - The Browse screen shows a "Mark all as Known" button when the facet is on and the count is > 0; confirm calls `markKnownIfUnstarted(userDb, ids)` and refreshes; when `skipped > 0` it says "{updated} marked Known. {skipped} were started meanwhile."

- [ ] **Step 1: Write the failing tests:** the facet returns only unstarted items below the active level (a started one, a known one, an active-level one and a passage are excluded); with search and type filters also on, `listBrowseItemIds` returns the narrowed set; the sheet renders the count and calls `onConfirm`; the screen with 300 matching items writes 300 `known` rows and the list refreshes to empty; **changed while the sheet is open:** after the ids are listed, a lesson starts 1 item (an SRS row) and a sync writes `in_progress` for 1 other, then confirm → `updated === 298`, `skipped === 2`, the two rows are unchanged, and the message shows both numbers.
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

### Task 9: Restore and sync from old slugs on a fresh install

**Files:**
- Create: `mobile/src/data/curriculum/curriculumRefs.ts`
- Modify: `mobile/src/data/user/exportBackup.ts` (`readCurriculumItemIdToRefMap`), `mobile/src/data/user/restoreBackup.ts` (`readCurriculumItemRefToIdMap`, the passage and question id sets), `mobile/src/data/sync/syncSnapshot.ts` (`readCurriculumLookup`)
- Test: `mobile/src/data/user/restoreBackup.replacements.test.ts`, `mobile/src/data/sync/syncSnapshot.test.ts`

**Interfaces:**
- Consumes: `item_replacements` (Task 2), `applyItemMergesToData` (Task 4: already in restore and before the sync merge), `isPassagePassed` (Task 5).
- Produces: `curriculumRefs.ts` exports two SQL strings that the three readers use (sync and async APIs differ, the SQL does not):
  - `ITEM_REFS_SQL` — `SELECT id, item_type, slug FROM curriculum.items UNION ALL SELECT r.old_id, i.item_type, r.old_slug FROM curriculum.item_replacements r JOIN curriculum.items i ON i.id = r.new_id WHERE r.kind = 'merge'` (use `CURRICULUM_ATTACH_ALIAS`).
  - `PASSAGE_REPLACEMENTS_SQL` — `SELECT old_id, old_question_ids FROM curriculum.item_replacements WHERE kind = 'passage'`; the restore and sync passage sets add each `old_id` and every id in `old_question_ids`.
  - So a row keyed by a merged-away slug lands under its old id (the merge step then copies it), and an export or a sync push writes it back under the old slug, so a schema-2 device still reads it. Old passage answers are kept, so a passed passage stays passed (Task 5).

- [ ] **Step 1: Write the failing tests** (a schema-3 test curriculum with one `merge` row and one `passage` row; empty `user.db`, as on a new phone): restore a backup made on schema 2 that holds an SRS row and a study status for the old slug only, and correct answers to every question of the old passage → `unmatchedItemCount` is 0; the kept id has rows equal to the old ones (merge step); `isPassagePassed` of the new passage is true; export again → the backup holds the old-slug rows. Sync: `readCurriculumLookup` → `known.hasItem({ itemType: 'vocabulary', slug: <old slug> })` is true and `refToId` gives the old id; `hasPassageQuestion(old passage id, old question id)` is true; the marker `item_merges_applied` is in the export. Applying a remote file from a schema-2 device with the old-slug row writes it, and the merge step before the sync merge (Task 4) copies it in the same apply.
- [ ] **Step 2: Run** `cd mobile && npx jest src/data/user/restoreBackup src/data/sync/syncSnapshot` → FAIL (the old-slug rows are skipped as unknown).
- [ ] **Step 3: Implement.** Replace the three `SELECT id, item_type, slug FROM … items` reads with `ITEM_REFS_SQL`; add the replaced passage ids to the restore and sync sets.
- [ ] **Step 4: Run** → PASS, and `npx jest src/data/user src/data/sync src/core/sync`.
- [ ] **Step 5: Commit** `fix(sync): map merged and replaced curriculum ids on restore and sync`.

### Task 10: Review cards for words with the same spelling

**Files:**
- Modify: `mobile/src/core/srs/srs.types.ts` (`AnswerKey`), `mobile/src/data/hooks/useReviewQueue.ts` (`buildAnswerKey`, the item query), `mobile/src/core/answer/reviewAnswerEvaluator.ts` (new result `other_word`, `gradeForResult`), `mobile/src/app/review/index.tsx` (handle `other_word` like `wrong_reading_type`), `mobile/src/components/review/ReviewCard.tsx` (cue and register label), `mobile/src/app/item/[id].tsx` (register note)
- Test: `reviewAnswerEvaluator.test.ts`, `useReviewQueue.test.ts`, `ReviewCard.test.tsx`, `mobile/src/app/review/index.test.tsx`, `mobile/src/app/item/[id].test.tsx` (create)

**Interfaces:**
- Consumes: `items.prompt_group`, `items.shared_answers`, `items.review_cue`, `items.review_cue_readings`, `items.register_label`, `items.register_note` (Task 2). Part A gives each word its own card meaning (no "(alt)"; spec §5.1), its group and the group's shared answer types, and a cue for every item whose answers are not all shared, at every level (gate B fails otherwise).
- Produces (revision 5 rules; revision 6 fixes the order of the checks):
  - `AnswerKey.promptGroup?: { cue: string | null; cueReadings: Record<string, string>; otherReadings: string[]; otherMeanings: string[] }` — set when another item has the same `prompt_group` (one query in `useReviewQueue`; never a lookup by `primary_form`, which misses a kana exception such as あめ and 雨); the other items' readings and meanings, minus this item's own.
  - `AnswerKey.acceptedMeanings` / `acceptedReadings` already hold the shared answers (Part A writes them into `accepted`), so a shared answer is simply correct.
  - Evaluator: an answer that is not this item's but matches `otherReadings` / `otherMeanings` returns `{ kind: 'other_word' }`: non-terminal, `gradeForResult` → null, the learner retries, and neither item's SRS row changes. There is no path that counts another item's answer as correct when the cue is missing (revision 4's rule is removed).
  - **Order of the checks** (revision 6): exact match of this item's answers → correct; exact match of another item's answer → `other_word`; then today's typo check of this item (`evaluateMeaning` / the kana typo threshold) → typo retry; else incorrect. The `other_word` check must run **before** the typo check: the app's typo rule takes a sibling's exact answer as a typo of this item in 10 cases of the preview (`answers.mjs`).
  - `ReviewCard` shows `review_cue` under the prompt with the target in bold (the cue text marks it with 【】) and furigana from `review_cue_readings`, and `register_label` as a short visible label (no tooltip, no hover). The item page shows `register_note` (the full JMdict note, for example 私 わたし "slightly formal or feminine").
  - Hint copy for `other_word`: "That is the other {primaryForm}. Look at the example." (one line; the review screen's existing nudge banner).

- [ ] **Step 1: Write the failing tests:**
  - 何: なに (level 2, cue `【何】を食べますか`; revision 6) and なん (cue `これは【何】ですか`), `shared_answers` `["meaning"]`: on the なに reading card, なに → correct, なん → `other_word` (no grade); "what" is correct on both meaning cards.
  - (revision 6) Order of the checks: on the 私 わたし reading card, わたくし → `other_word` (today's kana typo rule allows one edit, so it would call it a typo); on the 中 ちゅう card, じゅう → `other_word`; on the 外 がい meaning card, "outside" (the meaning of 外 そと) → `other_word`, not a typo of "outside ..."; a real typo of this item's own answer ("persn" for 人 "person") → typo; an answer of neither item ("dog") → incorrect.
  - (revision 7) 四 is **one item** with the reading rows よん and し in `accepted_answers` (`useReviewQueue` already accepts every `reading` row of a vocabulary item): よん and し are correct on its reading card, よ is incorrect; "four" is correct on its meaning card; the item has no prompt group, no cue and no `other_word` case; the same for 七 (なな, しち), 九 (きゅう, く), 昨夜 (ゆうべ, さくや) and 毎年 (まいねん, まいとし); the card shows which reading is used where (content); no accepted meaning contains "(alt)". Revision 6 tested 四 し / よん as two items with shared answers.
  - 一日 ついたち ("first day of the month", cue `【一日】、二日`) and いちにち ("one day; all day", cue `【一日】八時間`), no shared answers: いちにち on the ついたち reading card and "one day" on its meaning card → `other_word`; the SRS rows of both items are unchanged after the retry.
  - 本 "book" (cue `これは【本】です`) and 本 "counter" (cue `ペンを二【本】`), both studied and due in one session (mixed queue): "book" on the counter card → `other_word`, then "long objects" → correct; each answer updates only its own item's SRS row.
  - あめ "candy" (a kana exception word) and 雨 あめ "rain" in one `prompt_group`: "rain" on the candy meaning card → `other_word`.
  - `ReviewCard` renders the cue (with furigana) and the register label as visible text (`getByText`), and nothing for a word without them; the item page renders the register note.
- [ ] **Step 2: Run** `cd mobile && npx jest src/core/answer src/data/hooks/useReviewQueue src/components/review src/app/review` → FAIL.
- [ ] **Step 3: Implement.** Keep the kanji `alternateReadings` path as it is; `other_word` is a separate result with its own copy.
- [ ] **Step 4: Run** → PASS; `npm run lint`.
- [ ] **Step 5: Commit** `feat(review): tell same-spelling words apart with a cue and a register label`.

### Task 11: Upgrade fixture — gate A tests 2–10

Step 0 runs **before** Part A Task 9 overwrites the old data; the other steps run after Part A Task 13 (they need the compiled schema-3 `curriculum.db`), and again on the release candidate.

**Files:**
- Create: `mobile/test-support/fixtures/level15-progress.json` (built once **from the Part A Task 0 baseline** by a small script in the test file's header comment: SRS rows for every item of levels 1–14 and half of level 15, `completed_levels` 1–14, `active_level` 15, correct answers for one kept and one replaced passage of level 15, one partly answered passage, and an SRS row for メガネ only), `mobile/src/data/upgrade.restructure.test.ts`
- The replaced passage is **synthetic** until reviewed content supplies a real one: the test adds a `passage` entry to a copy of `replacements.json` for one level-15 passage and compiles a test curriculum with it. When the content project replaces a real passage, the test uses that one, and the gate runs again on the release candidate.

**Interfaces:**
- Consumes: Tasks 1–10, the compiled seed `mobile/assets/curriculum-seed/curriculum.db`, `openTestCurriculumDb`, `openTestUserDb`.

- [ ] **Step 0:** Write the fixture from the baseline and commit it (`test(migration): level-15 progress fixture from the baseline`). It was planned before Part A Task 9 and was **not done then**. `curriculum/_build/baseline/s2-baseline.json` still holds the old ids, levels and passages, so it can be made at any time.
- [ ] **Step 1: Write the tests** (one `it` per spec §5.11 gate A item): (2) open + `applyItemMergesAtStart` with no error; every kept id keeps its SRS row; completed levels and active level stay; `buildLessonPlan` has catch-up items ≤ `catchUpQuota(startedToday, size, 0.5)` when active items are ready; the review queue builds; the level gate counts the new active-level kanji. (3) partial level-test progress as Task 5, on real ids. (4) changed prerequisites: a started kanji whose radicals changed is still servable (`filterServableItemIds`); its new radical is planned before an unstarted kanji that needs it; every started word is servable; an unstarted word whose kanji moved above the active level is not in the pool. (5) merges on real merge pairs with two devices: untouched copies, a reset, own progress on one device, and both studied (spec §23.3), with synthetic histories. (6) new learner: empty `user.db` + seed → no notice, no catch-up, level-1 lessons. (7) schema-2 install with an equal or higher version → covered by Task 3; assert here the end state (notice pending, merge step ran). (8) catch-up over a whole Steady day of 5-item lessons (10 catch-up items of 21 while active items are ready) and mark-all-known on 300 real catch-up items, with 2 started while the sheet is open (298). (9) backup export → restore → equal rows; sync encode → decode → equal rows; a backup made from the level-15 fixture on today's curriculum restores on a fresh schema-3 install with no merged or passage rows dropped (Task 9); a restore whose merge step fails rolls back; メガネ's copied row is not served before 眼 and 鏡 are started, after the restore and after a sync. (10) the real 何, 一日 and 本 items: cues, card meanings and shared answers as in Task 10; the real 四 item accepts よん and し, and a fixture learner who studied only the retiring 四 し sees the progress on 四 after the upgrade (Task 4); (revision 8) that learner then sets 四 to "Not started", and after a relaunch, an export and restore, and a sync with a second fixture device, 四 is still not started; the real 昨夜 and 毎年 items accept さくや and まいとし and have no merge pair. (11) first session: an empty `user.db` with the seed plans こんにちは, はじめまして, よろしく, ありがとう, すみません first (Task 6a; the operator's order, revision 6). (12) two full builds in a row (Part A Task 9 Step 4) gave the same replacement map; the fixture's synthetic passage still counts as passed.
- [ ] **Step 2: Run** `npx jest src/data/upgrade.restructure.test.ts` → fix any failure in the owning task's code, not in the test.
- [ ] **Step 3: Run** the whole suite `cd mobile && npx jest` and `npm run lint` → PASS.
- [ ] **Step 4: Commit** `test(migration): upgrade fixture for the restructured curriculum`.

## Release (operator; not part of this plan's code)

Shopping B was selected for preview (§21). Before release, verify the selected list and require manifest hash and cue approvals, approved JLPT decisions and reviewed passage text and questions (Part A Tasks 5, 10 and 13, §20.6). The remaining release checks (§5.11) still apply. In particular, the operator has approved the final preview in Studio (Part A Task 13) before any content regeneration; run `app-usage-report` again; content gate (levels 1–10 complete and reviewed; a passing review cue for every item of a prompt group whose answers are not all shared, at every level; the reference draft empty; test passages in levels 2–20; grammar sentences of levels 1–20 fixed); every JLPT exception decided (none `pending`); `content_marks.py --release` exits 0; gate A tests pass; app update with the schema-3 seed and the web deploy go out together; the operator runs `release-curriculum.ts --dry-run` once for `s3` (it needs the operator's key, so no test can run it), then signs and publishes the first `s3` release offline.

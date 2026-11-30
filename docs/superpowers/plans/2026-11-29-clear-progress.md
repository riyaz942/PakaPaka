# Clear progress Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a "Clear progress" button with a type-to-confirm sheet to Settings, for signed-out and signed-in learners.

**Architecture:** Reuse `eraseLocalData` and the restore "replace the server file" path (`markPendingReplace` + a manual sync run). Signed in, the erase runs inside the sync provider's `hold()` so no sync run races it, and it keeps the `sync_base` row so the revision survives. The second-device behaviour comes from the existing three-way merge and conflict dialog; only the dialog wording changes.

**Tech Stack:** Expo / React Native, NativeWind semantic tokens, expo-sqlite (sync API in `src/data/user/`, async API in `src/data/sync/`), Jest + Testing Library.

**Spec:** `docs/superpowers/specs/2026-11-29-clear-progress-design.md`

All paths below are under `mobile/`. Run tests with `npx jest <path>` from `mobile/`.

## Global Constraints

- Phrase: `clear my progress`. Match: trim, case-insensitive. No second "Are you sure?" step.
- Button: red (`variant="destructive"`), directly below "Restore from backup", for signed-in and signed-out users.
- Signed out: erase this device only. Signed in: erase this device and replace the server copy.
- After a good clear: `leaveAfterErase()`.
- Keep BYOK keys (secure storage), `curriculum.db`, and the three curriculum install-state preferences (`eraseLocalData` already does).
- Fallible ops return `Result<T, AppError>`; do not throw across async boundaries.
- Semantic NativeWind tokens only; no raw hex. A11y lint rules block merge: label the input and the buttons.
- Never log tokens or the typed text.
- Sync merge rules stay pure in `src/core/sync/`; sync code uses the async SQLite API.

## Review Focus

- Phrase typed with extra spaces, upper case or a non-breaking space must enable the button; a near-miss (`clear my progres`) or empty text must not. (Task 1)
- Cancel then reopen must show an empty box, not the old text. (Task 1)
- Two quick taps on the confirm button must erase once. (Task 4)
- Signed in, the erase fails: no replace mark and no sync run. (Task 3)
- Signed in and offline: the device is erased, the replace mark stays, nothing throws. (Task 3)
- A conflict list where only some items show "removed" must keep the normal dialog wording. (Task 5)

---

### Task 1: Phrase match and the confirm sheet

**Files:**
- Create: `src/components/settings/clearProgressPhrase.ts`, `src/components/settings/clearProgressPhrase.test.ts`
- Create: `src/components/settings/ClearProgressSheet.tsx`, `src/components/settings/ClearProgressSheet.test.tsx`

**Interfaces:**
- Produces: `CLEAR_PROGRESS_PHRASE = 'clear my progress'`; `matchesClearPhrase(input: string): boolean`; `ClearProgressSheet` with props `{ visible: boolean; signedIn: boolean; busy: boolean; error: string | null; onConfirm: () => void; onCancel: () => void }`. Test IDs: `clear-progress-sheet`, `clear-progress-input`, `clear-progress-confirm`, `clear-progress-cancel`.

- [ ] **Step 1: Write the failing phrase tests** in `clearProgressPhrase.test.ts`: `matchesClearPhrase('clear my progress')`, `'  CLEAR My Progress  '` and `'clear my progress'` (non-breaking space) are `true`; `''`, `'clear my progres'`, `'clear my progress now'`, `'clear  my progress'` (two spaces) are `false`.
- [ ] **Step 2: Run** `npx jest src/components/settings/clearProgressPhrase.test.ts`. Expected: FAIL (module missing).
- [ ] **Step 3: Implement** `matchesClearPhrase` in `clearProgressPhrase.ts`: replace non-breaking spaces with normal spaces, trim, lower-case, then compare to the constant.
- [ ] **Step 4: Run the phrase test.** Expected: PASS.
- [ ] **Step 5: Write the failing sheet tests** in `ClearProgressSheet.test.tsx` (model the render setup on `SignOutSheet`'s test or `AccountSettingsSection.test.tsx`):
  - Renders the title "Clear progress?", the line "This erases all your progress on this device. You cannot undo it. Back up first if you want to keep it.", and the input with `accessibilityLabel` "Type clear my progress to confirm".
  - `signedIn={false}`: the text "Your synced copy will be erased too" is absent. `signedIn={true}`: the text "Your synced copy will be erased too, and your other devices will be cleared the next time they sync. If you are offline now, your synced copy is erased the next time this device syncs." is present.
  - Confirm is disabled until the typed text matches; pressing it then calls `onConfirm` once. While disabled, pressing does not call `onConfirm`.
  - `busy={true}`: confirm and cancel disabled, confirm label "Clearing…".
  - `error="x"` shows the text `x`.
  - Cancel calls `onCancel`. Re-render with `visible` false then true: the input is empty again.
- [ ] **Step 6: Run the sheet test.** Expected: FAIL.
- [ ] **Step 7: Implement `ClearProgressSheet`**, following `SignOutSheet.tsx`'s `Modal` + `useSheetFrame` layout. Local `useState` for the text, cleared when `visible` turns false. `TextInput` with the semantic-token classes already used for inputs in `ByokSettingsSection` (copy its class string). Confirm is `Button variant="destructive" label="Clear progress"` with `disabled={busy || !matchesClearPhrase(text)}`; Cancel is `variant="ghost"`. `onRequestClose` calls `onCancel` only when not busy.
- [ ] **Step 8: Run both tests.** Expected: PASS.
- [ ] **Step 9: Commit** `feat(settings): clear-progress confirm sheet with typed phrase`.

---

### Task 2: `eraseLocalData` can keep `sync_base`

**Files:**
- Modify: `src/data/user/restoreBackup.ts` (`eraseLocalData`, around line 706)
- Test: `src/data/user/restoreBackup.test.ts` (the `eraseLocalData` describe, around line 883)

**Interfaces:**
- Produces: `eraseLocalData(userDb: SQLiteDatabase, options?: { keepSyncBase?: boolean }): Result<void, AppError>`. With no options it behaves as today (deletes `sync_base`).

- [ ] **Step 1: Write the failing test** `eraseLocalData keeps sync_base when asked`: insert a `sync_base` row (id 1, revision 3, as in the existing test), call `eraseLocalData(userDb, { keepSyncBase: true })`, expect the row still there with `revision` 3 and `srs_states` empty. Keep the existing "empties sync_base" test unchanged.
- [ ] **Step 2: Run** `npx jest src/data/user/restoreBackup.test.ts -t eraseLocalData`. Expected: the new test FAILS.
- [ ] **Step 3: Implement:** skip the `DELETE FROM sync_base` when `options?.keepSyncBase` is true. Update the doc comment to say why (the signed-in clear marks a replace on top of the existing revision).
- [ ] **Step 4: Run the same command.** Expected: all `eraseLocalData` tests PASS.
- [ ] **Step 5: Commit** `feat(data): eraseLocalData can keep the sync base`.

---

### Task 3: `clearProgress` on the sync provider

**Files:**
- Modify: `src/providers/SyncProvider.tsx` (`SyncContextValue` type near line 59; new method beside `replaceRemoteAfterRestore`, line 348)
- Modify: every test helper that builds a `SyncContextValue` (`src/components/settings/AccountSettingsSection.test.tsx:36`, `src/app/(tabs)/settings/index.test.tsx:53`, any other that `npm run typecheck` flags) — add `clearProgress`.
- Test: `src/providers/SyncProvider.test.tsx`

**Interfaces:**
- Produces: `SyncContextValue.clearProgress(erase: () => Result<void, AppError>): Promise<Result<void, AppError>>`.
- Behaviour: inside `hold()`, call `erase()`. If it fails, return its failure and do nothing else. Otherwise `readSyncSnapshot(userDb)`, then `markPendingReplace(userDb, snapshot.data, carriedKeysOf(snapshot.data, snapshot.data, known))`, then `run('manual')`. Return `{ ok: true, value: undefined }` once the erase and the mark are done, even if the run reports a network error (the error goes to provider state as today; the mark stays so the next sync pushes). When not signed in, call `erase()` and return its result (no mark, no run). Share the mark-and-run code with `replaceRemoteAfterRestore` rather than copying it.

- [ ] **Step 1: Write failing tests** in `SyncProvider.test.tsx`, modelled on `replaceRemoteAfterRestore marks pending replace then runs`:
  - Signed in, snapshot empty: `erase` is called once; then `readSyncSnapshot`, `markPendingReplace` (called with the empty snapshot data), `run('manual')`, in that order (check `invocationCallOrder`).
  - Signed in, `erase` returns `{ ok: false, ... }`: result is that failure; `markPendingReplace` and `run('manual')` are not called after the open run.
  - Signed in, `readSyncSnapshot` fails: result is not ok; no mark.
  - Signed in, the manual run resolves with an error (offline): result `ok: true`, `markPendingReplace` was called, no throw.
  - Signed out: `erase` called, `markPendingReplace` not called.
  - A run still in flight when `clearProgress` is called finishes before `erase` starts (assert `erase` is called after the run promise resolves; use the same deferred-run helper the file already uses for `hold` tests, or add one).
- [ ] **Step 2: Run** `npx jest src/providers/SyncProvider.test.tsx`. Expected: new tests FAIL.
- [ ] **Step 3: Implement** the method and the type. Add `clearProgress` to the context value.
- [ ] **Step 4: Update the other test helpers** and run `npm run typecheck`. Expected: no errors.
- [ ] **Step 5: Run** `npx jest src/providers/SyncProvider.test.tsx src/components/settings`. Expected: PASS.
- [ ] **Step 6: Commit** `feat(sync): clearProgress erases the device and marks a replace`.

---

### Task 4: The button and the handler in Settings

**Files:**
- Modify: `src/app/(tabs)/settings/index.tsx` (state near line 209; handler near `handleEraseLocalData`, line 460; button after the restore helper text, around line 722)
- Test: `src/app/(tabs)/settings/index.test.tsx`

**Interfaces:**
- Consumes: `ClearProgressSheet` (Task 1), `eraseLocalData(userDb, { keepSyncBase })` (Task 2), `useSync().clearProgress` (Task 3), `leaveAfterErase`.
- Test IDs: button `settings-backup-clear-button`.

- [ ] **Step 1: Write failing tests** in `index.test.tsx` (the file already mocks `useAccount`, `useSync` and `expo-router`; add `clearProgress` to the `useSync` mock and mock `eraseLocalData` and `leaveAfterErase` as the existing restore tests do):
  - The button with label "Clear progress" renders for `mockAccountStatus` `'signed_out'` and `'signed_in'`.
  - Pressing it opens the sheet (`clear-progress-sheet`); nothing is erased yet.
  - Signed out, type the phrase, press confirm: `eraseLocalData` called with `(mockUserDb, { keepSyncBase: false })`, `clearProgress` not called, `leaveAfterErase` called once.
  - Signed in: `clearProgress` called once with a function; calling that function calls `eraseLocalData(mockUserDb, { keepSyncBase: true })`; `leaveAfterErase` called after `clearProgress` resolves.
  - Erase fails (signed out) or `clearProgress` resolves `ok: false`: the sheet stays open, shows the error text (`userMessage`), `leaveAfterErase` not called.
  - Wrong phrase: confirm stays disabled; nothing erased.
  - Two quick presses on confirm: `eraseLocalData` / `clearProgress` called once.
  - Cancel closes the sheet; nothing erased.
- [ ] **Step 2: Run** `npx jest "src/app/(tabs)/settings/index.test.tsx"`. Expected: new tests FAIL.
- [ ] **Step 3: Implement.** State: `clearSheetOpen`, `isClearing`, `clearError`. `handleConfirmClearProgress` as an async handler: return at once if `isClearing`; set busy; `signedIn = account.status === 'signed_in'`; `erase = () => eraseLocalData(userDb, { keepSyncBase: signedIn })`; `result = signedIn ? await sync.clearProgress(erase) : erase()`; on failure set `clearError` to `userMessage ?? message` and stop busy; on success `clearBackupPreview()`, close the sheet, `leaveAfterErase()`. Render a `Button variant="destructive" label="Clear progress"` below the restore helper text with `className="mt-space-md w-full"`, plus a muted caption: "Erases all progress on this device. Back up first." Render `ClearProgressSheet` next to the other sheets. The existing `handleEraseLocalData` stays as is.
- [ ] **Step 4: Run the settings test file.** Expected: PASS (existing tests unchanged).
- [ ] **Step 5: Run** `npm run typecheck && npm run lint`. Expected: clean (fix a11y findings, do not suppress).
- [ ] **Step 6: Commit** `feat(settings): Clear progress button for signed-in and signed-out learners`.

---

### Task 5: Second device — wording and a merge pin

**Files:**
- Modify: `src/components/sync/SyncConflictDialog.tsx`
- Test: `src/components/sync/SyncConflictDialog.test.tsx`, `src/core/sync/mergeSyncData.test.ts`

**Interfaces:**
- Consumes: `ConflictEntry` (`remoteUpdatedAt: string | null`).
- Rule: `otherDeviceCleared = conflicts.length > 0 && conflicts.every((e) => e.remoteUpdatedAt === null)`.

- [ ] **Step 1: Write the failing merge tests** in `mergeSyncData.test.ts` (use that file's existing data builders):
  - Base has two `srsStates` rows; local equals base; remote is empty → `conflicts` is `[]` and `merged.srsStates` is empty (the unchanged device clears itself).
  - Same, but local changed one row → exactly one `item` conflict with `remoteUpdatedAt: null` and a non-null `localUpdatedAt`; the unchanged row is gone from `merged`.
  - With choice `'local'` the changed item's rows stay; with choice `'remote'` they are removed.
- [ ] **Step 2: Write the failing dialog tests:** every entry has `remoteUpdatedAt: null` → title "Progress cleared on another device", body mentions the other device cleared its progress, buttons "Keep progress on this device" and "Clear this device"; test IDs `sync-conflict-keep-local` and `sync-conflict-use-remote` unchanged and still call `chooseConflict('local')` / `chooseConflict('remote')`. Mixed list (one null, one set) and a normal list → the existing title and button labels.
- [ ] **Step 3: Run** `npx jest src/core/sync/mergeSyncData.test.ts src/components/sync/SyncConflictDialog.test.tsx`. Expected: merge tests probably PASS already (they pin existing behaviour); dialog tests FAIL. If a merge test fails, stop and tell the operator: the second-device rule needs a merge change that this plan does not cover.
- [ ] **Step 4: Implement** the rule and the cleared wording in `SyncConflictDialog.tsx`. Body: "Another device cleared its progress. These items changed on this device after that. Keep them here, or clear this device too. All other changes are already merged."
- [ ] **Step 5: Run the same command.** Expected: PASS.
- [ ] **Step 6: Commit** `feat(sync): conflict dialog says when another device cleared its progress`.

---

### Task 6: Docs and full check

**Files:**
- Modify: `docs/working-history.md` (add a row for this plan; status Done after Step 3)
- Modify: `docs/superpowers/specs/2026-11-29-clear-progress-design.md` (status line: built)

- [ ] **Step 1:** Add the row to `docs/working-history.md`, with a link to the plan and spec and a line on the known limit (non-item tables can keep a little activity from a second device).
- [ ] **Step 2: Run** `npm run typecheck && npm run lint && npx jest`. Expected: all pass. Report any failure with its output; do not hide a pre-existing failure.
- [ ] **Step 3: Manual check on web or a device** (the operator does this; live and phone checks are not covered by tests): signed out → clear → onboarding, keys kept; signed in with two devices → clear on one, other (unchanged) clears, other (studied) shows the new dialog.
- [ ] **Step 4: Commit** `docs: working history for clear progress`.

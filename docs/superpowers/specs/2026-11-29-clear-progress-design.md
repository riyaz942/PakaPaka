# Clear progress (Settings) — short design

Status: built 2026-11-29 (plan: `docs/superpowers/plans/2026-11-29-clear-progress.md`). Manual check on web or a device still to do.

## Intent and why

A learner who uses the app offline, or without an account, has no way to start over. Today the only erase path is "Sign out and erase my data", which needs an account. "Reset onboarding" is dev-only and keeps progress. The operator wants a "Clear progress" button next to "Back up my progress" and "Restore from backup".

## Goals

- A red "Clear progress" button directly below "Restore from backup" in the Backup section of Settings. It shows for signed-in and signed-out users.
- A type-to-confirm sheet (like deleting a GitHub repo). The confirm button stays off until the learner types the phrase `clear my progress`. Match: trim, case-insensitive.
- Signed out (offline mode): erase progress on this device only.
- Signed in: erase this device and replace the server copy with an empty file, the same way "Restore from backup" replaces it.
- After the clear, go to onboarding (same as the existing erase, `leaveAfterErase`).
- Second device after a signed-in clear:
  - Not changed since its last sync: the three-way merge takes the empty server copy, so it clears itself.
  - Studied since its last sync: the existing conflict dialog opens. When every conflicting item shows "Other device: removed", the dialog says the other device cleared its progress. The choices read "Keep progress on this device" and "Clear this device".

## Non-goals and anti-goals

- No second "Are you sure?" step. Typing the phrase is the guard.
- No new server route. The replace path for restore is reused.
- No change to the merge rules. They already treat a missing row as a value.
- Must not delete BYOK keys (secure storage) or `curriculum.db`. Must keep the curriculum install state (same as `eraseLocalData`).
- Must never log tokens or the phrase-entry text beyond what the app already logs (none).

## Approaches considered

1. **Reuse `eraseLocalData` and the restore replace path (chosen).** Smallest change; the learner sees one behaviour for restore and clear.
2. Local-only clear when signed in. Rejected: the next sync pulls the old progress back.
3. A new "reset" server route. Rejected: a second way to replace the file, with its own bugs, and the server boundary stays simpler without it.

## Constraints and builder notes

- `eraseLocalData` runs `DELETE FROM sync_base`. `markPendingReplace` keeps the revision only if the row still exists, so the signed-in path must not delete `sync_base` before marking; a revision of 0 would push against the wrong revision. The plan must settle this (an erase variant that keeps `sync_base`, or reading the revision first).
- The empty file given to `replaceRemoteAfterRestore` must match what `user.db` holds after the erase (the preserved preference keys stay).
- If the learner is offline when they clear while signed in: this device is erased at once, the mark stays, and the next sync pushes the empty file. The sheet says this.
- Sync code uses the async SQLite API (`src/data/sync/`); merge rules stay pure in `src/core/sync/`.
- Styling uses semantic NativeWind tokens; no raw hex. Reuse `Modal` + `useSheetFrame` like `SignOutSheet`, and `Button` with `variant="destructive"`.
- A11y lint rules block merge: label the text input and the buttons.

## Known limit

Non-item tables (counters, daily log, streak, cognitive load, passage answers) merge by their own rules, not through the dialog. A second device that studied after the clear can keep a little activity in those tables. The item progress follows the dialog choice.

## Tests

- Phrase match (case, spaces, near-miss) and button off until it matches.
- Signed out: erases local data, no sync call, goes to onboarding.
- Signed in: erases local data, marks replace with an empty file, runs a sync; offline keeps the mark.
- Wrong phrase or Cancel: nothing erased.
- Merge: second device unchanged → clears; second device changed → conflict entries with `remoteUpdatedAt: null`.
- Conflict dialog: the "cleared on another device" wording appears only when every entry has no remote time.

## Left to the builder

Component names and file split; exact sheet wording beyond what is above; how to keep `sync_base` through the signed-in erase.

import { act, render, waitFor } from '@testing-library/react-native';
import React from 'react';
import { AppState, type AppStateStatus } from 'react-native';

import type { AccountSession } from '@/core/account/account.types';
import { accountError } from '@/core/account/apiClient';
import type { BackupData } from '@/core/backup/backup.types';
import { carriedKeysOf } from '@/core/sync/mergeSyncData';
import type { ConflictChoice, ConflictEntry } from '@/core/sync/sync.types';
import { toSyncData } from '@/core/sync/syncFile';
import { syncError, syncErrorMessage } from '@/core/sync/syncMessages';
import type { SyncPorts, SyncRunResult, SyncTrigger } from '@/core/sync/syncRunner';
import { emptySyncData, fullSampleData } from '@/core/sync/syncSamples.testutil';
import { convertJlptPreference } from '@/data/level/convertJlptPreference';
import { applySyncMerge } from '@/data/sync/syncApply';
import {
  clearSyncBase,
  markPendingReplace,
  readSyncBase,
  readSyncStatus,
} from '@/data/sync/syncBaseStore';
import { readSyncSnapshot, type SyncSnapshot } from '@/data/sync/syncSnapshot';
import { SyncProvider, useSync, type SyncContextValue } from '@/providers/SyncProvider';

jest.mock('expo-constants', () => ({
  __esModule: true,
  default: { expoConfig: { extra: { google: { webClientId: 'web-id', iosClientId: 'ios-id' } } } },
}));
jest.mock('expo-device', () => ({ __esModule: true, modelName: 'Pixel 9' }));

const mockRefresh = jest.fn(async () => undefined);
let mockStatus: 'signed_out' | 'loading' | 'signed_in' = 'signed_out';
let mockSessionEnded = false;
jest.mock('@/providers/AccountProvider', () => ({
  useAccount: () => ({ status: mockStatus, sessionEnded: mockSessionEnded, refresh: mockRefresh }),
}));

const mockUserDb = { name: 'user.db' };
const mockCurriculumDb = { name: 'curriculum.db' };
jest.mock('@/data/hooks/useDatabase', () => ({
  useDatabase: () => ({ curriculumDb: mockCurriculumDb, userDb: mockUserDb }),
}));

jest.mock('@/data/sync/syncSnapshot', () => ({ readSyncSnapshot: jest.fn() }));
jest.mock('@/data/sync/syncApply', () => ({ applySyncMerge: jest.fn() }));
jest.mock('@/data/level/convertJlptPreference', () => ({
  convertJlptPreference: jest.fn(() => ({ ok: true, value: undefined })),
}));
jest.mock('@/data/sync/syncBaseStore', () => ({
  readSyncBase: jest.fn(),
  writeSyncBase: jest.fn(),
  markPendingReplace: jest.fn(),
  readSyncStatus: jest.fn(),
  writeSyncError: jest.fn(),
  clearSyncBase: jest.fn(),
}));

let mockPorts: SyncPorts;
const mockRun = jest.fn<Promise<SyncRunResult>, [SyncTrigger]>();
// Like the real runner: a signed-out run is skipped before any other port is called.
jest.mock('@/core/sync/syncRunner', () => ({
  createSyncRunner: (ports: SyncPorts) => {
    mockPorts = ports;
    return {
      run: async (trigger: SyncTrigger): Promise<SyncRunResult> =>
        (await ports.isSignedIn())
          ? mockRun(trigger)
          : { status: 'skipped', error: null, changedLocal: false },
    };
  },
}));

const UP_TO_DATE: SyncRunResult = { status: 'up_to_date', error: null, changedLocal: false };
const ENTRIES: ConflictEntry[] = [
  {
    kind: 'item',
    item: { itemType: 'kanji', slug: 'water' },
    localUpdatedAt: '2026-11-16T08:00:00.000Z',
    remoteUpdatedAt: '2026-11-16T09:00:00.000Z',
  },
];

/** A promise the test settles by hand. */
function deferred<T>() {
  let resolve!: (value: T) => void;
  const promise = new Promise<T>((done) => {
    resolve = done;
  });
  return { promise, resolve };
}
const SYNCED_AT = '2026-11-17T10:00:00.000Z';

function fakeSession(): jest.Mocked<AccountSession> {
  return {
    isSignedIn: jest.fn(),
    signIn: jest.fn(),
    getAccount: jest.fn(),
    removeDevice: jest.fn(),
    signOut: jest.fn(),
    signOutEverywhere: jest.fn(),
    deleteAccount: jest.fn(),
    request: jest.fn(),
  } as jest.Mocked<AccountSession>;
}

let latest: SyncContextValue;
function Probe() {
  latest = useSync();
  return null;
}

function renderProvider(session: AccountSession = fakeSession()) {
  const tree = () => (
    <SyncProvider session={session}>
      <Probe />
    </SyncProvider>
  );
  const view = render(tree());
  return { ...view, rerenderTree: () => view.rerender(tree()) };
}

let appStateHandlers: ((state: AppStateStatus) => void)[];
let appStateRemoves: jest.Mock[];
let addListenerSpy: jest.SpyInstance;
let fetchSpy: jest.Mock;

beforeEach(() => {
  jest.clearAllMocks();
  mockStatus = 'signed_out';
  mockSessionEnded = false;
  mockRun.mockResolvedValue(UP_TO_DATE);
  jest.mocked(readSyncStatus).mockResolvedValue({
    ok: true,
    value: { lastSyncedAt: SYNCED_AT, lastErrorCode: null },
  });
  jest.mocked(clearSyncBase).mockResolvedValue({ ok: true, value: undefined });
  jest.mocked(markPendingReplace).mockResolvedValue({ ok: true, value: undefined });
  appStateHandlers = [];
  appStateRemoves = [];
  addListenerSpy = jest.spyOn(AppState, 'addEventListener').mockImplementation((_type, handler) => {
    appStateHandlers.push(handler as (state: AppStateStatus) => void);
    const remove = jest.fn();
    appStateRemoves.push(remove);
    return { remove } as unknown as ReturnType<typeof AppState.addEventListener>;
  });
  fetchSpy = jest.fn();
  global.fetch = fetchSpy as unknown as typeof fetch;
});

afterEach(() => addListenerSpy.mockRestore());

describe('SyncProvider', () => {
  it('signed out: no fetch, no snapshot read, no AppState listener', async () => {
    const session = fakeSession();
    renderProvider(session);
    await act(async () => {});
    await act(async () => {
      latest.beginStudy();
      latest.endStudy();
      await latest.syncNow();
      await latest.runBeforeReview();
      await latest.replaceRemoteAfterRestore(fullSampleData());
    });
    // The session_end run of endStudy starts on the next tick.
    await act(() => new Promise((resolve) => setTimeout(resolve, 10)));

    expect(mockRun).not.toHaveBeenCalled();
    expect(fetchSpy).not.toHaveBeenCalled();
    expect(session.request).not.toHaveBeenCalled();
    expect(readSyncSnapshot).not.toHaveBeenCalled();
    expect(readSyncStatus).not.toHaveBeenCalled();
    expect(markPendingReplace).not.toHaveBeenCalled();
    expect(addListenerSpy).not.toHaveBeenCalled();
    expect(await mockPorts.isSignedIn()).toBe(false);
    expect(latest.phase).toBe('idle');
    expect(latest.lastSyncedAt).toBeNull();
  });

  it('signed in on mount → one run with trigger open', async () => {
    mockStatus = 'signed_in';
    renderProvider();

    await waitFor(() => expect(latest.lastSyncedAt).toBe(SYNCED_AT));
    expect(mockRun).toHaveBeenCalledTimes(1);
    expect(mockRun).toHaveBeenCalledWith('open');
    expect(await mockPorts.isSignedIn()).toBe(true);
  });

  // Spec §7.4 / §7.9: an old-shape remote or a merged completed_levels can leave the active
  // level wrong; the conversion runs after an apply that changed rows.
  it('applyMerge runs the level conversion after an apply that changed rows', async () => {
    mockStatus = 'signed_in';
    renderProvider();
    await waitFor(() => expect(latest.lastSyncedAt).toBe(SYNCED_AT));
    const args = {} as Parameters<SyncPorts['applyMerge']>[0];

    jest.mocked(applySyncMerge).mockResolvedValueOnce({ ok: true, value: { changedRows: 3 } });
    await expect(mockPorts.applyMerge(args)).resolves.toEqual({ ok: true, value: { changedRows: 3 } });
    expect(applySyncMerge).toHaveBeenCalledWith(mockUserDb, args);
    expect(convertJlptPreference).toHaveBeenCalledTimes(1);
    expect(convertJlptPreference).toHaveBeenCalledWith(mockCurriculumDb, mockUserDb);

    jest.mocked(applySyncMerge).mockResolvedValueOnce({ ok: true, value: { changedRows: 0 } });
    await mockPorts.applyMerge(args);
    const failed = { ok: false as const, error: syncError('sync_local_changed') };
    jest.mocked(applySyncMerge).mockResolvedValueOnce(failed);
    await expect(mockPorts.applyMerge(args)).resolves.toBe(failed);
    expect(convertJlptPreference).toHaveBeenCalledTimes(1);
  });

  it('status change to signed_out clears the base', async () => {
    mockStatus = 'signed_in';
    const { rerenderTree } = renderProvider();
    await waitFor(() => expect(latest.lastSyncedAt).toBe(SYNCED_AT));

    mockStatus = 'signed_out';
    rerenderTree();

    await waitFor(() => expect(clearSyncBase).toHaveBeenCalledWith(mockUserDb));
    expect(latest.lastSyncedAt).toBeNull();
    expect(latest.error).toBeNull();
    expect(await mockPorts.isSignedIn()).toBe(false);
  });

  it('AppState background → run with trigger background', async () => {
    mockStatus = 'signed_in';
    renderProvider();
    await waitFor(() => expect(mockRun).toHaveBeenCalledWith('open'));
    expect(appStateHandlers).toHaveLength(1);

    await act(async () => appStateHandlers[0]('active'));
    expect(mockRun).toHaveBeenCalledTimes(1);

    await act(async () => appStateHandlers[0]('background'));
    expect(mockRun).toHaveBeenCalledTimes(2);
    expect(mockRun).toHaveBeenLastCalledWith('background');
  });

  it('conflict: conflicts is set until chooseConflict, then the run continues', async () => {
    const entries = ENTRIES;
    let chosen: ConflictChoice | null = null;
    mockRun.mockImplementation(async () => {
      chosen = await mockPorts.askConflict(entries);
      return { status: 'merged', error: null, changedLocal: false };
    });
    mockStatus = 'signed_in';
    renderProvider();

    await waitFor(() => expect(latest.conflicts).toEqual(entries));
    expect(chosen).toBeNull();

    act(() => latest.chooseConflict('remote'));

    await waitFor(() => expect(chosen).toBe('remote'));
    expect(latest.conflicts).toBeNull();
  });

  it('appliedVersion rises after a run that changed local rows', async () => {
    mockRun.mockResolvedValueOnce({ status: 'pulled', error: null, changedLocal: true });
    mockStatus = 'signed_in';
    renderProvider();

    await waitFor(() => expect(latest.appliedVersion).toBe(1));

    await act(() => latest.syncNow());
    expect(mockRun).toHaveBeenLastCalledWith('manual');
    expect(latest.appliedVersion).toBe(1);
  });

  it('replaceRemoteAfterRestore marks pending replace then runs', async () => {
    const restored = fullSampleData();
    const snapshot: SyncSnapshot = {
      data: restored,
      schemaVersion: 22,
      lookup: {
        idToRef: new Map(),
        refToId: new Map(),
        known: { hasItem: () => true, hasPassageQuestion: () => true },
        curriculumVersion: '1.0.0',
      },
    };
    jest.mocked(readSyncSnapshot).mockResolvedValue({ ok: true, value: snapshot });
    mockStatus = 'signed_in';
    renderProvider();
    await waitFor(() => expect(mockRun).toHaveBeenCalledWith('open'));

    await act(() => latest.replaceRemoteAfterRestore(restored));

    const file: BackupData = toSyncData(restored);
    expect(readSyncSnapshot).toHaveBeenCalledWith(mockUserDb);
    expect(markPendingReplace).toHaveBeenCalledWith(
      mockUserDb,
      file,
      carriedKeysOf(file, restored, snapshot.lookup.known),
    );
    expect(mockRun).toHaveBeenLastCalledWith('manual');
    expect(jest.mocked(markPendingReplace).mock.invocationCallOrder[0]).toBeLessThan(
      mockRun.mock.invocationCallOrder[1],
    );
  });

  describe('clearProgress', () => {
    function snapshotOf(data: BackupData): SyncSnapshot {
      return {
        data,
        schemaVersion: 22,
        lookup: {
          idToRef: new Map(),
          refToId: new Map(),
          known: { hasItem: () => true, hasPassageQuestion: () => true },
          curriculumVersion: '1.0.0',
        },
      };
    }
    const okErase = () => jest.fn(() => ({ ok: true as const, value: undefined }));

    it('signed in: erases, reads the snapshot, marks a replace, then runs', async () => {
      const snapshot = snapshotOf(emptySyncData());
      jest.mocked(readSyncSnapshot).mockResolvedValue({ ok: true, value: snapshot });
      mockStatus = 'signed_in';
      renderProvider();
      await waitFor(() => expect(mockRun).toHaveBeenCalledWith('open'));
      const erase = okErase();

      let result: Awaited<ReturnType<SyncContextValue['clearProgress']>> | undefined;
      await act(async () => {
        result = await latest.clearProgress(erase);
      });

      expect(result).toEqual({ ok: true, value: undefined });
      expect(erase).toHaveBeenCalledTimes(1);
      expect(markPendingReplace).toHaveBeenCalledWith(
        mockUserDb,
        emptySyncData(),
        carriedKeysOf(emptySyncData(), emptySyncData(), snapshot.lookup.known),
      );
      expect(mockRun).toHaveBeenLastCalledWith('manual');
      const order = (mock: jest.Mock) => mock.mock.invocationCallOrder[0];
      expect(order(erase)).toBeLessThan(order(jest.mocked(readSyncSnapshot)));
      expect(order(jest.mocked(readSyncSnapshot))).toBeLessThan(
        order(jest.mocked(markPendingReplace)),
      );
      expect(order(jest.mocked(markPendingReplace))).toBeLessThan(mockRun.mock.invocationCallOrder[1]);
    });

    it('signed in: the marked file leaves out device-only preferences', async () => {
      const data: BackupData = {
        ...emptySyncData(),
        userPreferences: [
          { key: 'installed_curriculum_version', value: '2.0.0', updatedAt: SYNCED_AT },
          { key: 'session_intensity', value: 'steady', updatedAt: SYNCED_AT },
        ],
      };
      jest.mocked(readSyncSnapshot).mockResolvedValue({ ok: true, value: snapshotOf(data) });
      mockStatus = 'signed_in';
      renderProvider();
      await waitFor(() => expect(mockRun).toHaveBeenCalledWith('open'));

      await act(async () => {
        await latest.clearProgress(okErase());
      });

      const marked = jest.mocked(markPendingReplace).mock.calls[0][1];
      expect(marked.userPreferences.map((row) => row.key)).toEqual(['session_intensity']);
    });

    it('signed in: a failed erase returns its failure, with no mark and no run', async () => {
      mockStatus = 'signed_in';
      renderProvider();
      await waitFor(() => expect(mockRun).toHaveBeenCalledWith('open'));
      const failed = { ok: false as const, error: syncError('sync_local_failed', 'boom') };

      let result: Awaited<ReturnType<SyncContextValue['clearProgress']>> | undefined;
      await act(async () => {
        result = await latest.clearProgress(() => failed);
      });

      expect(result).toBe(failed);
      expect(readSyncSnapshot).not.toHaveBeenCalled();
      expect(markPendingReplace).not.toHaveBeenCalled();
      expect(mockRun).toHaveBeenCalledTimes(1);
    });

    it('signed in: a failed snapshot read returns not ok, with no mark', async () => {
      jest
        .mocked(readSyncSnapshot)
        .mockResolvedValue({ ok: false, error: syncError('sync_local_failed', 'boom') });
      mockStatus = 'signed_in';
      renderProvider();
      await waitFor(() => expect(mockRun).toHaveBeenCalledWith('open'));

      let result: Awaited<ReturnType<SyncContextValue['clearProgress']>> | undefined;
      await act(async () => {
        result = await latest.clearProgress(okErase());
      });

      expect(result?.ok).toBe(false);
      expect(markPendingReplace).not.toHaveBeenCalled();
      expect(mockRun).toHaveBeenCalledTimes(1);
    });

    it('signed in and offline: the mark stays, the result is ok, nothing throws', async () => {
      jest
        .mocked(readSyncSnapshot)
        .mockResolvedValue({ ok: true, value: snapshotOf(emptySyncData()) });
      mockStatus = 'signed_in';
      renderProvider();
      await waitFor(() => expect(mockRun).toHaveBeenCalledWith('open'));
      mockRun.mockResolvedValueOnce({
        status: 'error',
        error: accountError('network'),
        changedLocal: false,
      });

      let result: Awaited<ReturnType<SyncContextValue['clearProgress']>> | undefined;
      await act(async () => {
        result = await latest.clearProgress(okErase());
      });

      expect(result).toEqual({ ok: true, value: undefined });
      expect(markPendingReplace).toHaveBeenCalledTimes(1);
      expect(mockRun).toHaveBeenLastCalledWith('manual');
    });

    it('signed out: erases and nothing else', async () => {
      renderProvider();
      await act(async () => {});
      const erase = okErase();

      let result: Awaited<ReturnType<SyncContextValue['clearProgress']>> | undefined;
      await act(async () => {
        result = await latest.clearProgress(erase);
      });

      expect(result).toEqual({ ok: true, value: undefined });
      expect(erase).toHaveBeenCalledTimes(1);
      expect(readSyncSnapshot).not.toHaveBeenCalled();
      expect(markPendingReplace).not.toHaveBeenCalled();
      expect(mockRun).not.toHaveBeenCalled();
    });

    it('waits for a run that is still going before it erases', async () => {
      jest
        .mocked(readSyncSnapshot)
        .mockResolvedValue({ ok: true, value: snapshotOf(emptySyncData()) });
      const open = deferred<SyncRunResult>();
      mockRun.mockReturnValueOnce(open.promise);
      mockStatus = 'signed_in';
      renderProvider();
      await waitFor(() => expect(mockRun).toHaveBeenCalledWith('open'));
      const erase = okErase();

      let pending!: Promise<unknown>;
      await act(async () => {
        pending = latest.clearProgress(erase);
        await new Promise((resolve) => setTimeout(resolve, 10));
      });
      expect(erase).not.toHaveBeenCalled();

      await act(async () => {
        open.resolve(UP_TO_DATE);
        await pending;
      });
      expect(erase).toHaveBeenCalledTimes(1);
    });
  });

  it('firstRun is running during the open run and ok after it', async () => {
    const open = deferred<SyncRunResult>();
    mockRun.mockReturnValueOnce(open.promise);
    mockStatus = 'signed_in';
    renderProvider();

    await waitFor(() => expect(mockRun).toHaveBeenCalledWith('open'));
    expect(latest.firstRun).toBe('running');

    await act(async () => open.resolve(UP_TO_DATE));

    await waitFor(() => expect(latest.firstRun).toBe('ok'));
  });

  it('firstRun is failed when the open run fails, and retryFirstRun runs again', async () => {
    mockRun.mockResolvedValueOnce({
      status: 'error',
      error: accountError('network'),
      changedLocal: false,
    });
    mockStatus = 'signed_in';
    renderProvider();

    await waitFor(() => expect(latest.firstRun).toBe('failed'));
    expect(mockRun).toHaveBeenCalledTimes(1);

    await act(() => latest.retryFirstRun());

    expect(latest.firstRun).toBe('ok');
    expect(mockRun).toHaveBeenCalledTimes(2);
    expect(mockRun).toHaveBeenLastCalledWith('manual');
  });

  it('firstRun is none when signed out', async () => {
    const session = fakeSession();
    renderProvider(session);
    await act(async () => {});

    expect(latest.firstRun).toBe('none');
    expect(mockRun).not.toHaveBeenCalled();
    expect(fetchSpy).not.toHaveBeenCalled();
    expect(session.request).not.toHaveBeenCalled();
  });

  it('a run from an earlier sign-in does not set firstRun for the new one', async () => {
    const first = deferred<SyncRunResult>();
    const second = deferred<SyncRunResult>();
    mockRun.mockReturnValueOnce(first.promise).mockReturnValueOnce(second.promise);
    mockStatus = 'signed_in';
    const { rerenderTree } = renderProvider();
    await waitFor(() => expect(mockRun).toHaveBeenCalledTimes(1));

    mockStatus = 'signed_out';
    rerenderTree();
    mockStatus = 'signed_in';
    rerenderTree();
    expect(latest.firstRun).toBe('running');

    await act(async () => first.resolve(UP_TO_DATE));
    await waitFor(() => expect(mockRun).toHaveBeenCalledTimes(2));
    await act(() => new Promise((resolve) => setTimeout(resolve, 10)));
    expect(latest.firstRun).toBe('running');

    await act(async () => second.resolve(UP_TO_DATE));
    await waitFor(() => expect(latest.firstRun).toBe('ok'));
  });

  it('retryFirstRun does nothing when signed out', async () => {
    renderProvider();
    await act(async () => {});

    await act(() => latest.retryFirstRun());

    expect(latest.firstRun).toBe('none');
    expect(mockRun).not.toHaveBeenCalled();
  });

  it('syncBeforeSignOut resolves true after a pushed run and false after an error', async () => {
    mockStatus = 'signed_in';
    renderProvider();
    await waitFor(() => expect(latest.firstRun).toBe('ok'));

    mockRun.mockResolvedValueOnce({ status: 'pushed', error: null, changedLocal: false });
    let pushed: boolean | undefined;
    await act(async () => {
      pushed = await latest.syncBeforeSignOut();
    });
    expect(pushed).toBe(true);
    expect(mockRun).toHaveBeenLastCalledWith('manual');

    mockRun.mockResolvedValueOnce({
      status: 'error',
      error: accountError('network'),
      changedLocal: false,
    });
    let failed: boolean | undefined;
    await act(async () => {
      failed = await latest.syncBeforeSignOut();
    });
    expect(failed).toBe(false);
  });

  it('syncBeforeSignOut waits for the conflict choice and resolves true after it', async () => {
    mockStatus = 'signed_in';
    renderProvider();
    await waitFor(() => expect(latest.firstRun).toBe('ok'));
    mockRun.mockImplementationOnce(async () => {
      await mockPorts.askConflict(ENTRIES);
      return { status: 'merged', error: null, changedLocal: false };
    });

    let result: boolean | undefined;
    let promise!: Promise<boolean>;
    act(() => {
      promise = latest.syncBeforeSignOut().then((value) => {
        result = value;
        return value;
      });
    });

    await waitFor(() => expect(latest.conflicts).toEqual(ENTRIES));
    await act(() => new Promise((resolve) => setTimeout(resolve, 10)));
    expect(result).toBeUndefined();

    act(() => latest.chooseConflict('local'));
    await act(async () => {
      await promise;
    });

    expect(result).toBe(true);
  });

  it('endStudy starts a session_end run after the current tick', async () => {
    mockStatus = 'signed_in';
    renderProvider();
    await waitFor(() => expect(mockRun).toHaveBeenCalledWith('open'));

    act(() => latest.beginStudy());
    expect(mockPorts.isStudyActive()).toBe(true);

    act(() => latest.endStudy());
    expect(mockPorts.isStudyActive()).toBe(false);
    expect(mockRun).not.toHaveBeenCalledWith('session_end');

    await waitFor(() => expect(mockRun).toHaveBeenCalledWith('session_end'));
  });

  it('a session_ended run refreshes the account and shows no sync error', async () => {
    mockRun.mockResolvedValueOnce({
      status: 'error',
      error: accountError('session_ended'),
      changedLocal: false,
    });
    mockStatus = 'signed_in';
    renderProvider();

    await waitFor(() => expect(mockRefresh).toHaveBeenCalledTimes(1));
    expect(latest.error).toBeNull();
  });

  it('a failed run shows its message', async () => {
    mockRun.mockResolvedValueOnce({
      status: 'error',
      error: accountError('paused'),
      changedLocal: false,
    });
    mockStatus = 'signed_in';
    renderProvider();

    await waitFor(() =>
      expect(latest.error).toBe(
        'Sync is paused until tomorrow — your progress is safe on this device.',
      ),
    );
    expect(mockRefresh).not.toHaveBeenCalled();
  });

  it('sign-out while the conflict dialog waits ends the run and clears the base', async () => {
    let chosen: ConflictChoice | null | undefined;
    mockRun.mockImplementation(async () => {
      chosen = await mockPorts.askConflict(ENTRIES);
      return chosen === null
        ? { status: 'skipped', error: null, changedLocal: false }
        : { status: 'merged', error: null, changedLocal: true };
    });
    mockStatus = 'signed_in';
    const { rerenderTree } = renderProvider();
    await waitFor(() => expect(latest.conflicts).toEqual(ENTRIES));
    const statusReads = jest.mocked(readSyncStatus).mock.calls.length;

    mockStatus = 'signed_out';
    rerenderTree();

    await waitFor(() => expect(clearSyncBase).toHaveBeenCalledWith(mockUserDb));
    expect(chosen).toBeNull();
    expect(latest.conflicts).toBeNull();
    expect(latest.appliedVersion).toBe(0);
    // The run that ended after the sign-out reads and shows nothing.
    expect(readSyncStatus).toHaveBeenCalledTimes(statusReads);
  });

  it('a new sign-in waits for the old base clear', async () => {
    mockStatus = 'signed_in';
    const { rerenderTree } = renderProvider();
    await waitFor(() => expect(mockRun).toHaveBeenCalledTimes(1));

    const clear = deferred<{ ok: true; value: undefined }>();
    jest.mocked(clearSyncBase).mockReturnValueOnce(clear.promise);
    mockStatus = 'signed_out';
    rerenderTree();
    await waitFor(() => expect(clearSyncBase).toHaveBeenCalledTimes(1));
    mockStatus = 'signed_in';
    rerenderTree();
    await act(() => new Promise((resolve) => setTimeout(resolve, 10)));
    expect(mockRun).toHaveBeenCalledTimes(1);

    await act(async () => clear.resolve({ ok: true, value: undefined }));

    await waitFor(() => expect(mockRun).toHaveBeenCalledTimes(2));
    expect(mockRun).toHaveBeenLastCalledWith('open');
  });

  it('a failed base clear is tried once more at the next run, then shows its error', async () => {
    mockStatus = 'signed_in';
    const { rerenderTree } = renderProvider();
    await waitFor(() => expect(mockRun).toHaveBeenCalledTimes(1));
    const failed = { ok: false as const, error: syncError('sync_local_failed') };
    jest.mocked(clearSyncBase).mockResolvedValueOnce(failed).mockResolvedValueOnce(failed);

    mockStatus = 'signed_out';
    rerenderTree();
    await waitFor(() => expect(clearSyncBase).toHaveBeenCalledTimes(1));
    mockStatus = 'signed_in';
    rerenderTree();

    await waitFor(() => expect(latest.error).toBe(syncErrorMessage('sync_local_failed')));
    expect(clearSyncBase).toHaveBeenCalledTimes(2);
    expect(mockRun).toHaveBeenCalledTimes(1);

    await act(() => latest.syncNow());
    expect(clearSyncBase).toHaveBeenCalledTimes(3);
    expect(mockRun).toHaveBeenCalledTimes(2);
    expect(mockRun).toHaveBeenLastCalledWith('manual');
  });

  it('the AppState listener is removed on sign-out', async () => {
    mockStatus = 'signed_in';
    const { rerenderTree } = renderProvider();
    await waitFor(() => expect(appStateRemoves).toHaveLength(1));

    mockStatus = 'signed_out';
    rerenderTree();

    expect(appStateRemoves[0]).toHaveBeenCalledTimes(1);
  });

  it('unmount removes the AppState listener, ends a waiting conflict and cancels a pending session_end run', async () => {
    let chosen: ConflictChoice | null | undefined;
    mockRun.mockImplementationOnce(async () => {
      chosen = await mockPorts.askConflict(ENTRIES);
      return { status: 'skipped', error: null, changedLocal: false };
    });
    mockStatus = 'signed_in';
    const { unmount } = renderProvider();
    await waitFor(() => expect(latest.conflicts).toEqual(ENTRIES));

    act(() => {
      latest.beginStudy();
      latest.endStudy();
    });
    const statusReads = jest.mocked(readSyncStatus).mock.calls.length;
    unmount();
    await act(() => new Promise((resolve) => setTimeout(resolve, 10)));

    expect(appStateRemoves[0]).toHaveBeenCalledTimes(1);
    expect(chosen).toBeNull();
    // The run the unmount ended reads nothing.
    expect(readSyncStatus).toHaveBeenCalledTimes(statusReads);
    expect(mockRun).not.toHaveBeenCalledWith('session_end');
  });

  describe('a session that ends elsewhere', () => {
    function snapshotOf(data: BackupData): SyncSnapshot {
      return {
        data,
        schemaVersion: 22,
        lookup: {
          idToRef: new Map(),
          refToId: new Map(),
          known: { hasItem: () => true, hasPassageQuestion: () => true },
          curriculumVersion: '1.0.0',
        },
      };
    }

    async function endSession(session: AccountSession, sessionEnded: boolean) {
      mockStatus = 'signed_in';
      const view = renderProvider(session);
      await waitFor(() => expect(mockRun).toHaveBeenCalledWith('open'));
      mockStatus = 'signed_out';
      mockSessionEnded = sessionEnded;
      view.rerenderTree();
      await waitFor(() => expect(clearSyncBase).toHaveBeenCalledWith(mockUserDb));
      return view;
    }

    it('a session that ends with nothing unsynced sets sessionEnd to erase', async () => {
      jest.mocked(readSyncSnapshot).mockResolvedValue({ ok: true, value: snapshotOf(fullSampleData()) });
      jest.mocked(readSyncBase).mockResolvedValue({
        ok: true,
        value: { revision: 4, data: fullSampleData(), pendingReplace: false, carried: {} },
      });
      const session = fakeSession();

      await endSession(session, true);

      await waitFor(() => expect(latest.sessionEnd).toBe('erase'));
      // The check reads the base before the sign-out clears it.
      expect(jest.mocked(readSyncBase).mock.invocationCallOrder[0]).toBeLessThan(
        jest.mocked(clearSyncBase).mock.invocationCallOrder[0],
      );
      expect(readSyncSnapshot).toHaveBeenCalledWith(mockUserDb);
      expect(session.request).not.toHaveBeenCalled();
      expect(fetchSpy).not.toHaveBeenCalled();
    });

    it('a session that ends with unsynced changes sets sessionEnd to ask', async () => {
      jest.mocked(readSyncSnapshot).mockResolvedValue({ ok: true, value: snapshotOf(fullSampleData()) });
      jest.mocked(readSyncBase).mockResolvedValue({ ok: true, value: null });
      const { rerenderTree } = await endSession(fakeSession(), true);

      await waitFor(() => expect(latest.sessionEnd).toBe('ask'));

      // A sign-in ends the question.
      mockStatus = 'signed_in';
      mockSessionEnded = false;
      rerenderTree();
      await waitFor(() => expect(latest.sessionEnd).toBe('none'));
    });

    it('a user sign-out leaves sessionEnd none', async () => {
      await endSession(fakeSession(), false);
      await act(() => new Promise((resolve) => setTimeout(resolve, 10)));

      expect(latest.sessionEnd).toBe('none');
      expect(readSyncSnapshot).not.toHaveBeenCalled();
      expect(readSyncBase).not.toHaveBeenCalled();
    });

    it('a session that ends during a study session sets sessionEnd to ask', async () => {
      jest.mocked(readSyncSnapshot).mockResolvedValue({ ok: true, value: snapshotOf(fullSampleData()) });
      jest.mocked(readSyncBase).mockResolvedValue({
        ok: true,
        value: { revision: 4, data: fullSampleData(), pendingReplace: false, carried: {} },
      });
      mockStatus = 'signed_in';
      const { rerenderTree } = renderProvider();
      await waitFor(() => expect(mockRun).toHaveBeenCalledWith('open'));
      act(() => latest.beginStudy());

      mockStatus = 'signed_out';
      mockSessionEnded = true;
      rerenderTree();
      await waitFor(() => expect(clearSyncBase).toHaveBeenCalledWith(mockUserDb));

      expect(latest.sessionEnd).toBe('ask');
    });

    it('a sign-in while the check runs does not set sessionEnd', async () => {
      const baseRead = deferred<Awaited<ReturnType<typeof readSyncBase>>>();
      jest.mocked(readSyncBase).mockReturnValueOnce(baseRead.promise);
      jest.mocked(readSyncSnapshot).mockResolvedValue({ ok: true, value: snapshotOf(fullSampleData()) });
      mockStatus = 'signed_in';
      const { rerenderTree } = renderProvider();
      await waitFor(() => expect(mockRun).toHaveBeenCalledWith('open'));

      mockStatus = 'signed_out';
      mockSessionEnded = true;
      rerenderTree();
      await waitFor(() => expect(readSyncBase).toHaveBeenCalledTimes(1));
      mockStatus = 'signed_in';
      mockSessionEnded = false;
      rerenderTree();
      await act(async () =>
        baseRead.resolve({
          ok: true,
          value: { revision: 4, data: fullSampleData(), pendingReplace: false, carried: {} },
        }),
      );

      await waitFor(() => expect(clearSyncBase).toHaveBeenCalledWith(mockUserDb));
      await act(() => new Promise((resolve) => setTimeout(resolve, 10)));
      expect(latest.sessionEnd).toBe('none');
    });

    it('a read error sets sessionEnd to ask', async () => {
      jest.mocked(readSyncSnapshot).mockResolvedValue({ ok: true, value: snapshotOf(fullSampleData()) });
      jest
        .mocked(readSyncBase)
        .mockResolvedValue({ ok: false, error: syncError('sync_local_failed') });

      await endSession(fakeSession(), true);

      await waitFor(() => expect(latest.sessionEnd).toBe('ask'));
    });

    it('a sign-in after a session ended during study keeps study active', async () => {
      jest.mocked(readSyncSnapshot).mockResolvedValue({ ok: true, value: snapshotOf(fullSampleData()) });
      jest.mocked(readSyncBase).mockResolvedValue({
        ok: true,
        value: { revision: 4, data: fullSampleData(), pendingReplace: false, carried: {} },
      });
      const studyActive: boolean[] = [];
      mockRun.mockImplementation(async () => {
        studyActive.push(mockPorts.isStudyActive());
        return UP_TO_DATE;
      });
      mockStatus = 'signed_in';
      const { rerenderTree } = renderProvider();
      await waitFor(() => expect(mockRun).toHaveBeenCalledWith('open'));
      act(() => latest.beginStudy());

      mockStatus = 'signed_out';
      mockSessionEnded = true;
      rerenderTree();
      await waitFor(() => expect(latest.sessionEnd).toBe('ask'));

      // "Sign in to sync it" while the review is still open under the screen.
      mockStatus = 'signed_in';
      mockSessionEnded = false;
      rerenderTree();
      await waitFor(() => expect(mockRun).toHaveBeenCalledTimes(2));

      // The first open run ran before the review began; the second runs while it is open.
      expect(studyActive).toEqual([false, true]);
      expect(mockPorts.isStudyActive()).toBe(true);
    });

    it('a study session begun while the check waits sets sessionEnd to ask', async () => {
      jest.mocked(readSyncSnapshot).mockResolvedValue({ ok: true, value: snapshotOf(fullSampleData()) });
      jest.mocked(readSyncBase).mockResolvedValue({
        ok: true,
        value: { revision: 4, data: fullSampleData(), pendingReplace: false, carried: {} },
      });
      // The run before a review is still going when the session ends.
      const beforeReview = deferred<SyncRunResult>();
      mockStatus = 'signed_in';
      const { rerenderTree } = renderProvider();
      await waitFor(() => expect(mockRun).toHaveBeenCalledWith('open'));
      mockRun.mockReturnValueOnce(beforeReview.promise);
      act(() => {
        void latest.runBeforeReview();
      });
      await waitFor(() => expect(mockRun).toHaveBeenCalledWith('before_review'));

      mockStatus = 'signed_out';
      mockSessionEnded = true;
      rerenderTree();
      // The review opens before the check runs.
      act(() => latest.beginStudy());
      await act(async () => beforeReview.resolve(UP_TO_DATE));

      await waitFor(() => expect(clearSyncBase).toHaveBeenCalledWith(mockUserDb));
      expect(latest.sessionEnd).toBe('ask');
    });
  });
});

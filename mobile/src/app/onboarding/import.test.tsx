import { act, fireEvent, render, screen, waitFor } from '@testing-library/react-native';
import { openDatabaseAsync } from 'expo-sqlite';
import React from 'react';
import { Platform } from 'react-native';
import { SafeAreaProvider } from 'react-native-safe-area-context';

import { __mockResetSecureStore } from '../../../__mocks__/expo-secure-store';
import { __mockResetSqlite } from '../../../__mocks__/expo-sqlite';

import { migration001Initial } from '@/data/migrations/001_initial';
import { runMigrations } from '@/data/migrations/migrationRunner';
import {
  getActiveLevel,
  getOnboardingPath,
  setOnboardingCompleted,
  setOnboardingPath,
} from '@/data/user/preferencesRepository';
import { clearBackupPreview, getBackupPreview } from '@/data/import/importPreviewStore';
import { DatabaseContext, type DatabaseContextValue } from '@/providers/DatabaseContext';

import ImportScreen from './import';

const mockPush = jest.fn();
const mockBack = jest.fn();

jest.mock('expo-router', () => ({
  router: {
    push: (...args: unknown[]) => mockPush(...args),
    back: (...args: unknown[]) => mockBack(...args),
  },
}));

const mockGetDocumentAsync = jest.fn();

jest.mock('expo-document-picker', () => ({
  getDocumentAsync: (options: unknown) => mockGetDocumentAsync(options),
}));

const mockPreviewRestore = jest.fn();

jest.mock('@/data/user/restoreBackup', () => ({
  previewRestore: (db: unknown, uri: string) => mockPreviewRestore(db, uri),
}));

const mockSaveImportCredential = jest.fn();
const mockPreviewWaniKaniImport = jest.fn();

jest.mock('@/data/user/credentialStore', () => ({
  saveImportCredential: (...args: unknown[]) => mockSaveImportCredential(...args),
}));

jest.mock('@/data/user/importRepository', () => ({
  previewWaniKaniImport: (...args: unknown[]) => mockPreviewWaniKaniImport(...args),
  previewBunproImport: jest.fn(),
  previewAnkiImport: jest.fn(),
}));

const NETWORK_NOTICE =
  'Requires a one-time internet connection. Data stays on your device after import.';

function renderImportScreen(userDb: Awaited<ReturnType<typeof openDatabaseAsync>>) {
  const contextValue: DatabaseContextValue = {
    curriculumDb: userDb,
    userDb,
    isReady: true,
    error: null,
  };

  return render(
    <SafeAreaProvider
      initialMetrics={{
        frame: { x: 0, y: 0, width: 390, height: 844 },
        insets: { top: 0, left: 0, right: 0, bottom: 0 },
      }}>
      <DatabaseContext.Provider value={contextValue}>
        <ImportScreen />
      </DatabaseContext.Provider>
    </SafeAreaProvider>,
  );
}

describe('ImportScreen', () => {
  beforeEach(async () => {
    __mockResetSqlite();
    __mockResetSecureStore();
    mockPush.mockClear();
    mockBack.mockClear();
    mockGetDocumentAsync.mockReset();
    mockPreviewRestore.mockReset();
    clearBackupPreview();
  });

  async function createUserDb() {
    const db = await openDatabaseAsync('user.db');
    const result = runMigrations(db, [migration001Initial]);
    expect(result.ok).toBe(true);
    return db;
  }

  it('shows FR50 network notice on the WaniKani panel', async () => {
    const db = await createUserDb();
    renderImportScreen(db);

    expect(screen.getByText(NETWORK_NOTICE)).toBeTruthy();
  });

  it('sends the WaniKani key straight to the preview and never stores it', async () => {
    mockPreviewWaniKaniImport.mockResolvedValue({
      ok: true,
      value: {
        source: 'wanikani',
        mapped: [],
        unmatched: [],
        summary: { source: 'wanikani', mappedCount: 0, unmatchedCount: 0, burnedCount: 0, apprenticeCount: 0 },
      },
    });
    const db = await createUserDb();
    renderImportScreen(db);

    fireEvent.changeText(screen.getByLabelText('WaniKani API key'), 'wk-key');
    fireEvent.press(screen.getByText('Import from WaniKani'));

    await waitFor(() => expect(mockPush).toHaveBeenCalledWith('./import-summary'));
    expect(mockPreviewWaniKaniImport).toHaveBeenCalledWith(db, 'wk-key');
    expect(mockSaveImportCredential).not.toHaveBeenCalled();
  });

  it('hides "Mark manually instead" when onboarding is already done', async () => {
    const db = await createUserDb();
    setOnboardingCompleted(db);
    renderImportScreen(db);

    expect(screen.queryByText('Mark manually instead')).toBeNull();
  });

  it('shows FR50 network notice on the Bunpro panel', async () => {
    const db = await createUserDb();
    renderImportScreen(db);

    fireEvent.press(screen.getByText('Bunpro'));

    expect(screen.getByText(NETWORK_NOTICE)).toBeTruthy();
  });

  it('shows on-device copy on the Anki panel', async () => {
    const db = await createUserDb();
    renderImportScreen(db);

    fireEvent.press(screen.getByText('Anki'));

    expect(
      screen.getByText('Your deck file is processed entirely on this device. No data is sent to any server.'),
    ).toBeTruthy();
  });

  it('routes skip import to intensity with manual onboarding path', async () => {
    const db = await createUserDb();
    setOnboardingPath(db, 'import');
    renderImportScreen(db);

    fireEvent.press(screen.getByRole('button', { name: 'Mark manually instead' }));

    // Placement (the manual path) suggests the start level; skipping writes none.
    expect(getActiveLevel(db)).toBeNull();
    expect(getOnboardingPath(db)).toBe('manual');
    expect(mockPush).toHaveBeenCalledWith('/onboarding/intensity');
  });

  it('asks for no JLPT level (the start level comes from what was imported)', async () => {
    const db = await createUserDb();
    renderImportScreen(db);

    expect(screen.queryByTestId('import-jlpt-picker')).toBeNull();
    expect(screen.queryByText('What level are you studying toward?')).toBeNull();
    expect(screen.queryByText(/JLPT/)).toBeNull();
  });

  describe('PakaPaka backup restore (Story 9.2, AC7)', () => {
    it('offers restore alongside the third-party sources', async () => {
      const db = await createUserDb();
      renderImportScreen(db);

      expect(screen.getByTestId('onboarding-import-restore-backup')).toBeTruthy();
      expect(screen.getByText(/not another study tool/)).toBeTruthy();
    });

    it('previews the picked backup without asking for a level', async () => {
      mockGetDocumentAsync.mockResolvedValue({
        canceled: false,
        assets: [{ uri: 'file:///picked/pakapaka-backup.json.gz' }],
      });
      const previewValue = { bundle: {}, unmatchedSlugs: [], summary: { itemCount: 5 } };
      mockPreviewRestore.mockResolvedValue({ ok: true, value: previewValue });

      const db = await createUserDb();
      renderImportScreen(db);

      // The backup carries the level (active_level, or starting_jlpt_level in an old file).
      fireEvent.press(screen.getByTestId('onboarding-import-restore-backup'));

      await waitFor(() => {
        expect(mockPush).toHaveBeenCalledWith('./import-summary');
      });
      expect(mockPreviewRestore).toHaveBeenCalledWith(db, 'file:///picked/pakapaka-backup.json.gz');
      expect(getBackupPreview()).toBe(previewValue);
    });

    it('does not navigate if the learner left during preview', async () => {
      let resolvePreview: (value: unknown) => void = () => {};
      mockPreviewRestore.mockImplementation(
        () =>
          new Promise((resolve) => {
            resolvePreview = resolve;
          }),
      );
      mockGetDocumentAsync.mockResolvedValue({
        canceled: false,
        assets: [{ uri: 'file:///picked/pakapaka-backup.json.gz' }],
      });

      const db = await createUserDb();
      const { unmount } = renderImportScreen(db);
      fireEvent.press(screen.getByTestId('onboarding-import-restore-backup'));

      await waitFor(() => {
        expect(mockPreviewRestore).toHaveBeenCalled();
      });
      unmount();

      await act(async () => {
        resolvePreview({
          ok: true,
          value: { bundle: {}, unmatchedSlugs: [], summary: { itemCount: 5 } },
        });
      });

      expect(mockPush).not.toHaveBeenCalled();
      expect(getBackupPreview()).toBeNull();
    });

    it('treats a cancelled picker as a no-op', async () => {
      mockGetDocumentAsync.mockResolvedValue({ canceled: true });

      const db = await createUserDb();
      renderImportScreen(db);

      fireEvent.press(screen.getByTestId('onboarding-import-restore-backup'));

      await waitFor(() => {
        expect(mockGetDocumentAsync).toHaveBeenCalled();
      });
      expect(mockPreviewRestore).not.toHaveBeenCalled();
      expect(mockPush).not.toHaveBeenCalled();
    });

    it('shows a corrupt-file message instead of navigating', async () => {
      mockGetDocumentAsync.mockResolvedValue({
        canceled: false,
        assets: [{ uri: 'file:///picked/notes.txt' }],
      });
      mockPreviewRestore.mockResolvedValue({
        ok: false,
        error: {
          code: 'BACKUP_INVALID_GZIP',
          message: 'incorrect header check',
          userMessage: 'That file is not a PakaPaka backup. Pick the .json.gz file you exported.',
        },
      });

      const db = await createUserDb();
      renderImportScreen(db);

      fireEvent.press(screen.getByTestId('onboarding-import-restore-backup'));

      await waitFor(() => {
        expect(screen.getByText(/not a PakaPaka backup/)).toBeTruthy();
      });
      expect(mockPush).not.toHaveBeenCalled();
      expect(getBackupPreview()).toBeNull();
    });
  });

  describe('on web', () => {
    afterEach(() => {
      Object.defineProperty(Platform, 'OS', { value: 'ios', configurable: true });
    });

    it('offers WaniKani, Bunpro and Anki on native', async () => {
      const db = await createUserDb();
      renderImportScreen(db);

      expect(screen.getByText('WaniKani')).toBeTruthy();
      expect(screen.getByText('Bunpro')).toBeTruthy();
      expect(screen.getByText('Anki')).toBeTruthy();
    });

    it('offers WaniKani and the backup restore, not Bunpro or Anki', async () => {
      Object.defineProperty(Platform, 'OS', { value: 'web', configurable: true });
      const db = await createUserDb();
      renderImportScreen(db);

      expect(screen.queryByText('Bunpro')).toBeNull();
      expect(screen.queryByText('Anki')).toBeNull();
      expect(screen.getByLabelText('WaniKani API key')).toBeTruthy();
      expect(screen.getByText('Import from WaniKani')).toBeTruthy();
      expect(screen.getByTestId('onboarding-import-restore-backup')).toBeTruthy();
      expect(screen.queryByText(/secure storage/)).toBeNull();
    });
  });
});

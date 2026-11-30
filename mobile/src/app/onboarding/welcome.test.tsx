import { fireEvent, render, screen } from '@testing-library/react-native';
import { openDatabaseAsync } from 'expo-sqlite';
import React from 'react';
import { Platform } from 'react-native';
import { SafeAreaProvider } from 'react-native-safe-area-context';

import { __mockResetSqlite } from '../../../__mocks__/expo-sqlite';

import { migration001Initial } from '@/data/migrations/001_initial';
import { runMigrations } from '@/data/migrations/migrationRunner';
import {
  getActiveLevel,
  getOnboardingPath,
  setActiveLevel,
} from '@/data/user/preferencesRepository';
import { DatabaseContext, type DatabaseContextValue } from '@/providers/DatabaseContext';

import WelcomeScreen from './welcome';

const mockPush = jest.fn();
const mockReplace = jest.fn();

jest.mock('expo-router', () => ({
  router: {
    push: (...args: unknown[]) => mockPush(...args),
    replace: (...args: unknown[]) => mockReplace(...args),
  },
}));

const mockSignIn = jest.fn();
const mockAccount: { status: string; error: string | null } = {
  status: 'signed_in',
  error: null,
};

jest.mock('@/providers/AccountProvider', () => ({
  useAccount: () => ({
    status: mockAccount.status,
    error: mockAccount.error,
    signIn: (...args: unknown[]) => mockSignIn(...args),
  }),
}));

function renderWelcomeScreen(userDb: Awaited<ReturnType<typeof openDatabaseAsync>>) {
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
        <WelcomeScreen />
      </DatabaseContext.Provider>
    </SafeAreaProvider>,
  );
}

describe('WelcomeScreen', () => {
  beforeEach(async () => {
    __mockResetSqlite();
    mockPush.mockClear();
    mockReplace.mockClear();
    mockSignIn.mockClear();
    mockAccount.status = 'signed_in';
    mockAccount.error = null;
  });

  async function createUserDb() {
    const db = await openDatabaseAsync('user.db');
    const result = runMigrations(db, [migration001Initial]);
    expect(result.ok).toBe(true);
    return db;
  }

  it('navigates to import when the existing knowledge card is pressed', async () => {
    const db = await createUserDb();
    renderWelcomeScreen(db);

    fireEvent.press(screen.getByTestId('path-import'));

    expect(mockPush).toHaveBeenCalledWith('/onboarding/import');
    expect(getOnboardingPath(db)).toBe('import');
  });

  it('shows the existing knowledge framing on the import card', async () => {
    const db = await createUserDb();
    renderWelcomeScreen(db);

    expect(screen.getByText('I have existing knowledge')).toBeTruthy();
  });

  it('tells users the app does not teach hiragana or katakana', async () => {
    const db = await createUserDb();
    renderWelcomeScreen(db);

    expect(screen.getByTestId('kana-note')).toHaveTextContent(/hiragana or katakana/);
  });

  it('New to Japanese sets active level 1 and routes to intensity', async () => {
    const db = await createUserDb();
    // A level written earlier (back navigation from a later step) is reset.
    setActiveLevel(db, 7);
    renderWelcomeScreen(db);

    expect(screen.getByText('New to Japanese')).toBeTruthy();
    fireEvent.press(screen.getByTestId('path-beginner'));
    fireEvent.press(screen.getByRole('button', { name: 'Continue' }));

    expect(getActiveLevel(db)).toBe(1);
    expect(getOnboardingPath(db)).toBe('beginner');
    expect(mockPush).toHaveBeenCalledWith('/onboarding/intensity');
  });

  it('I know some Japanese takes the placement path and leaves the level to placement', async () => {
    const db = await createUserDb();
    renderWelcomeScreen(db);

    fireEvent.press(screen.getByTestId('path-intermediate'));
    fireEvent.press(screen.getByRole('button', { name: 'Continue' }));

    expect(getOnboardingPath(db)).toBe('manual');
    expect(getActiveLevel(db)).toBeNull();
    expect(mockPush).toHaveBeenCalledWith('/onboarding/intensity');
  });

  it('asks for no JLPT level', async () => {
    const db = await createUserDb();
    renderWelcomeScreen(db);

    fireEvent.press(screen.getByTestId('path-intermediate'));

    expect(screen.queryByTestId('jlpt-picker')).toBeNull();
    expect(screen.queryByText(/JLPT/)).toBeNull();
  });

  it('keeps Continue disabled until a path is chosen', async () => {
    const db = await createUserDb();
    renderWelcomeScreen(db);

    fireEvent.press(screen.getByRole('button', { name: 'Continue' }));

    expect(mockPush).not.toHaveBeenCalled();
    expect(getOnboardingPath(db)).toBeNull();
  });

  describe('third-party import pills', () => {
    afterEach(() => {
      Object.defineProperty(Platform, 'OS', { value: 'ios', configurable: true });
    });

    it('shows WaniKani, Bunpro and Anki pills on native', async () => {
      const db = await createUserDb();
      renderWelcomeScreen(db);

      expect(screen.getByText('WaniKani API')).toBeTruthy();
      expect(screen.getByText('Bunpro')).toBeTruthy();
      expect(screen.getByText('Anki (.apkg)')).toBeTruthy();
    });

    it('hides the pills on web, where only a backup restore is possible', async () => {
      Object.defineProperty(Platform, 'OS', { value: 'web', configurable: true });
      const db = await createUserDb();
      renderWelcomeScreen(db);

      expect(screen.queryByText('WaniKani API')).toBeNull();
      expect(screen.queryByText('Bunpro')).toBeNull();
      expect(screen.queryByText('Anki (.apkg)')).toBeNull();
      expect(screen.getByTestId('path-import')).toBeTruthy();
      expect(screen.queryByText(/WaniKani/)).toBeNull();
      expect(screen.getByText(/backup/i)).toBeTruthy();
    });
  });

  it('has no sign-in button', async () => {
    mockAccount.status = 'signed_out';
    const db = await createUserDb();
    renderWelcomeScreen(db);

    expect(screen.queryByTestId('welcome-sign-in')).toBeNull();
    expect(screen.queryByText('Sign in to restore your progress')).toBeNull();
  });
});

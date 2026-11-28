import { fireEvent, render, screen, waitFor } from '@testing-library/react-native';
import type { SQLiteDatabase } from 'expo-sqlite';
import React from 'react';

import {
  openDatabaseAsync,
  __mockResetSqlite,
  __mockSetItems,
  __mockSetLevelJlptEquivalence,
} from '../../../__mocks__/expo-sqlite';

import {
  addCompletedLevels,
  getActiveLevel,
  setActiveLevel,
} from '@/data/user/preferencesRepository';

import LevelsScreen from './index';

const mockBack = jest.fn();
const mockUseLocalSearchParams = jest.fn(() => ({}) as Record<string, string | string[]>);

jest.mock('expo-router', () => ({
  router: {
    back: (...args: unknown[]) => mockBack(...args),
  },
  useLocalSearchParams: () => mockUseLocalSearchParams(),
  // eslint-disable-next-line @typescript-eslint/no-require-imports -- jest.mock factories cannot reference out-of-scope imports
  useFocusEffect: (callback: () => void) => require('react').useEffect(callback, [callback]),
}));

// Signed out: sync stays idle, so the screen never reloads for a merge.
jest.mock('@/providers/SyncProvider', () => ({
  useSync: () => ({
    phase: 'idle',
    lastSyncedAt: null,
    error: null,
    conflicts: null,
    appliedVersion: 0,
  }),
}));

jest.mock('react-native-safe-area-context', () => ({
  useSafeAreaInsets: () => ({ top: 0, bottom: 0, left: 0, right: 0 }),
}));

const mockPickActiveLevel = jest.fn();

jest.mock('@/data/level/levelGate', () => {
  const actual = jest.requireActual('@/data/level/levelGate');
  return {
    ...actual,
    pickActiveLevel: (...args: unknown[]) => {
      mockPickActiveLevel(...args);
      return actual.pickActiveLevel(...args);
    },
  };
});

let mockCurriculumDb: SQLiteDatabase;
let mockUserDb: SQLiteDatabase;

jest.mock('@/data/hooks/useDatabase', () => ({
  useDatabase: () => ({ curriculumDb: mockCurriculumDb, userDb: mockUserDb }),
}));

describe('LevelsScreen', () => {
  beforeEach(async () => {
    __mockResetSqlite();
    mockBack.mockClear();
    mockPickActiveLevel.mockClear();
    mockUseLocalSearchParams.mockReturnValue({});

    mockCurriculumDb = (await openDatabaseAsync('curriculum.db')) as unknown as SQLiteDatabase;
    mockUserDb = (await openDatabaseAsync('user.db')) as unknown as SQLiteDatabase;

    __mockSetItems('curriculum.db', [
      { id: 1, slug: 'k1', primary_form: '一', meaning: 'one', item_type: 'kanji', level: 1, sort_order: 1 },
      { id: 2, slug: 'k2', primary_form: '二', meaning: 'two', item_type: 'kanji', level: 2, sort_order: 2 },
      { id: 3, slug: 'k3', primary_form: '三', meaning: 'three', item_type: 'kanji', level: 3, sort_order: 3 },
      { id: 4, slug: 'k4', primary_form: '四', meaning: 'four', item_type: 'kanji', level: 4, sort_order: 4 },
    ]);
    __mockSetLevelJlptEquivalence('curriculum.db', [
      { jlpt: 'N5', first_level: 1, last_level: 2 },
    ]);

    // Level 1 completed, active 3: level 2 is skipped, level 4 not started.
    addCompletedLevels(mockUserDb, [1]);
    setActiveLevel(mockUserDb, 3);
  });

  it('renders the Levels title, the new caption and one row per level with its state', async () => {
    render(<LevelsScreen />);

    await waitFor(() => expect(screen.getByTestId('levels-card-1')).toBeTruthy());

    expect(screen.getByText('Levels')).toBeTruthy();
    expect(
      screen.getByText('Pick a level that is not complete. Completed levels stay completed.'),
    ).toBeTruthy();
    expect(screen.queryByText(/Pick any level to make it your active level/)).toBeNull();
    expect(screen.getByText('Level 1 · N5 range')).toBeTruthy();
    expect(screen.getByText('Level 3 · Beyond N4')).toBeTruthy();
    expect(screen.getByText('Completed')).toBeTruthy();
    expect(screen.getByText('Skipped')).toBeTruthy();
    expect(screen.getByText('Active')).toBeTruthy();
    expect(screen.getByText('Not started')).toBeTruthy();

    fireEvent.press(screen.getByTestId('levels-back'));
    expect(mockBack).toHaveBeenCalled();
  });

  it('a completed row is disabled; pressing it does not pick it', async () => {
    render(<LevelsScreen />);
    await waitFor(() => expect(screen.getByTestId('levels-card-1')).toBeTruthy());

    const completed = screen.getByTestId('levels-card-1');
    expect(completed.props.accessibilityState).toEqual(expect.objectContaining({ disabled: true }));
    fireEvent.press(completed);

    expect(mockPickActiveLevel).not.toHaveBeenCalled();
    expect(getActiveLevel(mockUserDb)).toBe(3);
  });

  it('pressing a skipped row calls pickActiveLevel and makes it the active level', async () => {
    render(<LevelsScreen />);
    await waitFor(() => expect(screen.getByTestId('levels-card-2')).toBeTruthy());

    fireEvent.press(screen.getByTestId('levels-card-2'));

    expect(mockPickActiveLevel).toHaveBeenCalledWith(mockCurriculumDb, mockUserDb, 2);
    await waitFor(() => expect(getActiveLevel(mockUserDb)).toBe(2));
    await waitFor(() =>
      expect(screen.getByRole('button', { name: /Level 2, N5 range, active/ })).toBeTruthy(),
    );
  });
});

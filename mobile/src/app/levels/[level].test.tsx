import { fireEvent, render, screen, waitFor } from '@testing-library/react-native';
import type { SQLiteDatabase } from 'expo-sqlite';
import React from 'react';
import { SectionList } from 'react-native';

import {
  openDatabaseAsync,
  __mockResetSqlite,
  __mockSetItems,
  __mockSetLevelJlptEquivalence,
  __mockSetItemStudyStatuses,
  __mockSetReadingPassages,
  __mockSetSrsStates,
} from '../../../__mocks__/expo-sqlite';

import {
  addCompletedLevels,
  getActiveLevel,
  setActiveLevel,
} from '@/data/user/preferencesRepository';

import LevelDetailScreen from './[level]';

const mockBack = jest.fn();
const mockPush = jest.fn();
const mockUseLocalSearchParams = jest.fn(
  () => ({ level: '2' }) as Record<string, string | string[]>,
);
let mockWide = false;

jest.mock('expo-router', () => ({
  router: {
    back: (...args: unknown[]) => mockBack(...args),
    push: (...args: unknown[]) => mockPush(...args),
  },
  useLocalSearchParams: () => mockUseLocalSearchParams(),
  // eslint-disable-next-line @typescript-eslint/no-require-imports -- jest.mock factories cannot reference out-of-scope imports
  useFocusEffect: (callback: () => void) => require('react').useEffect(callback, [callback]),
}));

jest.mock('@/hooks/useWideLayout', () => ({ useWideLayout: () => mockWide }));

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

let mockCurriculumDb: SQLiteDatabase;
let mockUserDb: SQLiteDatabase;

jest.mock('@/data/hooks/useDatabase', () => ({
  useDatabase: () => ({ curriculumDb: mockCurriculumDb, userDb: mockUserDb }),
}));

describe('LevelDetailScreen', () => {
  beforeEach(async () => {
    __mockResetSqlite();
    mockBack.mockClear();
    mockPush.mockClear();
    mockWide = false;
    mockUseLocalSearchParams.mockReturnValue({ level: '2' });

    mockCurriculumDb = (await openDatabaseAsync('curriculum.db')) as unknown as SQLiteDatabase;
    mockUserDb = (await openDatabaseAsync('user.db')) as unknown as SQLiteDatabase;

    __mockSetItems('curriculum.db', [
      { id: 1, slug: 'k1', primary_form: '一', meaning: 'one', item_type: 'kanji', level: 1, sort_order: 1 },
      { id: 20, slug: 'r20', primary_form: '人', meaning: 'person', item_type: 'radical', level: 2, sort_order: 1 },
      { id: 21, slug: 'k21', primary_form: '二', meaning: 'two', item_type: 'kanji', level: 2, sort_order: 1 },
      { id: 22, slug: 'k22', primary_form: '口', meaning: 'mouth', item_type: 'kanji', level: 2, sort_order: 2 },
      { id: 23, slug: 'v23', primary_form: '食べる', meaning: 'eat', item_type: 'vocabulary', level: 2, sort_order: 1 },
      { id: 24, slug: 'g24', primary_form: 'です', meaning: 'to be', item_type: 'grammar', level: 2, sort_order: 1 },
      { id: 3, slug: 'k3', primary_form: '三', meaning: 'three', item_type: 'kanji', level: 3, sort_order: 1 },
    ]);
    __mockSetReadingPassages('curriculum.db', [
      { id: 200, title: '自己紹介', level: 2, sort_order: 1 },
    ]);
    __mockSetLevelJlptEquivalence('curriculum.db', [{ jlpt: 'N5', first_level: 1, last_level: 2 }]);

    // Level 1 completed, active 3: level 2 is skipped.
    addCompletedLevels(mockUserDb, [1]);
    setActiveLevel(mockUserDb, 3);
  });

  it('shows the title, state and the five category counts for the level', async () => {
    render(<LevelDetailScreen />);

    await waitFor(() => expect(screen.getByText('Level 2 · N5 range')).toBeTruthy());
    expect(screen.getByText('Skipped')).toBeTruthy();
    expect(screen.getByText('Radicals · 1')).toBeTruthy();
    expect(screen.getByText('Kanji · 2')).toBeTruthy();
    expect(screen.getByText('Vocabulary · 1')).toBeTruthy();
    expect(screen.getByText('Grammar · 1')).toBeTruthy();
    expect(screen.getByText('Passages · 1')).toBeTruthy();
  });

  it('lists every item and passage of the level', async () => {
    render(<LevelDetailScreen />);
    await waitFor(() => expect(screen.getByTestId('level-detail-summary')).toBeTruthy());

    for (const id of ['20', '21', '22', '23', '24']) {
      expect(screen.getByTestId(`level-detail-item-${id}`)).toBeTruthy();
    }
    expect(screen.getByTestId('level-detail-passage-200')).toBeTruthy();
    expect(screen.queryByTestId('level-detail-item-1')).toBeNull();
    expect(screen.queryByTestId('level-detail-item-3')).toBeNull();
  });

  it('shows each item\'s stage, Known or Not started, and greys out burned and known items', async () => {
    const srsRow = (itemId: number, stage: string) => ({
      item_id: itemId,
      stability: 5,
      difficulty: 5,
      due_date: '2026-01-01T00:00:00.000Z',
      fsrs_state: 'review',
      reps: 4,
      lapses: 0,
      is_burned: stage === 'burned' ? 1 : 0,
      srs_stage_label: stage,
      updated_at: '2026-01-01T00:00:00.000Z',
    });
    __mockSetSrsStates('user.db', [srsRow(21, 'guru'), srsRow(22, 'burned')]);
    __mockSetItemStudyStatuses('user.db', [
      // Burning in review also marks the item known; it must still read Burned.
      { item_id: 22, status: 'known', updated_at: '2026-01-01T00:00:00.000Z' },
      { item_id: 23, status: 'known', updated_at: '2026-01-01T00:00:00.000Z' },
    ]);

    render(<LevelDetailScreen />);
    await waitFor(() => expect(screen.getByTestId('level-detail-item-21-stage')).toBeTruthy());

    expect(screen.getByText('Guru')).toBeTruthy();
    expect(screen.getByText('Burned')).toBeTruthy();
    expect(screen.queryByTestId('level-detail-item-20-stage')).toBeNull();
    expect(screen.getByTestId('level-detail-item-20-status')).toHaveTextContent('Not started');
    expect(screen.getByTestId('level-detail-item-23-status')).toHaveTextContent('Known');
    expect(screen.getByTestId('level-detail-item-23').props.className).toContain('opacity-50');
    expect(screen.getByTestId('level-detail-item-20').props.className).not.toContain('opacity-50');
    expect(screen.getByTestId('level-detail-item-22').props.className).toContain('opacity-50');
    expect(screen.getByTestId('level-detail-item-21').props.className).not.toContain('opacity-50');

    fireEvent.press(screen.getByTestId('level-detail-item-22'));
    expect(mockPush).toHaveBeenCalledWith({ pathname: '/item/[id]', params: { id: '22' } });
  });

  it('an item row pushes the root /item/{id} route', async () => {
    render(<LevelDetailScreen />);
    await waitFor(() => expect(screen.getByTestId('level-detail-item-21')).toBeTruthy());

    fireEvent.press(screen.getByTestId('level-detail-item-21'));

    expect(mockPush).toHaveBeenCalledWith({
      pathname: '/item/[id]',
      params: { id: '21' },
    });
  });

  it('a passage row pushes the root /passage/{id} route', async () => {
    render(<LevelDetailScreen />);
    await waitFor(() => expect(screen.getByTestId('level-detail-passage-200')).toBeTruthy());

    fireEvent.press(screen.getByTestId('level-detail-passage-200'));

    expect(mockPush).toHaveBeenCalledWith({
      pathname: '/passage/[id]',
      params: { id: '200' },
    });
  });

  it('shows a category with no content as a header with count 0', async () => {
    __mockSetReadingPassages('curriculum.db', []);
    render(<LevelDetailScreen />);

    await waitFor(() => expect(screen.getByText('Passages · 0')).toBeTruthy());
    expect(screen.getByTestId('level-detail-section-passage')).toBeTruthy();
  });

  it('Make active on a skipped level makes it active and removes the button', async () => {
    render(<LevelDetailScreen />);
    await waitFor(() => expect(screen.getByTestId('level-detail-make-active')).toBeTruthy());

    fireEvent.press(screen.getByTestId('level-detail-make-active'));

    expect(getActiveLevel(mockUserDb)).toBe(2);
    await waitFor(() => expect(screen.getByText('Active')).toBeTruthy());
    expect(screen.queryByTestId('level-detail-make-active')).toBeNull();
    expect(screen.getByText('Level 2 · N5 range')).toBeTruthy();
  });

  it('a completed level has rows and no Make active button', async () => {
    mockUseLocalSearchParams.mockReturnValue({ level: '1' });
    render(<LevelDetailScreen />);

    await waitFor(() => expect(screen.getByText('Level 1 · N5 range')).toBeTruthy());
    expect(screen.getByText('Completed')).toBeTruthy();
    expect(screen.getByTestId('level-detail-item-1')).toBeTruthy();
    expect(screen.queryByTestId('level-detail-make-active')).toBeNull();
  });

  it('the active level has no Make active button', async () => {
    mockUseLocalSearchParams.mockReturnValue({ level: '3' });
    render(<LevelDetailScreen />);

    await waitFor(() => expect(screen.getByText('Active')).toBeTruthy());
    expect(screen.queryByTestId('level-detail-make-active')).toBeNull();
  });

  it.each(['0', '-1', 'abc', '99'])('level param %s shows the not-found state', async (param) => {
    mockUseLocalSearchParams.mockReturnValue({ level: param });
    render(<LevelDetailScreen />);

    await waitFor(() => expect(screen.getByTestId('level-detail-not-found')).toBeTruthy());
    expect(screen.getByText('Level not found')).toBeTruthy();

    fireEvent.press(screen.getByTestId('level-detail-back'));
    expect(mockBack).toHaveBeenCalled();
  });

  it('an array param uses its first value', async () => {
    mockUseLocalSearchParams.mockReturnValue({ level: ['2'] });
    render(<LevelDetailScreen />);

    await waitFor(() => expect(screen.getByText('Level 2 · N5 range')).toBeTruthy());
    expect(screen.queryByTestId('level-detail-not-found')).toBeNull();
  });

  it('does not flash not-found while progress is loading', () => {
    render(<LevelDetailScreen />);

    expect(screen.queryByTestId('level-detail-not-found')).toBeNull();
  });

  it('renders the same content in the wide layout', async () => {
    mockWide = true;
    render(<LevelDetailScreen />);

    await waitFor(() => expect(screen.getByTestId('level-detail-summary')).toBeTruthy());
    expect(screen.getByText('Level 2 · N5 range')).toBeTruthy();
    expect(screen.getByText('Kanji · 2')).toBeTruthy();
    expect(screen.getByText('Passages · 1')).toBeTruthy();
    expect(screen.getByTestId('level-detail-item-21')).toBeTruthy();
    expect(screen.getByTestId('level-detail-passage-200')).toBeTruthy();
  });

  it('pads the list content on the sides (NativeWind does not style SectionList content by className)', async () => {
    render(<LevelDetailScreen />);
    await waitFor(() => expect(screen.getByTestId('level-detail-summary')).toBeTruthy());

    const { contentContainerStyle } = screen.UNSAFE_getByType(SectionList).props;
    expect(contentContainerStyle).toEqual(expect.objectContaining({ paddingHorizontal: 24 }));
  });

  it('the back button goes back', async () => {
    render(<LevelDetailScreen />);
    await waitFor(() => expect(screen.getByTestId('level-detail-back')).toBeTruthy());

    fireEvent.press(screen.getByTestId('level-detail-back'));

    expect(mockBack).toHaveBeenCalled();
  });
});

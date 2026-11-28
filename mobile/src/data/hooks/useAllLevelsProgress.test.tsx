import { renderHook, waitFor } from '@testing-library/react-native';
import type { SQLiteDatabase } from 'expo-sqlite';
import {
  openDatabaseAsync,
  __mockResetSqlite,
  __mockSetItems,
  __mockSetLevelJlptEquivalence,
  __mockSetReadingPassages,
  __mockSetSrsStates,
  __mockSetPassagePracticeResults,
} from '../../../__mocks__/expo-sqlite';
import React from 'react';

import { useAllLevelsProgress } from '@/data/hooks/useAllLevelsProgress';
import { addCompletedLevels, setActiveLevel } from '@/data/user/preferencesRepository';
import { DatabaseContext, type DatabaseContextValue } from '@/providers/DatabaseContext';

describe('useAllLevelsProgress', () => {
  beforeEach(() => {
    __mockResetSqlite();
  });

  async function createWrapper(curriculumDb: SQLiteDatabase, userDb: SQLiteDatabase) {
    const contextValue: DatabaseContextValue = {
      curriculumDb,
      userDb,
      isReady: true,
      error: null,
    };

    return function Wrapper({ children }: { children: React.ReactNode }) {
      return <DatabaseContext.Provider value={contextValue}>{children}</DatabaseContext.Provider>;
    };
  }

  it('summarizes every level 1..max with the active level, completed levels and JLPT rows', async () => {
    const curriculumDb = (await openDatabaseAsync('curriculum.db')) as unknown as SQLiteDatabase;
    const userDb = (await openDatabaseAsync('user.db')) as unknown as SQLiteDatabase;

    __mockSetItems('curriculum.db', [
      { id: 1, slug: 'r1', primary_form: '人', meaning: 'person', item_type: 'radical', level: 1, sort_order: 1 },
      { id: 2, slug: 'k1', primary_form: '一', meaning: 'one', item_type: 'kanji', level: 1, sort_order: 2 },
      { id: 3, slug: 'v1', primary_form: '食べる', meaning: 'eat', item_type: 'vocabulary', level: 1, sort_order: 3 },
      { id: 4, slug: 'g1', primary_form: 'です', meaning: 'to be', item_type: 'grammar', level: 1, sort_order: 4 },
      { id: 5, slug: 'k2', primary_form: '三', meaning: 'three', item_type: 'kanji', level: 3, sort_order: 1 },
    ]);
    __mockSetLevelJlptEquivalence('curriculum.db', [{ jlpt: 'N5', first_level: 1, last_level: 2 }]);

    __mockSetSrsStates('user.db', [
      { item_id: 2, stability: 5, difficulty: 5, due_date: '2026-06-01', fsrs_state: 'review', reps: 1, lapses: 0, is_burned: 0, srs_stage_label: 'apprentice', updated_at: '2026-06-01' },
    ]);

    __mockSetReadingPassages('curriculum.db', [
      { id: 100, title: '自己紹介', level: 1, sort_order: 1 },
      { id: 101, title: '休みの日', level: 1, sort_order: 2 },
    ]);

    __mockSetPassagePracticeResults('user.db', [
      { passage_id: 100, question_id: 1, is_correct: 1, user_answer: 'x', answered_at: '2026-06-01' },
    ]);

    addCompletedLevels(userDb, [1]);
    setActiveLevel(userDb, 3);

    const wrapper = await createWrapper(curriculumDb, userDb);
    const { result } = renderHook(() => useAllLevelsProgress(), { wrapper });

    await waitFor(() => {
      expect(result.current.isLoading).toBe(false);
    });

    expect(result.current.activeLevel).toBe(3);
    expect([...result.current.completedLevels]).toEqual([1]);
    expect(result.current.jlptRows).toEqual([{ jlpt: 'N5', firstLevel: 1, lastLevel: 2 }]);
    expect(result.current.levels.map((summary) => summary.level)).toEqual([1, 2, 3]);

    const level1 = result.current.levels[0];
    expect(level1.perCategory.radical).toEqual({ started: 0, total: 1 });
    expect(level1.perCategory.kanji).toEqual({ started: 1, total: 1 });
    expect(level1.perCategory.vocabulary).toEqual({ started: 0, total: 1 });
    expect(level1.perCategory.grammar).toEqual({ started: 0, total: 1 });
    expect(level1.perCategory.passage).toEqual({ started: 1, total: 2 });
    expect(level1.overallPercent).toBe(Math.round((100 * 2) / 6));

    const level2 = result.current.levels[1];
    expect(level2.perCategory.kanji).toEqual({ started: 0, total: 0 });
    expect(level2.overallPercent).toBe(0);

    expect(result.current.error).toBeNull();
  });

  it('reads a missing active level as 1', async () => {
    const curriculumDb = (await openDatabaseAsync('curriculum.db')) as unknown as SQLiteDatabase;
    const userDb = (await openDatabaseAsync('user.db')) as unknown as SQLiteDatabase;
    __mockSetItems('curriculum.db', [
      { id: 1, slug: 'k1', primary_form: '一', meaning: 'one', item_type: 'kanji', level: 1, sort_order: 1 },
    ]);

    const wrapper = await createWrapper(curriculumDb, userDb);
    const { result } = renderHook(() => useAllLevelsProgress(), { wrapper });

    await waitFor(() => expect(result.current.isLoading).toBe(false));
    expect(result.current.activeLevel).toBe(1);
  });

  it('surfaces error state on read failure', async () => {
    const curriculumDb = (await openDatabaseAsync('curriculum.db')) as unknown as SQLiteDatabase;
    const userDb = (await openDatabaseAsync('user.db')) as unknown as SQLiteDatabase;
    curriculumDb.getAllSync = () => {
      throw new Error('db read failed');
    };

    const wrapper = await createWrapper(curriculumDb, userDb);
    const { result } = renderHook(() => useAllLevelsProgress(), { wrapper });

    await waitFor(() => {
      expect(result.current.isLoading).toBe(false);
    });

    expect(result.current.error?.code).toBe('all_levels_progress_load_failed');
    expect(result.current.levels).toEqual([]);
  });
});

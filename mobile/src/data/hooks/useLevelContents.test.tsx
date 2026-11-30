import { renderHook } from '@testing-library/react-native';
import type { SQLiteDatabase } from 'expo-sqlite';
import React from 'react';

import {
  openDatabaseAsync,
  __mockResetSqlite,
  __mockSetItems,
  __mockSetReadingPassages,
} from '../../../__mocks__/expo-sqlite';

import { useLevelContents } from '@/data/hooks/useLevelContents';
import { DatabaseContext, type DatabaseContextValue } from '@/providers/DatabaseContext';

describe('useLevelContents', () => {
  let curriculumDb: SQLiteDatabase;
  let wrapper: ({ children }: { children: React.ReactNode }) => React.JSX.Element;

  beforeEach(async () => {
    __mockResetSqlite();
    curriculumDb = (await openDatabaseAsync('curriculum.db')) as unknown as SQLiteDatabase;
    const userDb = (await openDatabaseAsync('user.db')) as unknown as SQLiteDatabase;

    __mockSetItems('curriculum.db', [
      { id: 1, slug: 'k2', primary_form: '二', meaning: 'two', item_type: 'kanji', level: 1, sort_order: 2 },
      { id: 2, slug: 'k1', primary_form: '一', meaning: 'one', item_type: 'kanji', level: 1, sort_order: 1 },
      { id: 3, slug: 'r1', primary_form: '人', meaning: 'person', item_type: 'radical', level: 1, sort_order: 1 },
      { id: 4, slug: 'v1', primary_form: '食べる', meaning: 'eat', item_type: 'vocabulary', level: 2, sort_order: 1 },
    ]);
    __mockSetReadingPassages('curriculum.db', [
      { id: 100, title: '自己紹介', level: 1, sort_order: 1 },
    ]);

    const contextValue: DatabaseContextValue = { curriculumDb, userDb, isReady: true, error: null };
    wrapper = function Wrapper({ children }: { children: React.ReactNode }) {
      return <DatabaseContext.Provider value={contextValue}>{children}</DatabaseContext.Provider>;
    };
  });

  it('returns the items of that level grouped by type, in sort order', () => {
    const { result } = renderHook(() => useLevelContents(1), { wrapper });

    expect(result.current.isLoading).toBe(false);
    expect(result.current.itemsByType.kanji.map((item) => item.id)).toEqual(['2', '1']);
    expect(result.current.itemsByType.radical.map((item) => item.id)).toEqual(['3']);
    expect(result.current.itemsByType.vocabulary).toEqual([]);
  });

  it("returns that level's passages", () => {
    const { result } = renderHook(() => useLevelContents(1), { wrapper });

    expect(result.current.passages.map((passage) => passage.id)).toEqual(['100']);
    expect(renderHook(() => useLevelContents(2), { wrapper }).result.current.passages).toEqual([]);
  });

  it('returns empty lists for a level with nothing in a category', () => {
    const { result } = renderHook(() => useLevelContents(1), { wrapper });

    expect(result.current.itemsByType.grammar).toEqual([]);
  });

  it('returns empty lists for a null level', () => {
    const { result } = renderHook(() => useLevelContents(null), { wrapper });

    expect(result.current.isLoading).toBe(false);
    expect(result.current.passages).toEqual([]);
    expect(result.current.itemsByType).toEqual({ radical: [], kanji: [], vocabulary: [], grammar: [] });
  });
});

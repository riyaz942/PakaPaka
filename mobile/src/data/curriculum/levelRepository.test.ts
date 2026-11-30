import { openDatabaseAsync } from 'expo-sqlite';

import {
  __mockResetSqlite,
  __mockSetItems,
  __mockSetLevelJlptEquivalence,
} from '../../../__mocks__/expo-sqlite';

import {
  countItemsByLevel,
  getJlptEquivalence,
  getMaxLevel,
  listKanjiIdsByLevel,
} from '@/data/curriculum/levelRepository';

function item(id: number, itemType: string, level: number, sortOrder: number) {
  return {
    id,
    item_type: itemType,
    level,
    slug: `${itemType}-${id}`,
    primary_form: `${itemType}-${id}`,
    meaning: `meaning-${id}`,
    mnemonic_text: null,
    visual_mnemonic_url: null,
    sort_order: sortOrder,
  };
}

describe('levelRepository', () => {
  beforeEach(() => {
    __mockResetSqlite();
  });

  it('returns the two JLPT rows in N5, N4 order', async () => {
    const db = await openDatabaseAsync('curriculum.db.test');
    __mockSetLevelJlptEquivalence('curriculum.db.test', [
      { jlpt: 'N4', first_level: 9, last_level: 20 },
      { jlpt: 'N5', first_level: 1, last_level: 8 },
    ]);

    expect(getJlptEquivalence(db)).toEqual([
      { jlpt: 'N5', firstLevel: 1, lastLevel: 8 },
      { jlpt: 'N4', firstLevel: 9, lastLevel: 20 },
    ]);
  });

  it('lists only the kanji of the level, in sort order', async () => {
    const db = await openDatabaseAsync('curriculum.db.test');
    __mockSetItems('curriculum.db.test', [
      item(1, 'radical', 2, 1),
      item(2, 'kanji', 2, 2),
      item(3, 'vocabulary', 2, 3),
      item(4, 'kanji', 2, 1),
      item(5, 'kanji', 3, 1),
    ]);

    expect(listKanjiIdsByLevel(db, 2)).toEqual(['4', '2']);
  });

  it('reads the highest level of the curriculum', async () => {
    const db = await openDatabaseAsync('curriculum.db.test');
    __mockSetItems('curriculum.db.test', [item(1, 'kanji', 1, 1), item(2, 'kanji', 60, 1)]);

    expect(getMaxLevel(db)).toBe(60);
  });

  it('counts items per level and type', async () => {
    const db = await openDatabaseAsync('curriculum.db.test');
    __mockSetItems('curriculum.db.test', [
      item(1, 'kanji', 1, 1),
      item(2, 'kanji', 1, 2),
      item(3, 'vocabulary', 1, 1),
      item(4, 'grammar', 2, 1),
    ]);

    const counts = countItemsByLevel(db);
    expect(counts.get(1)).toEqual({ radical: 0, kanji: 2, vocabulary: 1, grammar: 0 });
    expect(counts.get(2)).toEqual({ radical: 0, kanji: 0, vocabulary: 0, grammar: 1 });
    expect(counts.has(3)).toBe(false);
  });
});

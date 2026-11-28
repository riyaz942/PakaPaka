import { openDatabaseAsync } from 'expo-sqlite';

import { __mockResetSqlite, __mockSetItems } from '../../../__mocks__/expo-sqlite';

import { migration001Initial } from '@/data/migrations/001_initial';
import { migration002ItemStudyStatus } from '@/data/migrations/002_item_study_status';
import { runMigrations } from '@/data/migrations/migrationRunner';
import { listItemIdsForLevelRange } from '@/data/user/placementRepository';

function item(id: number, itemType: string, level: number, sortOrder: number) {
  return {
    id,
    item_type: itemType,
    level,
    slug: `slug-${id}`,
    primary_form: `form-${id}`,
    meaning: `meaning-${id}`,
    mnemonic_text: null,
    visual_mnemonic_url: null,
    sort_order: sortOrder,
  };
}

async function createDatabases() {
  const userDb = await openDatabaseAsync('user.db');
  const curriculumDb = await openDatabaseAsync('curriculum.db.test');

  const migrationResult = runMigrations(userDb, [
    migration001Initial,
    migration002ItemStudyStatus,
  ]);
  expect(migrationResult.ok).toBe(true);

  __mockSetItems('curriculum.db.test', [
    item(1, 'radical', 1, 1),
    item(2, 'kanji', 1, 2),
    item(11, 'kanji', 2, 1),
    item(12, 'kanji', 2, 2),
    item(21, 'kanji', 3, 1),
    item(22, 'kanji', 3, 2),
  ]);

  return { userDb, curriculumDb };
}

describe('listItemIdsForLevelRange', () => {
  beforeEach(() => {
    __mockResetSqlite();
  });

  it('lists every item of every type in the range, ends included', async () => {
    const { curriculumDb } = await createDatabases();

    expect(listItemIdsForLevelRange(curriculumDb, 1, 2).sort()).toEqual(['1', '11', '12', '2']);
    expect(listItemIdsForLevelRange(curriculumDb, 3, 3)).toEqual(['21', '22']);
  });

  it('is empty for a range below level 1 or with from above to', async () => {
    const { curriculumDb } = await createDatabases();

    expect(listItemIdsForLevelRange(curriculumDb, 1, 0)).toEqual([]);
    expect(listItemIdsForLevelRange(curriculumDb, 3, 2)).toEqual([]);
  });
});

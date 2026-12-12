import { convertWaniKaniStageToFsrs } from '@/core/import/fsrsConverter';
import type { MappedImportItem } from '@/core/import/import.types';
import { persistMappedImportItems } from '@/data/user/importRepository';
import { openTestUserDb } from '@/test-support/sqliteTestDb';

// Real SQLite (sql.js): the expo-sqlite mock allows a nested BEGIN, real SQLite does not.
function item(itemId: string, isBurned: boolean): MappedImportItem {
  return {
    itemId,
    externalId: itemId,
    srsStage: isBurned ? 9 : 2,
    srsStageName: isBurned ? 'burned' : 'apprentice',
    fsrsState: {
      stability: isBurned ? 365 : 1,
      difficulty: 5,
      dueDate: '2026-12-10T00:00:00.000Z',
      state: isBurned ? 'review' : 'learning',
      reps: 2,
      lapses: 0,
      learningSteps: 0,
      isBurned,
      srsStageLabel: isBurned ? 'burned' : 'apprentice',
    },
  };
}

it('saves an import that holds burned items on real SQLite', async () => {
  const userDb = await openTestUserDb();

  const result = persistMappedImportItems(userDb, [item('1', false), item('2', true)], {
    source: 'wanikani',
    mappedCount: 2,
    unmatchedCount: 0,
    burnedCount: 1,
    apprenticeCount: 1,
  });

  expect(result).toEqual({ ok: true, value: undefined });
  expect(
    userDb.getAllSync('SELECT item_id, status FROM item_study_status ORDER BY item_id'),
  ).toEqual([
    { item_id: 1, status: 'in_progress' },
    { item_id: 2, status: 'known' },
  ]);
  expect(userDb.getAllSync('SELECT COUNT(*) AS n FROM srs_states')).toEqual([{ n: 2 }]);
});

it('saves every WaniKani stage (1-9) through the real FSRS conversion', async () => {
  const userDb = await openTestUserDb();
  const mapped: MappedImportItem[] = [1, 2, 3, 4, 5, 6, 7, 8, 9].map((stage) => {
    const fsrsState = convertWaniKaniStageToFsrs(stage, new Date('2026-12-09T00:00:00.000Z'));
    if (!fsrsState) throw new Error(`no conversion for stage ${stage}`);
    return { itemId: String(stage), externalId: String(stage), srsStage: stage, srsStageName: fsrsState.srsStageLabel, fsrsState };
  });

  const result = persistMappedImportItems(userDb, mapped, {
    source: 'wanikani',
    mappedCount: 9,
    unmatchedCount: 0,
    burnedCount: 1,
    apprenticeCount: 4,
  });

  expect(result).toEqual({ ok: true, value: undefined });
  expect(userDb.getAllSync('SELECT COUNT(*) AS n FROM srs_states')).toEqual([{ n: 9 }]);
});

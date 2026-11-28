import type { SQLiteDatabase } from 'expo-sqlite';

import { ITEM_TYPES, listItemsByLevelAndType } from '@/data/curriculum/itemRepository';
import { bulkSetStudyStatusKnown } from '@/data/user/itemStudyStatusRepository';

/**
 * Ids of every item, of every type, at levels `fromLevel`–`toLevel` (ends included). Empty when
 * `fromLevel > toLevel`. The bulk mark-known range (`markLevelsKnown` in `data/level/levelGate`).
 */
export function listItemIdsForLevelRange(
  curriculumDb: SQLiteDatabase,
  fromLevel: number,
  toLevel: number,
): string[] {
  const ids: string[] = [];
  for (let level = Math.max(1, fromLevel); level <= toLevel; level++) {
    for (const itemType of ITEM_TYPES) {
      for (const item of listItemsByLevelAndType(curriculumDb, level, itemType)) {
        ids.push(item.id);
      }
    }
  }
  return ids;
}

/** One tested level and the ids the self-check resolved as known inside it. */
export type PlacementLevelKnownIds = {
  level: number;
  knownIds: string[];
};

export type PlacementResult = {
  lowerLevelCount: number;
  withinLevelCounts: { level: number; count: number }[];
};

/**
 * Applies a placement outcome across the tested range: everything below the
 * *lowest* tested level is treated as known (prerequisite for the dependency
 * graph to unlock level content), plus each tested level's own ids resolved
 * from the self-check. A single-level range is a list of length one.
 */
export function applyPlacement(
  userDb: SQLiteDatabase,
  curriculumDb: SQLiteDatabase,
  testedLevels: PlacementLevelKnownIds[],
): PlacementResult {
  const lowestTested =
    testedLevels.length > 0 ? Math.min(...testedLevels.map((entry) => entry.level)) : null;
  const lowerLevelIds =
    lowestTested !== null ? listItemIdsForLevelRange(curriculumDb, 1, lowestTested - 1) : [];

  const lower = bulkSetStudyStatusKnown(userDb, lowerLevelIds);

  const withinLevelCounts: PlacementResult['withinLevelCounts'] = [];
  for (const { level, knownIds } of testedLevels) {
    const written = bulkSetStudyStatusKnown(userDb, knownIds);
    withinLevelCounts.push({ level, count: written.updatedCount });
  }

  return { lowerLevelCount: lower.updatedCount, withinLevelCounts };
}

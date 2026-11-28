import type { SQLiteDatabase } from 'expo-sqlite';

import { ITEM_TYPES, listItemsByLevelAndType } from '@/data/curriculum/itemRepository';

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

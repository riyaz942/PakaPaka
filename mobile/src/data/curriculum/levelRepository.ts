import type { SQLiteDatabase } from 'expo-sqlite';

import { ITEM_TYPES, type ItemType } from '@/data/curriculum/itemRepository';

/**
 * Display type only: which ladder levels a JLPT level covers. Never use it in
 * a condition outside `core/level/jlptLabel.ts`.
 */
export type JlptEquivalenceRow = { jlpt: 'N5' | 'N4'; firstLevel: number; lastLevel: number };

export function getMaxLevel(db: SQLiteDatabase): number {
  const row = db.getFirstSync<{ max_level: number | null }>(
    `SELECT MAX(level) AS max_level FROM items`,
  );
  return row?.max_level ?? 0;
}

export function listKanjiIdsByLevel(db: SQLiteDatabase, level: number): string[] {
  const rows = db.getAllSync<{ id: number | string }>(
    `SELECT id FROM items WHERE item_type = 'kanji' AND level = ? ORDER BY sort_order ASC`,
    level,
  );
  return rows.map((row) => String(row.id));
}

export function countItemsByLevel(db: SQLiteDatabase): Map<number, Record<ItemType, number>> {
  const rows = db.getAllSync<{ level: number; item_type: ItemType; count: number }>(
    `SELECT level, item_type, COUNT(*) AS count FROM items GROUP BY level, item_type`,
  );

  const byLevel = new Map<number, Record<ItemType, number>>();
  for (const row of rows) {
    let counts = byLevel.get(row.level);
    if (!counts) {
      counts = Object.fromEntries(ITEM_TYPES.map((type) => [type, 0])) as Record<ItemType, number>;
      byLevel.set(row.level, counts);
    }
    counts[row.item_type] = row.count;
  }
  return byLevel;
}

export function getJlptEquivalence(db: SQLiteDatabase): JlptEquivalenceRow[] {
  const rows = db.getAllSync<{ jlpt: 'N5' | 'N4'; first_level: number; last_level: number }>(
    `SELECT jlpt, first_level, last_level FROM level_jlpt_equivalence ORDER BY first_level ASC`,
  );
  return rows.map((row) => ({
    jlpt: row.jlpt,
    firstLevel: row.first_level,
    lastLevel: row.last_level,
  }));
}

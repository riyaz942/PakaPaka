import type { JlptEquivalenceRow } from '@/data/curriculum/levelRepository';

function rangeText(first: number, last: number): string {
  return first === last ? `Level ${first}` : `Levels ${first}–${last}`;
}

/**
 * One line per JLPT row, then one for the levels past the last row, all clamped to `maxLevel`.
 * A row that starts above `maxLevel` is dropped. No rows gives no lines. Display text only: the
 * JLPT names never reach app logic.
 */
export function jlptRangeLines(rows: readonly JlptEquivalenceRow[], maxLevel: number): string[] {
  if (rows.length === 0) return [];
  const lines: string[] = [];
  let lastCovered = 0;
  for (const row of rows) {
    if (row.firstLevel > maxLevel) continue;
    const last = Math.min(row.lastLevel, maxLevel);
    lines.push(`${rangeText(row.firstLevel, last)}: ${row.jlpt} range`);
    lastCovered = Math.max(lastCovered, last);
  }
  if (lastCovered < maxLevel) {
    lines.push(`${rangeText(lastCovered + 1, maxLevel)}: beyond N4`);
  }
  return lines;
}

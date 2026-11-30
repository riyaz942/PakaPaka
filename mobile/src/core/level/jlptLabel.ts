import type { JlptEquivalenceRow } from '@/data/curriculum/levelRepository';

/** Display text only. The one place a JLPT value may meet a level number. */
export function jlptLabelForLevel(rows: readonly JlptEquivalenceRow[], level: number): string {
  const row = rows.find((r) => level >= r.firstLevel && level <= r.lastLevel);
  return row ? `${row.jlpt} range` : 'Beyond N4';
}

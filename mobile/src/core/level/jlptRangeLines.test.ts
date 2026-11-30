import { jlptRangeLines } from '@/core/level/jlptRangeLines';
import type { JlptEquivalenceRow } from '@/data/curriculum/levelRepository';

const ROWS: JlptEquivalenceRow[] = [
  { jlpt: 'N5', firstLevel: 1, lastLevel: 16 },
  { jlpt: 'N4', firstLevel: 17, lastLevel: 22 },
];

describe('jlptRangeLines', () => {
  it('lists each JLPT row and the levels beyond it, up to the top level', () => {
    expect(jlptRangeLines(ROWS, 60)).toEqual([
      'Levels 1–16: N5 range',
      'Levels 17–22: N4 range',
      'Levels 23–60: beyond N4',
    ]);
  });

  it('clamps the last row to the top level and adds no beyond line', () => {
    expect(jlptRangeLines(ROWS, 20)).toEqual(['Levels 1–16: N5 range', 'Levels 17–20: N4 range']);
  });

  it('drops a row that starts above the top level', () => {
    expect(jlptRangeLines(ROWS, 10)).toEqual(['Levels 1–10: N5 range']);
  });

  it('says "Level" for a single level', () => {
    const lines = jlptRangeLines(ROWS, 23);
    expect(lines[lines.length - 1]).toBe('Level 23: beyond N4');
  });

  it('returns no lines when there are no rows', () => {
    expect(jlptRangeLines([], 60)).toEqual([]);
  });
});

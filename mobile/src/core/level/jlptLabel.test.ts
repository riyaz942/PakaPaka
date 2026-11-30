import { jlptLabelForLevel } from '@/core/level/jlptLabel';

const rows = [
  { jlpt: 'N5' as const, firstLevel: 1, lastLevel: 12 },
  { jlpt: 'N4' as const, firstLevel: 13, lastLevel: 21 },
];

describe('jlptLabelForLevel', () => {
  it('labels a level inside the N5 rows', () => {
    expect(jlptLabelForLevel(rows, 1)).toBe('N5 range');
    expect(jlptLabelForLevel(rows, 12)).toBe('N5 range');
  });

  it('labels a level inside the N4 rows', () => {
    expect(jlptLabelForLevel(rows, 13)).toBe('N4 range');
    expect(jlptLabelForLevel(rows, 21)).toBe('N4 range');
  });

  it('labels a later level Beyond N4', () => {
    expect(jlptLabelForLevel(rows, 22)).toBe('Beyond N4');
  });

  it('labels every level Beyond N4 when there are no rows', () => {
    expect(jlptLabelForLevel([], 1)).toBe('Beyond N4');
  });
});

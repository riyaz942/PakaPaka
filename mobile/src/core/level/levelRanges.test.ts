import { levelRanges } from '@/core/level/levelRanges';

describe('levelRanges', () => {
  it('cuts the ladder into ranges of 10 levels', () => {
    expect(levelRanges(60)).toEqual([
      { firstLevel: 1, lastLevel: 10 },
      { firstLevel: 11, lastLevel: 20 },
      { firstLevel: 21, lastLevel: 30 },
      { firstLevel: 31, lastLevel: 40 },
      { firstLevel: 41, lastLevel: 50 },
      { firstLevel: 51, lastLevel: 60 },
    ]);
  });

  it('ends the last range at the highest level', () => {
    expect(levelRanges(25)).toEqual([
      { firstLevel: 1, lastLevel: 10 },
      { firstLevel: 11, lastLevel: 20 },
      { firstLevel: 21, lastLevel: 25 },
    ]);
  });

  it('has no range for an empty ladder', () => {
    expect(levelRanges(0)).toEqual([]);
  });
});

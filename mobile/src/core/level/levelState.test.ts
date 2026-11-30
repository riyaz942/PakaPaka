import {
  LEVEL_TEST_PASSAGES,
  allLevelsComplete,
  canPickLevel,
  canTakePassageAsTest,
  isLevelComplete,
  isLevelTestPassed,
  levelNeedsTest,
  levelState,
  nextActiveLevel,
  parseLevelList,
} from '@/core/level/levelState';

const ids = (n: number) => Array.from({ length: n }, (_, i) => `k${i}`);

describe('isLevelComplete', () => {
  it('is true when 27 of 30 kanji are passed', () => {
    const passed = new Set(ids(27));
    expect(isLevelComplete(ids(30), (id) => passed.has(id))).toBe(true);
  });

  it('is false when 26 of 30 kanji are passed', () => {
    const passed = new Set(ids(26));
    expect(isLevelComplete(ids(30), (id) => passed.has(id))).toBe(false);
  });

  it('is false for a level with no kanji', () => {
    expect(isLevelComplete([], () => true)).toBe(false);
  });
});

describe('nextActiveLevel', () => {
  it('skips completed levels above the current one', () => {
    expect(nextActiveLevel(5, new Set([6, 7]), 60)).toBe(8);
  });

  it('stays on the last level when none is left', () => {
    expect(nextActiveLevel(60, new Set(), 60)).toBe(60);
  });

  it('returns the max level when every higher level is completed', () => {
    expect(nextActiveLevel(58, new Set([59, 60]), 60)).toBe(60);
  });
});

describe('canPickLevel', () => {
  it('rejects a completed level', () => {
    expect(canPickLevel(4, new Set([4]), 60)).toBe(false);
  });

  it('accepts a level that is not completed', () => {
    expect(canPickLevel(3, new Set([4]), 60)).toBe(true);
  });

  it('rejects a level above the max level', () => {
    expect(canPickLevel(61, new Set(), 60)).toBe(false);
  });

  it('rejects level 0', () => {
    expect(canPickLevel(0, new Set(), 60)).toBe(false);
  });
});

describe('levelState', () => {
  it('reads a completed level from the set, not from current stages', () => {
    expect(levelState(4, 6, new Set([4]))).toBe('completed');
  });

  it('marks the active level', () => {
    expect(levelState(6, 6, new Set())).toBe('active');
  });

  it('marks a level below the active level that is not completed as skipped', () => {
    expect(levelState(3, 6, new Set([4]))).toBe('skipped');
  });

  it('marks a level above the active level that is not completed as not started', () => {
    expect(levelState(9, 6, new Set())).toBe('not_started');
  });
});

describe('allLevelsComplete', () => {
  it('is true when levels 1 to 60 are all completed', () => {
    const all = new Set(Array.from({ length: 60 }, (_, i) => i + 1));
    expect(allLevelsComplete(all, 60)).toBe(true);
  });

  it('is false when one level is missing', () => {
    const some = new Set(Array.from({ length: 59 }, (_, i) => i + 1));
    expect(allLevelsComplete(some, 60)).toBe(false);
  });
});

describe('level test', () => {
  it('needs a test only for levels 2 to 20', () => {
    expect(levelNeedsTest(1)).toBe(false);
    expect(levelNeedsTest(2)).toBe(true);
    expect(levelNeedsTest(20)).toBe(true);
    expect(levelNeedsTest(21)).toBe(false);
  });

  it('passes with 2 passed passages', () => {
    expect(LEVEL_TEST_PASSAGES).toBe(2);
    expect(isLevelTestPassed(1)).toBe(false);
    expect(isLevelTestPassed(2)).toBe(true);
  });
});

describe('canTakePassageAsTest', () => {
  it('is false when a word is not learned', () => {
    expect(canTakePassageAsTest(true, ['a', 'b'], (id) => id === 'a')).toBe(false);
  });

  it('is false when the kanji gate has not passed', () => {
    expect(canTakePassageAsTest(false, ['a'], () => true)).toBe(false);
  });

  it('is true when the gate passed and every word is learned', () => {
    expect(canTakePassageAsTest(true, ['a', 'b'], () => true)).toBe(true);
  });

  it('is true for a passage with no words when the gate passed', () => {
    expect(canTakePassageAsTest(true, [], () => false)).toBe(true);
  });
});

describe('parseLevelList', () => {
  it('reads a JSON level list as sorted levels with no repeats', () => {
    expect(parseLevelList('[10,2,9,2]')).toEqual([2, 9, 10]);
    expect(parseLevelList('[]')).toEqual([]);
  });

  it('is null for a value that is not a JSON list of whole levels', () => {
    for (const value of ['nonsense', '', '{"a":1}', '["1"]', '[1.5]', '[0]', '[-1]', 'null']) {
      expect(parseLevelList(value)).toBeNull();
    }
  });
});

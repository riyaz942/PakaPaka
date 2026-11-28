export const LEVEL_GATE_RATIO = 0.9;
export const LEVEL_TEST_PASSAGES = 2;
export const LEVEL_TEST_FIRST = 2;
export const LEVEL_TEST_LAST = 20;

export type LevelState = 'active' | 'completed' | 'skipped' | 'not_started';

/** `isPassed` is true for Guru or higher, or known. A level with no kanji is not complete. */
export function isLevelComplete(
  kanjiIds: readonly string[],
  isPassed: (id: string) => boolean,
): boolean {
  if (kanjiIds.length === 0) return false;
  const passed = kanjiIds.filter(isPassed).length;
  return passed / kanjiIds.length >= LEVEL_GATE_RATIO;
}

/** Lowest level above `fromLevel` that is not completed; `maxLevel` when none is left. */
export function nextActiveLevel(
  fromLevel: number,
  completed: ReadonlySet<number>,
  maxLevel: number,
): number {
  for (let level = fromLevel + 1; level <= maxLevel; level++) {
    if (!completed.has(level)) return level;
  }
  return maxLevel;
}

export function canPickLevel(
  level: number,
  completed: ReadonlySet<number>,
  maxLevel: number,
): boolean {
  return level >= 1 && level <= maxLevel && !completed.has(level);
}

export function levelState(
  level: number,
  activeLevel: number,
  completed: ReadonlySet<number>,
): LevelState {
  if (completed.has(level)) return 'completed';
  if (level === activeLevel) return 'active';
  return level < activeLevel ? 'skipped' : 'not_started';
}

export function allLevelsComplete(completed: ReadonlySet<number>, maxLevel: number): boolean {
  for (let level = 1; level <= maxLevel; level++) {
    if (!completed.has(level)) return false;
  }
  return true;
}

export function levelNeedsTest(level: number): boolean {
  return level >= LEVEL_TEST_FIRST && level <= LEVEL_TEST_LAST;
}

export function isLevelTestPassed(passedPassageCount: number): boolean {
  return passedPassageCount >= LEVEL_TEST_PASSAGES;
}

/** `isLearned` is true for a word that is started (any stage) or known. */
export function canTakePassageAsTest(
  kanjiGatePassed: boolean,
  passageWordIds: readonly string[],
  isLearned: (id: string) => boolean,
): boolean {
  return kanjiGatePassed && passageWordIds.every(isLearned);
}

/**
 * A stored `completed_levels` value as sorted levels with no repeats; `null` when it is not a
 * JSON list of whole levels (1 or more). Shared by the preference reader and the sync merge.
 */
export function parseLevelList(value: string): number[] | null {
  let parsed: unknown;
  try {
    parsed = JSON.parse(value);
  } catch {
    return null;
  }
  if (!Array.isArray(parsed)) return null;
  if (!parsed.every((level) => Number.isInteger(level) && level >= 1)) return null;
  return [...new Set(parsed as number[])].sort((a, b) => a - b);
}

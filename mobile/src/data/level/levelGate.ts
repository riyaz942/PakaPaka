import type { SQLiteDatabase } from 'expo-sqlite';

import { GURU_PLUS } from '@/core/content/passageUnlock';
import {
  canPickLevel,
  canTakePassageAsTest,
  isLevelComplete,
  isLevelTestPassed,
  LEVEL_GATE_RATIO,
  LEVEL_TEST_PASSAGES,
  levelNeedsTest,
  nextActiveLevel,
} from '@/core/level/levelState';
import { getMaxLevel, listKanjiIdsByLevel } from '@/data/curriculum/levelRepository';
import {
  getPassageQuestions,
  getPassageWordIds,
  listPassagesByLevel,
} from '@/data/curriculum/passageRepository';
import {
  bulkSetStudyStatusKnown,
  listKnownItemIds,
} from '@/data/user/itemStudyStatusRepository';
import {
  getPassagePracticeResults,
  upsertPassagePracticeResult,
} from '@/data/user/passagePracticeRepository';
import { listItemIdsForLevelRange } from '@/data/user/placementRepository';
import {
  addCompletedLevels,
  getActiveLevel,
  getCompletedLevels,
  setActiveLevel,
} from '@/data/user/preferencesRepository';
import { getSrsStatesForItems } from '@/data/user/srsStateRepository';
import type { AppError, Result } from '@/types/result.types';

export type LevelRefresh = { newlyCompleted: number[]; activeLevel: number };

export type LevelGateProgress = { passed: number; total: number; needed: number };

export type LevelTestPassage = { passageId: string; passed: boolean; canTake: boolean };

export type LevelTestProgress = {
  passed: number;
  needed: typeof LEVEL_TEST_PASSAGES;
  kanjiGatePassed: boolean;
  passages: LevelTestPassage[];
};

function attempt<T>(code: string, run: () => T): Result<T, AppError> {
  try {
    return { ok: true, value: run() };
  } catch (cause) {
    return { ok: false, error: { code, message: String(cause), cause } };
  }
}

/** What the learner has done with a set of items, read in one batch. */
function readItemProgress(userDb: SQLiteDatabase, itemIds: string[]) {
  const states = getSrsStatesForItems(userDb, itemIds);
  const known = listKnownItemIds(userDb, itemIds);
  return {
    /** Guru or higher, or marked known: counts toward the kanji gate. */
    isPassed: (id: string) => {
      const stage = states.get(id)?.srsStageLabel;
      return known.has(id) || (stage !== undefined && GURU_PLUS.has(stage));
    },
    /** Started (any stage) or marked known: a word the level test may use. */
    isLearned: (id: string) => known.has(id) || states.has(id),
  };
}

/** A passage is passed when it has questions and every one has a correct row (§7.4). */
function isPassagePassed(
  curriculumDb: SQLiteDatabase,
  userDb: SQLiteDatabase,
  passageId: string,
): boolean {
  const questions = getPassageQuestions(curriculumDb, passageId);
  if (questions.length === 0) return false;
  const correct = new Set(
    getPassagePracticeResults(userDb, passageId)
      .filter((row) => row.isCorrect)
      .map((row) => row.questionId),
  );
  return questions.every((question) => correct.has(question.id));
}

function countPassedPassages(
  curriculumDb: SQLiteDatabase,
  userDb: SQLiteDatabase,
  level: number,
): number {
  return listPassagesByLevel(curriculumDb, level).filter((passage) =>
    isPassagePassed(curriculumDb, userDb, passage.id),
  ).length;
}

/**
 * Adds every level of `levels` that is not completed and whose gate passes now; then, when the
 * active level is completed, moves it to the next level that is not completed. `testRequired`
 * false skips the level test for these levels only. A missing `active_level` reads as 1 and is
 * written only when it moves, so this never stands in for the one-time conversion's trigger.
 * Writes `completed_levels` before `active_level`, so a later call repairs a partial write.
 */
function refreshLevels(
  curriculumDb: SQLiteDatabase,
  userDb: SQLiteDatabase,
  levels: readonly number[],
  testRequired: boolean,
): LevelRefresh {
  const maxLevel = getMaxLevel(curriculumDb);
  const completed = new Set(getCompletedLevels(userDb));
  const candidates = levels.filter(
    (level) => level >= 1 && level <= maxLevel && !completed.has(level),
  );

  const kanjiByLevel = new Map(
    candidates.map((level) => [level, listKanjiIdsByLevel(curriculumDb, level)] as const),
  );
  const { isPassed } = readItemProgress(userDb, [...kanjiByLevel.values()].flat());

  const newlyCompleted = candidates.filter((level) => {
    if (!isLevelComplete(kanjiByLevel.get(level) ?? [], isPassed)) return false;
    if (!testRequired || !levelNeedsTest(level)) return true;
    return isLevelTestPassed(countPassedPassages(curriculumDb, userDb, level));
  });
  if (newlyCompleted.length > 0) addCompletedLevels(userDb, newlyCompleted);

  const allCompleted = new Set([...completed, ...newlyCompleted]);
  let activeLevel = getActiveLevel(userDb) ?? 1;
  if (allCompleted.has(activeLevel)) {
    activeLevel = nextActiveLevel(activeLevel, allCompleted, maxLevel);
    setActiveLevel(userDb, activeLevel);
  }
  return { newlyCompleted, activeLevel };
}

function levelRange(fromLevel: number, toLevel: number): number[] {
  const levels: number[] = [];
  for (let level = fromLevel; level <= toLevel; level++) levels.push(level);
  return levels;
}

/**
 * Checks every level that is not completed (spec §7.4). `testRequired` (default `true`) asks
 * levels 2–20 for the level test too. The no-test paths (placement, import, conversion) pass
 * `{ testRequired: false }`. Runs at the end of a review session and on Home focus.
 */
export function refreshLevelProgress(
  curriculumDb: SQLiteDatabase,
  userDb: SQLiteDatabase,
  options?: { testRequired?: boolean },
): Result<LevelRefresh, AppError> {
  return attempt('LEVEL_REFRESH_FAILED', () =>
    refreshLevels(
      curriculumDb,
      userDb,
      levelRange(1, getMaxLevel(curriculumDb)),
      options?.testRequired ?? true,
    ),
  );
}

/** Passages of `level` whose every question has a correct row in `passage_practice_results`. */
export function getPassedPassageCount(
  curriculumDb: SQLiteDatabase,
  userDb: SQLiteDatabase,
  level: number,
): Result<number, AppError> {
  return attempt('LEVEL_READ_FAILED', () => countPassedPassages(curriculumDb, userDb, level));
}

/** Home's "Level 4 test — pass 2 of these 3 passages. 1 passed." */
export function getLevelTestProgress(
  curriculumDb: SQLiteDatabase,
  userDb: SQLiteDatabase,
  level: number,
): Result<LevelTestProgress, AppError> {
  return attempt('LEVEL_READ_FAILED', () => {
    const kanjiIds = listKanjiIdsByLevel(curriculumDb, level);
    const passageWords = listPassagesByLevel(curriculumDb, level).map((passage) => ({
      passageId: passage.id,
      wordIds: getPassageWordIds(curriculumDb, passage.id),
    }));
    const { isPassed, isLearned } = readItemProgress(userDb, [
      ...kanjiIds,
      ...passageWords.flatMap((passage) => passage.wordIds),
    ]);
    const kanjiGatePassed = isLevelComplete(kanjiIds, isPassed);
    const passages = passageWords.map(({ passageId, wordIds }) => ({
      passageId,
      passed: isPassagePassed(curriculumDb, userDb, passageId),
      canTake: canTakePassageAsTest(kanjiGatePassed, wordIds, isLearned),
    }));
    return {
      passed: passages.filter((passage) => passage.passed).length,
      needed: LEVEL_TEST_PASSAGES,
      kanjiGatePassed,
      passages,
    };
  });
}

/**
 * Stores a level-test answer (§7.4): only a correct, non-empty answer, and never over a row that
 * is already correct. A wrong answer is never stored. `value` is true when a row was written.
 */
export function recordTestAnswer(
  userDb: SQLiteDatabase,
  passageId: string,
  questionId: string,
  userAnswer: string,
  isCorrect: boolean,
): Result<boolean, AppError> {
  return attempt('LEVEL_TEST_WRITE_FAILED', () => {
    if (isCorrect !== true || userAnswer.trim() === '') return false;
    const alreadyCorrect = getPassagePracticeResults(userDb, passageId).some(
      (row) => row.questionId === questionId && row.isCorrect,
    );
    if (alreadyCorrect) return false;
    upsertPassagePracticeResult(userDb, { passageId, questionId, userAnswer, isCorrect: true });
    return true;
  });
}

/** Moves lessons to `level`. A completed level, or one outside 1–max, is `level_not_pickable`. */
export function pickActiveLevel(
  curriculumDb: SQLiteDatabase,
  userDb: SQLiteDatabase,
  level: number,
): Result<void, AppError> {
  const pickable = attempt('LEVEL_PICK_FAILED', () =>
    canPickLevel(level, new Set(getCompletedLevels(userDb)), getMaxLevel(curriculumDb)),
  );
  if (!pickable.ok) return pickable;
  if (!pickable.value) {
    return {
      ok: false,
      error: { code: 'level_not_pickable', message: `Level ${level} cannot be picked` },
    };
  }
  return attempt('LEVEL_PICK_FAILED', () => setActiveLevel(userDb, level));
}

/**
 * Bulk mark-known by level range: every item of levels `fromLevel`–`toLevel` becomes known, then
 * those levels complete on the kanji gate with no level test (§7.4). Levels outside the range
 * keep the normal path.
 */
export function markLevelsKnown(
  curriculumDb: SQLiteDatabase,
  userDb: SQLiteDatabase,
  fromLevel: number,
  toLevel: number,
): Result<LevelRefresh, AppError> {
  return attempt('LEVEL_MARK_KNOWN_FAILED', () => {
    bulkSetStudyStatusKnown(userDb, listItemIdsForLevelRange(curriculumDb, fromLevel, toLevel));
    return refreshLevels(curriculumDb, userDb, levelRange(fromLevel, toLevel), false);
  });
}

/** Home's "22 of 30 kanji at Guru. 5 more to level up." */
export function getLevelGateProgress(
  curriculumDb: SQLiteDatabase,
  userDb: SQLiteDatabase,
  level: number,
): Result<LevelGateProgress, AppError> {
  return attempt('LEVEL_READ_FAILED', () => {
    const kanjiIds = listKanjiIdsByLevel(curriculumDb, level);
    const { isPassed } = readItemProgress(userDb, kanjiIds);
    const passed = kanjiIds.filter(isPassed).length;
    const total = kanjiIds.length;
    // The epsilon keeps a float product such as 27.000000000000004 from asking for one kanji more.
    const required = Math.ceil(total * LEVEL_GATE_RATIO - 1e-9);
    return { passed, total, needed: Math.max(0, required - passed) };
  });
}

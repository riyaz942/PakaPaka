import type { SQLiteDatabase } from 'expo-sqlite';

import { GURU_PLUS } from '@/core/content/passageUnlock';
import { isLevelComplete, nextActiveLevel } from '@/core/level/levelState';
import {
  getJlptEquivalence,
  getMaxLevel,
  listKanjiIdsByLevel,
  type JlptEquivalenceRow,
} from '@/data/curriculum/levelRepository';
import { listKnownItemIds } from '@/data/user/itemStudyStatusRepository';
import {
  addCompletedLevels,
  clearPreference,
  getActiveLevel,
  getCompletedLevels,
  getPreference,
  isOnboardingCompleted,
  PREFERENCE_KEYS,
  setActiveLevel,
  setPreference,
} from '@/data/user/preferencesRepository';
import { getSrsStatesForItems } from '@/data/user/srsStateRepository';
import type { AppError, Result } from '@/types/result.types';

/**
 * The first ladder level for a stored JLPT start level (spec §7.9). The one place app logic reads
 * a JLPT value: only to convert the old preference.
 */
function startLevelFor(startingJlpt: string | null, rows: readonly JlptEquivalenceRow[]): number {
  const n5 = rows.find((row) => row.jlpt === 'N5');
  const n4 = rows.find((row) => row.jlpt === 'N4');
  switch (startingJlpt) {
    case 'N5':
      return n5?.firstLevel ?? 1;
    case 'N4':
      return n4?.firstLevel ?? 1;
    case 'N3':
    case 'N2':
    case 'N1':
      return (n4?.lastLevel ?? 0) + 1;
    default:
      return 1;
  }
}

/** Levels whose kanji gate passes now: Guru or higher, or marked known. No level test (§7.4). */
function levelsPassingGate(
  curriculumDb: SQLiteDatabase,
  userDb: SQLiteDatabase,
  maxLevel: number,
): number[] {
  const kanjiByLevel = new Map<number, string[]>();
  for (let level = 1; level <= maxLevel; level++) {
    kanjiByLevel.set(level, listKanjiIdsByLevel(curriculumDb, level));
  }
  const kanjiIds = [...kanjiByLevel.values()].flat();
  const states = getSrsStatesForItems(userDb, kanjiIds);
  const known = listKnownItemIds(userDb, kanjiIds);
  const isPassed = (id: string) => {
    const stage = states.get(id)?.srsStageLabel;
    return known.has(id) || (stage !== undefined && GURU_PLUS.has(stage));
  };
  return [...kanjiByLevel]
    .filter(([, ids]) => isLevelComplete(ids, isPassed))
    .map(([level]) => level);
}

/**
 * One-time move from the JLPT start level to the ladder (spec §7.9), and the "a completed active
 * level moves forward" rule (§7.4). Idempotent; runs after the curriculum attach at start-up, inside
 * a backup restore, and after a sync apply that changed rows.
 *
 * - `active_level` missing: `completed_levels` gets every level whose kanji gate passes now;
 *   `active_level` = the old start level, or the next level that is not completed;
 *   `starting_jlpt_level` is deleted. A returning learner (onboarding already completed) also gets
 *   `level_change_notice` = 'pending', unless it is already 'seen'. A new install takes this branch
 *   too, with onboarding not completed, and gets no notice.
 * - `active_level` set but completed (for example after a sync merge): it moves forward.
 *
 * It opens no transaction, so a restore can run it inside its own. The writes come in an order
 * that a later call repairs: `active_level` is written after `completed_levels` and after the
 * notice.
 */
export function convertJlptPreference(
  curriculumDb: SQLiteDatabase,
  userDb: SQLiteDatabase,
): Result<void, AppError> {
  try {
    const activeLevel = getActiveLevel(userDb);
    if (activeLevel !== null) {
      const completed = new Set(getCompletedLevels(userDb));
      if (completed.has(activeLevel)) {
        setActiveLevel(userDb, nextActiveLevel(activeLevel, completed, getMaxLevel(curriculumDb)));
      }
      return { ok: true, value: undefined };
    }

    const maxLevel = getMaxLevel(curriculumDb);
    addCompletedLevels(userDb, levelsPassingGate(curriculumDb, userDb, maxLevel));
    const completed = new Set(getCompletedLevels(userDb));
    const start = startLevelFor(
      getPreference(userDb, PREFERENCE_KEYS.startingJlptLevel),
      getJlptEquivalence(curriculumDb),
    );
    if (
      isOnboardingCompleted(userDb) &&
      getPreference(userDb, PREFERENCE_KEYS.levelChangeNotice) !== 'seen'
    ) {
      setPreference(userDb, PREFERENCE_KEYS.levelChangeNotice, 'pending');
    }
    setActiveLevel(userDb, completed.has(start) ? nextActiveLevel(start, completed, maxLevel) : start);
    clearPreference(userDb, PREFERENCE_KEYS.startingJlptLevel);
    return { ok: true, value: undefined };
  } catch (cause) {
    return {
      ok: false,
      error: { code: 'LEVEL_CONVERSION_FAILED', message: String(cause), cause },
    };
  }
}

import { openDatabaseAsync, type SQLiteDatabase } from 'expo-sqlite';

import {
  __mockResetSqlite,
  __mockSetItems,
  __mockSetItemStudyStatuses,
  __mockSetLevelJlptEquivalence,
  __mockSetSrsStates,
} from '../../../__mocks__/expo-sqlite';

import { mergePreferences } from '@/core/sync/mergeSpecial';
import { convertJlptPreference } from '@/data/level/convertJlptPreference';
import { migrations } from '@/data/migrations';
import { runMigrations } from '@/data/migrations/migrationRunner';
import {
  getActiveLevel,
  getCompletedLevels,
  getPreference,
  PREFERENCE_KEYS,
  setActiveLevel,
  setOnboardingCompleted,
  setPreference,
} from '@/data/user/preferencesRepository';

const CURRICULUM = 'curriculum.db.test';
const USER = 'user.db';
const AT = '2026-11-01T00:00:00.000Z';

// A small ladder: 5 levels of 30 kanji. N5 = levels 1–2, N4 = levels 3–4, level 5 is beyond N4.
const KANJI_PER_LEVEL = 30;
const MAX_LEVEL = 5;

function kanjiId(level: number, index: number): number {
  return (level - 1) * KANJI_PER_LEVEL + index + 1;
}

function ladderItems() {
  const rows = [];
  for (let level = 1; level <= MAX_LEVEL; level++) {
    for (let index = 0; index < KANJI_PER_LEVEL; index++) {
      const id = kanjiId(level, index);
      rows.push({ id, item_type: 'kanji', level, slug: `kanji-${id}`, sort_order: index + 1 });
    }
  }
  // A word at level 1 that is not at Guru: only kanji count toward the gate.
  rows.push({ id: 1000, item_type: 'vocabulary', level: 1, slug: 'word', sort_order: 99 });
  return rows;
}

/** The first `count` kanji of `level`. */
function kanjiOf(level: number, count: number): number[] {
  return Array.from({ length: count }, (_, index) => kanjiId(level, index));
}

function srsRow(itemId: number, stage: string) {
  return {
    item_id: itemId,
    stability: 10,
    difficulty: 5,
    due_date: AT,
    fsrs_state: 'review',
    reps: 4,
    lapses: 0,
    is_burned: 0,
    srs_stage_label: stage,
    updated_at: AT,
  };
}

async function setup(): Promise<{ curriculumDb: SQLiteDatabase; userDb: SQLiteDatabase }> {
  const curriculumDb = await openDatabaseAsync(CURRICULUM);
  __mockSetItems(CURRICULUM, ladderItems());
  __mockSetLevelJlptEquivalence(CURRICULUM, [
    { jlpt: 'N5', first_level: 1, last_level: 2 },
    { jlpt: 'N4', first_level: 3, last_level: 4 },
  ]);
  const userDb = await openDatabaseAsync(USER);
  expect(runMigrations(userDb, migrations).ok).toBe(true);
  return { curriculumDb, userDb };
}

describe('convertJlptPreference', () => {
  beforeEach(() => {
    __mockResetSqlite();
  });

  it('converts an N5 user with 27 of 30 level-1 kanji at Guru, and a second run changes nothing', async () => {
    const { curriculumDb, userDb } = await setup();
    setPreference(userDb, PREFERENCE_KEYS.startingJlptLevel, 'N5');
    __mockSetSrsStates(USER, [
      ...kanjiOf(1, 27).map((id) => srsRow(id, 'guru')),
      srsRow(kanjiId(1, 27), 'apprentice'),
      srsRow(1000, 'apprentice'),
    ]);

    expect(convertJlptPreference(curriculumDb, userDb)).toEqual({ ok: true, value: undefined });

    expect(getCompletedLevels(userDb)).toEqual([1]);
    expect(getActiveLevel(userDb)).toBe(2);
    expect(getPreference(userDb, PREFERENCE_KEYS.startingJlptLevel)).toBeNull();

    expect(convertJlptPreference(curriculumDb, userDb).ok).toBe(true);
    expect(getCompletedLevels(userDb)).toEqual([1]);
    expect(getActiveLevel(userDb)).toBe(2);
  });

  it('does not complete a level with 26 of 30 kanji at Guru', async () => {
    const { curriculumDb, userDb } = await setup();
    setPreference(userDb, PREFERENCE_KEYS.startingJlptLevel, 'N5');
    __mockSetSrsStates(USER, kanjiOf(1, 26).map((id) => srsRow(id, 'master')));

    expect(convertJlptPreference(curriculumDb, userDb).ok).toBe(true);

    expect(getCompletedLevels(userDb)).toEqual([]);
    expect(getActiveLevel(userDb)).toBe(1);
  });

  it('counts kanji marked known toward the gate', async () => {
    const { curriculumDb, userDb } = await setup();
    setPreference(userDb, PREFERENCE_KEYS.startingJlptLevel, 'N5');
    __mockSetItemStudyStatuses(
      USER,
      kanjiOf(1, 27).map((id) => ({ item_id: id, status: 'known', updated_at: AT })),
    );

    expect(convertJlptPreference(curriculumDb, userDb).ok).toBe(true);

    expect(getCompletedLevels(userDb)).toEqual([1]);
    expect(getActiveLevel(userDb)).toBe(2);
  });

  it('starts an N4 user at the first level of the N4 row', async () => {
    const { curriculumDb, userDb } = await setup();
    setPreference(userDb, PREFERENCE_KEYS.startingJlptLevel, 'N4');

    expect(convertJlptPreference(curriculumDb, userDb).ok).toBe(true);

    expect(getActiveLevel(userDb)).toBe(3);
    expect(getCompletedLevels(userDb)).toEqual([]);
    expect(getPreference(userDb, PREFERENCE_KEYS.startingJlptLevel)).toBeNull();
  });

  it.each(['N3', 'N2', 'N1'])('starts an %s user at the level after the last N4 level', async (jlpt) => {
    const { curriculumDb, userDb } = await setup();
    setPreference(userDb, PREFERENCE_KEYS.startingJlptLevel, jlpt);

    expect(convertJlptPreference(curriculumDb, userDb).ok).toBe(true);

    expect(getActiveLevel(userDb)).toBe(5);
  });

  it('starts at level 1 when no starting level is stored (a new install)', async () => {
    const { curriculumDb, userDb } = await setup();

    expect(convertJlptPreference(curriculumDb, userDb).ok).toBe(true);

    expect(getActiveLevel(userDb)).toBe(1);
    expect(getCompletedLevels(userDb)).toEqual([]);
  });

  it('moves an N4 user past a start level that is already completed', async () => {
    const { curriculumDb, userDb } = await setup();
    setPreference(userDb, PREFERENCE_KEYS.startingJlptLevel, 'N4');
    __mockSetSrsStates(USER, [...kanjiOf(1, 30), ...kanjiOf(3, 30)].map((id) => srsRow(id, 'guru')));

    expect(convertJlptPreference(curriculumDb, userDb).ok).toBe(true);

    // Level 2 stays skipped: below the start, not completed.
    expect(getCompletedLevels(userDb)).toEqual([1, 3]);
    expect(getActiveLevel(userDb)).toBe(4);
  });

  it('keeps the active level at the last level when every level is completed', async () => {
    const { curriculumDb, userDb } = await setup();
    setPreference(userDb, PREFERENCE_KEYS.startingJlptLevel, 'N5');
    __mockSetSrsStates(
      USER,
      Array.from({ length: MAX_LEVEL }, (_, index) => kanjiOf(index + 1, 30))
        .flat()
        .map((id) => srsRow(id, 'burned')),
    );

    expect(convertJlptPreference(curriculumDb, userDb).ok).toBe(true);

    expect(getCompletedLevels(userDb)).toEqual([1, 2, 3, 4, 5]);
    expect(getActiveLevel(userDb)).toBe(MAX_LEVEL);
  });

  it('leaves an active level that is not completed as it is, and does not recount the gates', async () => {
    const { curriculumDb, userDb } = await setup();
    setActiveLevel(userDb, 4);
    setPreference(userDb, PREFERENCE_KEYS.completedLevels, '[1]');
    __mockSetSrsStates(USER, kanjiOf(2, 30).map((id) => srsRow(id, 'guru')));

    expect(convertJlptPreference(curriculumDb, userDb).ok).toBe(true);

    expect(getActiveLevel(userDb)).toBe(4);
    expect(getCompletedLevels(userDb)).toEqual([1]);
  });

  // Review Focus 2: device A completed level 3 while device B was active on 3.
  it('after a merge makes the active level completed, moves the active level forward', async () => {
    const { curriculumDb, userDb } = await setup();
    const pref = (value: string) => ({ key: PREFERENCE_KEYS.completedLevels, value, updatedAt: AT });

    const merged = mergePreferences([pref('[1]')], [pref('[1,2]')], [pref('[1,3]')]);
    expect(merged.conflicts).toEqual([]);
    for (const row of merged.rows) setPreference(userDb, row.key, row.value);
    setActiveLevel(userDb, 3);

    expect(convertJlptPreference(curriculumDb, userDb).ok).toBe(true);

    expect(getCompletedLevels(userDb)).toEqual([1, 2, 3]);
    expect(getActiveLevel(userDb)).toBe(4);
  });

  it('marks the notice pending for a returning learner (onboarding completed, no active level)', async () => {
    const { curriculumDb, userDb } = await setup();
    setOnboardingCompleted(userDb);
    setPreference(userDb, PREFERENCE_KEYS.startingJlptLevel, 'N5');

    expect(convertJlptPreference(curriculumDb, userDb).ok).toBe(true);

    expect(getPreference(userDb, PREFERENCE_KEYS.levelChangeNotice)).toBe('pending');
  });

  it('writes no notice for a new install (onboarding not completed)', async () => {
    const { curriculumDb, userDb } = await setup();

    expect(convertJlptPreference(curriculumDb, userDb).ok).toBe(true);

    expect(getPreference(userDb, PREFERENCE_KEYS.levelChangeNotice)).toBeNull();
  });

  it('writes no notice when active_level is already set', async () => {
    const { curriculumDb, userDb } = await setup();
    setActiveLevel(userDb, 3);
    setOnboardingCompleted(userDb);

    expect(convertJlptPreference(curriculumDb, userDb).ok).toBe(true);

    expect(getPreference(userDb, PREFERENCE_KEYS.levelChangeNotice)).toBeNull();
  });

  it('does not set the notice pending again once it is seen', async () => {
    const { curriculumDb, userDb } = await setup();
    setOnboardingCompleted(userDb);
    setPreference(userDb, PREFERENCE_KEYS.levelChangeNotice, 'seen');

    expect(convertJlptPreference(curriculumDb, userDb).ok).toBe(true);

    expect(getPreference(userDb, PREFERENCE_KEYS.levelChangeNotice)).toBe('seen');
  });

  it('returns an error instead of throwing when a read fails', async () => {
    const { userDb } = await setup();
    const brokenCurriculumDb = {
      getFirstSync: () => {
        throw new Error('disk I/O error');
      },
      getAllSync: () => {
        throw new Error('disk I/O error');
      },
    } as unknown as SQLiteDatabase;

    const result = convertJlptPreference(brokenCurriculumDb, userDb);

    expect(result.ok).toBe(false);
    if (result.ok) return;
    expect(result.error.code).toBe('LEVEL_CONVERSION_FAILED');
    expect(getActiveLevel(userDb)).toBeNull();
  });
});

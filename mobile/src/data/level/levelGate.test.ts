import { openDatabaseAsync, type SQLiteDatabase } from 'expo-sqlite';

import {
  __mockResetSqlite,
  __mockSetItems,
  __mockSetItemStudyStatuses,
  __mockSetPassagePracticeResults,
  __mockSetPassageQuestions,
  __mockSetPassageVocabularyLinks,
  __mockSetReadingPassages,
  __mockSetSrsStates,
} from '../../../__mocks__/expo-sqlite';

import {
  getLevelGateProgress,
  getLevelTestProgress,
  getPassedPassageCount,
  markLevelsKnown,
  pickActiveLevel,
  recordTestAnswer,
  refreshLevelProgress,
} from '@/data/level/levelGate';
import { migrations } from '@/data/migrations';
import { runMigrations } from '@/data/migrations/migrationRunner';
import { listStudyStatusesForItems } from '@/data/user/itemStudyStatusRepository';
import { getPassagePracticeResults } from '@/data/user/passagePracticeRepository';
import {
  addCompletedLevels,
  getActiveLevel,
  getCompletedLevels,
  setActiveLevel,
} from '@/data/user/preferencesRepository';

const CURRICULUM = 'curriculum.db.test';
const USER = 'user.db';
const AT = '2026-11-01T00:00:00.000Z';

// A small ladder: 22 levels of 30 kanji, so level 4 needs a test and level 21 does not.
const KANJI_PER_LEVEL = 30;
const MAX_LEVEL = 22;

// Level 4 has three passages, two questions each, one word each.
const PASSAGES = [401, 402, 403];
const WORD_OF_PASSAGE: Record<number, number> = { 401: 9001, 402: 9002, 403: 9003 };
const RADICAL_LEVEL_2 = 8001;
const WORD_LEVEL_3 = 8002;

function kanjiId(level: number, index: number): number {
  return (level - 1) * KANJI_PER_LEVEL + index + 1;
}

/** The first `count` kanji of `level`. */
function kanjiOf(level: number, count: number): number[] {
  return Array.from({ length: count }, (_, index) => kanjiId(level, index));
}

function questionIds(passageId: number): number[] {
  return [passageId * 10 + 1, passageId * 10 + 2];
}

function ladderItems() {
  const rows: Record<string, unknown>[] = [];
  for (let level = 1; level <= MAX_LEVEL; level++) {
    for (let index = 0; index < KANJI_PER_LEVEL; index++) {
      const id = kanjiId(level, index);
      rows.push({ id, item_type: 'kanji', level, slug: `kanji-${id}`, sort_order: index + 1 });
    }
  }
  rows.push({ id: RADICAL_LEVEL_2, item_type: 'radical', level: 2, slug: 'radical', sort_order: 1 });
  rows.push({ id: WORD_LEVEL_3, item_type: 'vocabulary', level: 3, slug: 'word-3', sort_order: 1 });
  for (const passageId of PASSAGES) {
    const wordId = WORD_OF_PASSAGE[passageId];
    rows.push({ id: wordId, item_type: 'vocabulary', level: 4, slug: `word-${wordId}`, sort_order: 2 });
  }
  return rows;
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

/** One correct row per question of each passage in `passageIds`. */
function passedRows(passageIds: number[]) {
  return passageIds.flatMap((passageId) =>
    questionIds(passageId).map((questionId) => ({
      passage_id: passageId,
      question_id: questionId,
      is_correct: 1,
      user_answer: 'ok',
      answered_at: AT,
    })),
  );
}

async function setup(): Promise<{ curriculumDb: SQLiteDatabase; userDb: SQLiteDatabase }> {
  const curriculumDb = await openDatabaseAsync(CURRICULUM);
  __mockSetItems(CURRICULUM, ladderItems());
  __mockSetReadingPassages(
    CURRICULUM,
    PASSAGES.map((id, index) => ({
      id,
      title: `Passage ${id}`,
      body: 'body',
      level: 4,
      sort_order: index + 1,
    })),
  );
  __mockSetPassageQuestions(
    CURRICULUM,
    PASSAGES.flatMap((passageId) =>
      questionIds(passageId).map((id, index) => ({
        id,
        passage_id: passageId,
        prompt: 'question',
        prompt_furigana: null,
        accepted_answers: '["ok"]',
        sort_order: index + 1,
      })),
    ),
  );
  __mockSetPassageVocabularyLinks(
    CURRICULUM,
    PASSAGES.map((passageId) => ({
      passage_id: passageId,
      vocabulary_item_id: WORD_OF_PASSAGE[passageId],
    })),
  );
  const userDb = await openDatabaseAsync(USER);
  expect(runMigrations(userDb, migrations).ok).toBe(true);
  return { curriculumDb, userDb };
}

/** Active on `active`, every level below it completed. */
function startAt(userDb: SQLiteDatabase, active: number): void {
  addCompletedLevels(
    userDb,
    Array.from({ length: active - 1 }, (_, index) => index + 1),
  );
  setActiveLevel(userDb, active);
}

describe('refreshLevelProgress', () => {
  beforeEach(() => {
    __mockResetSqlite();
  });

  it('completes level 1 on 27 of 30 kanji at Guru with no test, and the active level moves on', async () => {
    const { curriculumDb, userDb } = await setup();
    setActiveLevel(userDb, 1);
    __mockSetSrsStates(USER, kanjiOf(1, 27).map((id) => srsRow(id, 'guru')));

    expect(refreshLevelProgress(curriculumDb, userDb)).toEqual({
      ok: true,
      value: { newlyCompleted: [1], activeLevel: 2 },
    });
    expect(getCompletedLevels(userDb)).toEqual([1]);
    expect(getActiveLevel(userDb)).toBe(2);
  });

  it('does not complete level 1 on 26 of 30 kanji at Guru', async () => {
    const { curriculumDb, userDb } = await setup();
    setActiveLevel(userDb, 1);
    __mockSetSrsStates(USER, kanjiOf(1, 26).map((id) => srsRow(id, 'guru')));

    expect(refreshLevelProgress(curriculumDb, userDb)).toEqual({
      ok: true,
      value: { newlyCompleted: [], activeLevel: 1 },
    });
    expect(getCompletedLevels(userDb)).toEqual([]);
  });

  it('keeps level 4 open until 2 of its passages are passed, then completes it', async () => {
    const { curriculumDb, userDb } = await setup();
    startAt(userDb, 4);
    __mockSetSrsStates(USER, kanjiOf(4, 27).map((id) => srsRow(id, 'guru')));

    // Kanji gate passes, test not passed.
    expect(refreshLevelProgress(curriculumDb, userDb)).toEqual({
      ok: true,
      value: { newlyCompleted: [], activeLevel: 4 },
    });

    // One passage passed; a second one has only one of its two questions correct.
    __mockSetPassagePracticeResults(USER, [...passedRows([401]), passedRows([402])[0]]);
    expect(refreshLevelProgress(curriculumDb, userDb)).toEqual({
      ok: true,
      value: { newlyCompleted: [], activeLevel: 4 },
    });
    expect(getCompletedLevels(userDb)).toEqual([1, 2, 3]);

    // Two passages passed.
    __mockSetPassagePracticeResults(USER, passedRows([401, 402]));
    expect(refreshLevelProgress(curriculumDb, userDb)).toEqual({
      ok: true,
      value: { newlyCompleted: [4], activeLevel: 5 },
    });
    expect(getCompletedLevels(userDb)).toEqual([1, 2, 3, 4]);
    expect(getActiveLevel(userDb)).toBe(5);
  });

  it('does not count a passage with a wrong row for one of its questions', async () => {
    const { curriculumDb, userDb } = await setup();
    startAt(userDb, 4);
    __mockSetSrsStates(USER, kanjiOf(4, 27).map((id) => srsRow(id, 'guru')));
    const [first, second] = passedRows([402]);
    __mockSetPassagePracticeResults(USER, [
      ...passedRows([401]),
      first,
      { ...second, is_correct: 0 },
    ]);

    expect(getPassedPassageCount(curriculumDb, userDb, 4)).toEqual({ ok: true, value: 1 });
    expect(refreshLevelProgress(curriculumDb, userDb).ok).toBe(true);
    expect(getCompletedLevels(userDb)).toEqual([1, 2, 3]);
  });

  it('does not count a passage with no questions as passed', async () => {
    const { curriculumDb, userDb } = await setup();
    startAt(userDb, 4);
    __mockSetSrsStates(USER, kanjiOf(4, 27).map((id) => srsRow(id, 'guru')));
    __mockSetReadingPassages(CURRICULUM, [
      { id: 401, title: 'Passage 401', body: 'body', level: 4, sort_order: 1 },
      { id: 404, title: 'No questions', body: 'body', level: 4, sort_order: 4 },
    ]);
    __mockSetPassagePracticeResults(USER, passedRows([401]));

    expect(getPassedPassageCount(curriculumDb, userDb, 4)).toEqual({ ok: true, value: 1 });
    expect(refreshLevelProgress(curriculumDb, userDb)).toEqual({
      ok: true,
      value: { newlyCompleted: [], activeLevel: 4 },
    });
  });

  it('completes level 21 on the kanji gate alone (no test above level 20)', async () => {
    const { curriculumDb, userDb } = await setup();
    startAt(userDb, 21);
    __mockSetSrsStates(USER, kanjiOf(21, 27).map((id) => srsRow(id, 'guru')));

    expect(refreshLevelProgress(curriculumDb, userDb)).toEqual({
      ok: true,
      value: { newlyCompleted: [21], activeLevel: 22 },
    });
  });

  it('completes a skipped level below the active level when its kanji pass and its test is passed; the active level does not change', async () => {
    const { curriculumDb, userDb } = await setup();
    addCompletedLevels(userDb, [1, 2, 3]);
    setActiveLevel(userDb, 15);
    __mockSetSrsStates(USER, kanjiOf(4, 27).map((id) => srsRow(id, 'guru')));
    __mockSetPassagePracticeResults(USER, passedRows([401, 403]));

    expect(refreshLevelProgress(curriculumDb, userDb)).toEqual({
      ok: true,
      value: { newlyCompleted: [4], activeLevel: 15 },
    });
    expect(getCompletedLevels(userDb)).toEqual([1, 2, 3, 4]);
    expect(getActiveLevel(userDb)).toBe(15);
  });

  it('does not complete a skipped level whose test is not passed', async () => {
    const { curriculumDb, userDb } = await setup();
    addCompletedLevels(userDb, [1, 2, 3]);
    setActiveLevel(userDb, 15);
    __mockSetSrsStates(USER, kanjiOf(4, 27).map((id) => srsRow(id, 'guru')));
    __mockSetPassagePracticeResults(USER, passedRows([401]));

    expect(refreshLevelProgress(curriculumDb, userDb)).toEqual({
      ok: true,
      value: { newlyCompleted: [], activeLevel: 15 },
    });
    expect(getCompletedLevels(userDb)).toEqual([1, 2, 3]);
  });

  it('completes level 4 with no test when testRequired is false', async () => {
    const { curriculumDb, userDb } = await setup();
    startAt(userDb, 4);
    __mockSetSrsStates(USER, kanjiOf(4, 27).map((id) => srsRow(id, 'guru')));

    expect(refreshLevelProgress(curriculumDb, userDb, { testRequired: false })).toEqual({
      ok: true,
      value: { newlyCompleted: [4], activeLevel: 5 },
    });
  });

  it('never removes a completed level whose kanji fell below Guru', async () => {
    const { curriculumDb, userDb } = await setup();
    startAt(userDb, 3);

    expect(refreshLevelProgress(curriculumDb, userDb)).toEqual({
      ok: true,
      value: { newlyCompleted: [], activeLevel: 3 },
    });
    expect(getCompletedLevels(userDb)).toEqual([1, 2]);
  });

  it('reports a newly completed level once: a second refresh reports nothing new', async () => {
    const { curriculumDb, userDb } = await setup();
    setActiveLevel(userDb, 1);
    __mockSetSrsStates(USER, kanjiOf(1, 30).map((id) => srsRow(id, 'master')));

    expect(refreshLevelProgress(curriculumDb, userDb).ok).toBe(true);
    expect(refreshLevelProgress(curriculumDb, userDb)).toEqual({
      ok: true,
      value: { newlyCompleted: [], activeLevel: 2 },
    });
  });

  it('returns an error instead of throwing when a read fails', async () => {
    const { curriculumDb, userDb } = await setup();
    const broken = {
      ...curriculumDb,
      getAllSync: () => {
        throw new Error('disk gone');
      },
      getFirstSync: () => {
        throw new Error('disk gone');
      },
    } as unknown as SQLiteDatabase;

    const result = refreshLevelProgress(broken, userDb);
    expect(result.ok).toBe(false);
    if (!result.ok) expect(result.error.code).toBe('LEVEL_REFRESH_FAILED');
  });
});

describe('getLevelTestProgress', () => {
  beforeEach(() => {
    __mockResetSqlite();
  });

  it('lets a passage be taken only when the kanji gate passes and every word is started or known', async () => {
    const { curriculumDb, userDb } = await setup();
    startAt(userDb, 4);
    __mockSetSrsStates(USER, [
      ...kanjiOf(4, 27).map((id) => srsRow(id, 'guru')),
      srsRow(WORD_OF_PASSAGE[401], 'apprentice'),
    ]);
    __mockSetItemStudyStatuses(USER, [
      { item_id: WORD_OF_PASSAGE[402], status: 'known', updated_at: AT },
    ]);
    __mockSetPassagePracticeResults(USER, passedRows([401]));

    expect(getLevelTestProgress(curriculumDb, userDb, 4)).toEqual({
      ok: true,
      value: {
        passed: 1,
        needed: 2,
        kanjiGatePassed: true,
        passages: [
          { passageId: '401', passed: true, canTake: true },
          { passageId: '402', passed: false, canTake: true },
          { passageId: '403', passed: false, canTake: false },
        ],
      },
    });
  });

  it('lets no passage be taken while the kanji gate does not pass', async () => {
    const { curriculumDb, userDb } = await setup();
    startAt(userDb, 4);
    __mockSetSrsStates(USER, [
      ...kanjiOf(4, 26).map((id) => srsRow(id, 'guru')),
      ...PASSAGES.map((passageId) => srsRow(WORD_OF_PASSAGE[passageId], 'guru')),
    ]);

    const result = getLevelTestProgress(curriculumDb, userDb, 4);
    expect(result.ok).toBe(true);
    if (!result.ok) return;
    expect(result.value.kanjiGatePassed).toBe(false);
    expect(result.value.passages.map((passage) => passage.canTake)).toEqual([false, false, false]);
  });
});

describe('recordTestAnswer', () => {
  beforeEach(() => {
    __mockResetSqlite();
  });

  it('writes nothing for a wrong answer', async () => {
    const { userDb } = await setup();

    expect(recordTestAnswer(userDb, '401', '4011', 'wrong', false)).toEqual({
      ok: true,
      value: false,
    });
    expect(getPassagePracticeResults(userDb, '401')).toEqual([]);
  });

  it('writes a correct answer, and a later wrong answer does not overwrite it', async () => {
    const { userDb } = await setup();

    expect(recordTestAnswer(userDb, '401', '4011', 'ok', true)).toEqual({ ok: true, value: true });
    expect(recordTestAnswer(userDb, '401', '4011', 'wrong', false)).toEqual({
      ok: true,
      value: false,
    });

    const rows = getPassagePracticeResults(userDb, '401');
    expect(rows).toHaveLength(1);
    expect(rows[0]).toMatchObject({ questionId: '4011', isCorrect: true, userAnswer: 'ok' });
  });

  it('does not write over a correct row with a second correct answer', async () => {
    const { userDb } = await setup();
    __mockSetPassagePracticeResults(USER, passedRows([401]));

    expect(recordTestAnswer(userDb, '401', '4011', 'also ok', true)).toEqual({
      ok: true,
      value: false,
    });
    const rows = getPassagePracticeResults(userDb, '401');
    expect(rows.find((row) => row.questionId === '4011')).toMatchObject({
      userAnswer: 'ok',
      answeredAt: AT,
    });
  });

  it('replaces a wrong practice row with a correct test answer', async () => {
    const { userDb } = await setup();
    __mockSetPassagePracticeResults(USER, [
      { passage_id: 401, question_id: 4011, is_correct: 0, user_answer: 'no', answered_at: AT },
    ]);

    expect(recordTestAnswer(userDb, '401', '4011', 'ok', true)).toEqual({ ok: true, value: true });
    expect(getPassagePracticeResults(userDb, '401')[0]).toMatchObject({
      isCorrect: true,
      userAnswer: 'ok',
    });
  });

  it('writes nothing for an empty answer, even when it is called correct', async () => {
    const { userDb } = await setup();

    expect(recordTestAnswer(userDb, '401', '4011', '   ', true)).toEqual({
      ok: true,
      value: false,
    });
    expect(getPassagePracticeResults(userDb, '401')).toEqual([]);
  });
});

describe('markLevelsKnown', () => {
  beforeEach(() => {
    __mockResetSqlite();
  });

  it('Review Focus 5: levels 1-3 on a new user complete with no test, active = 4, each reported once', async () => {
    const { curriculumDb, userDb } = await setup();

    expect(markLevelsKnown(curriculumDb, userDb, 1, 3)).toEqual({
      ok: true,
      value: { newlyCompleted: [1, 2, 3], activeLevel: 4 },
    });
    expect(getCompletedLevels(userDb)).toEqual([1, 2, 3]);
    expect(getActiveLevel(userDb)).toBe(4);

    // Every item in the range is known, not only kanji; nothing above it.
    const statuses = listStudyStatusesForItems(userDb, [
      String(kanjiId(1, 0)),
      String(kanjiId(3, 29)),
      String(RADICAL_LEVEL_2),
      String(WORD_LEVEL_3),
      String(kanjiId(4, 0)),
    ]);
    expect(statuses.get(String(kanjiId(1, 0)))).toBe('known');
    expect(statuses.get(String(kanjiId(3, 29)))).toBe('known');
    expect(statuses.get(String(RADICAL_LEVEL_2))).toBe('known');
    expect(statuses.get(String(WORD_LEVEL_3))).toBe('known');
    expect(statuses.get(String(kanjiId(4, 0)))).toBeUndefined();

    // The level-up is reported once.
    expect(refreshLevelProgress(curriculumDb, userDb)).toEqual({
      ok: true,
      value: { newlyCompleted: [], activeLevel: 4 },
    });
  });

  it('skips the test only for the marked levels: a level outside the range still needs its test', async () => {
    const { curriculumDb, userDb } = await setup();
    __mockSetSrsStates(USER, kanjiOf(4, 27).map((id) => srsRow(id, 'guru')));

    expect(markLevelsKnown(curriculumDb, userDb, 1, 3)).toEqual({
      ok: true,
      value: { newlyCompleted: [1, 2, 3], activeLevel: 4 },
    });
    expect(getCompletedLevels(userDb)).toEqual([1, 2, 3]);
  });

  it('marks levels above the active level without moving it', async () => {
    const { curriculumDb, userDb } = await setup();
    setActiveLevel(userDb, 2);

    expect(markLevelsKnown(curriculumDb, userDb, 5, 6)).toEqual({
      ok: true,
      value: { newlyCompleted: [5, 6], activeLevel: 2 },
    });
  });
});

describe('pickActiveLevel', () => {
  beforeEach(() => {
    __mockResetSqlite();
  });

  it('refuses a completed level', async () => {
    const { curriculumDb, userDb } = await setup();
    startAt(userDb, 4);

    const result = pickActiveLevel(curriculumDb, userDb, 2);
    expect(result.ok).toBe(false);
    if (!result.ok) expect(result.error.code).toBe('level_not_pickable');
    expect(getActiveLevel(userDb)).toBe(4);
  });

  it('refuses a level that does not exist', async () => {
    const { curriculumDb, userDb } = await setup();
    startAt(userDb, 4);

    for (const level of [0, MAX_LEVEL + 1]) {
      const result = pickActiveLevel(curriculumDb, userDb, level);
      expect(result.ok).toBe(false);
      if (!result.ok) expect(result.error.code).toBe('level_not_pickable');
    }
  });

  it('picks level 15', async () => {
    const { curriculumDb, userDb } = await setup();
    startAt(userDb, 4);

    expect(pickActiveLevel(curriculumDb, userDb, 15)).toEqual({ ok: true, value: undefined });
    expect(getActiveLevel(userDb)).toBe(15);
  });
});

describe('getLevelGateProgress', () => {
  beforeEach(() => {
    __mockResetSqlite();
  });

  it('22 of 30 kanji at Guru → 5 more to level up', async () => {
    const { curriculumDb, userDb } = await setup();
    __mockSetSrsStates(USER, [
      ...kanjiOf(1, 22).map((id) => srsRow(id, 'guru')),
      srsRow(kanjiId(1, 22), 'apprentice'),
    ]);

    expect(getLevelGateProgress(curriculumDb, userDb, 1)).toEqual({
      ok: true,
      value: { passed: 22, total: 30, needed: 5 },
    });
  });

  it('counts known kanji, and needs 0 once the gate passes', async () => {
    const { curriculumDb, userDb } = await setup();
    __mockSetSrsStates(USER, kanjiOf(1, 20).map((id) => srsRow(id, 'enlightened')));
    __mockSetItemStudyStatuses(
      USER,
      kanjiOf(1, 30)
        .slice(20)
        .map((id) => ({ item_id: id, status: 'known', updated_at: AT })),
    );

    expect(getLevelGateProgress(curriculumDb, userDb, 1)).toEqual({
      ok: true,
      value: { passed: 30, total: 30, needed: 0 },
    });
  });
});

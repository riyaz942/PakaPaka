/**
 * Lesson-mix acceptance simulator (spec docs/superpowers/specs/2026-10-24-lesson-mix-design.md §10).
 *
 * Drives the real `buildLessonPlan` over the seed curriculum.db for 30 days at
 * light / relaxed / immersive, with all answers correct and with 20% wrong,
 * prints a per-day R/K/V/G table per run, and exits 1 if a pass line fails.
 *
 * `--ladder` (level-ladder plan Task 17) instead runs one perfect learner at the
 * `relaxed` preset from level 1 and prints days per level for levels 1–10 and the
 * mean. Reviews are graded Good through the real FSRS scheduler on the day they
 * fall due, and each level test is passed on the day it opens.
 *
 * Run from the repo root:
 *   npx tsx --tsconfig mobile/tsconfig.json scripts/simulate-lessons.ts [--ladder]
 */
import Database from 'better-sqlite3';
import path from 'node:path';
import type { SQLiteDatabase } from 'expo-sqlite';

import {
  grammarDailyCap,
  grammarPileLimit,
  summarizeGrammarStarts,
} from '@/core/lesson/grammarPace';
import { createInitialSrsState, gradeItem } from '@/core/srs/fsrsScheduler';
import { getPassageQuestions } from '@/data/curriculum/passageRepository';
import {
  getLevelTestProgress,
  recordTestAnswer,
  refreshLevelProgress,
} from '@/data/level/levelGate';
import { listItemIdsByType } from '@/data/curriculum/itemRepository';
import { buildLessonPlan } from '@/data/lessonPlan';
import { migrations } from '@/data/migrations';
import { runMigrations } from '@/data/migrations/migrationRunner';
import { todayKey } from '@/data/user/cognitiveLoadRepository';
import {
  countStartedOrKnownItems,
  listGrammarStarts,
} from '@/data/user/lessonLearnerRepository';
import {
  getCompletedLevels,
  setLessonItemCount,
  setSessionIntensity,
} from '@/data/user/preferencesRepository';
import { getDueSrsStates, upsertSrsState } from '@/data/user/srsStateRepository';
import { createSeededRng } from '@/utils/seededRng';

const CURRICULUM_PATH = path.resolve(__dirname, '../mobile/assets/curriculum-seed/curriculum.db');
const DAYS = 30;
const GURU_AFTER_DAYS = 2;
const FAR_DUE = '2099-01-01T00:00:00.000Z';
const TYPES = ['radical', 'kanji', 'vocabulary', 'grammar'] as const;

type Preset = { name: 'light' | 'relaxed' | 'immersive'; daily: number; perLesson: number };
const PRESETS: Preset[] = [
  { name: 'light', daily: 8, perLesson: 5 },
  { name: 'relaxed', daily: 15, perLesson: 5 },
  { name: 'immersive', daily: 40, perLesson: 10 },
];

/** The sync subset of expo-sqlite the data layer calls, over better-sqlite3. */
class BetterSqliteAdapter {
  constructor(private readonly db: Database.Database) {}

  private static params(params: unknown[]): unknown[] {
    const flat = params.length === 1 && Array.isArray(params[0]) ? params[0] : params;
    return flat.map((value) =>
      value === undefined ? null : typeof value === 'boolean' ? Number(value) : value,
    );
  }

  execSync(source: string): void {
    this.db.exec(source);
  }

  runSync(source: string, ...params: unknown[]) {
    const result = this.db.prepare(source).run(...BetterSqliteAdapter.params(params));
    return { changes: result.changes, lastInsertRowId: Number(result.lastInsertRowid) };
  }

  getAllSync<T>(source: string, ...params: unknown[]): T[] {
    return this.db.prepare(source).all(...BetterSqliteAdapter.params(params)) as T[];
  }

  getFirstSync<T>(source: string, ...params: unknown[]): T | null {
    return (this.db.prepare(source).get(...BetterSqliteAdapter.params(params)) as T) ?? null;
  }

  withTransactionSync(task: () => void): void {
    this.db.transaction(task)();
  }
}

const asExpo = (db: Database.Database) => new BetterSqliteAdapter(db) as unknown as SQLiteDatabase;

type Counts = Record<(typeof TYPES)[number], number>;
const zero = (): Counts => ({ radical: 0, kanji: 0, vocabulary: 0, grammar: 0 });

type RunResult = {
  preset: Preset;
  wrong: boolean;
  days: Counts[];
  lessons: { day: number; key: string }[];
  brakeDays: number;
};

function simulate(curriculumDb: SQLiteDatabase, preset: Preset, wrong: boolean): RunResult {
  const userDb = asExpo(new Database(':memory:'));
  const migrated = runMigrations(userDb, migrations);
  if (!migrated.ok) throw new Error(`migrations failed: ${migrated.error.message}`);
  setSessionIntensity(userDb, preset.name);
  setLessonItemCount(userDb, preset.perLesson);

  const grammarIds = listItemIdsByType(curriculumDb, 'grammar');
  const vocabIds = listItemIdsByType(curriculumDb, 'vocabulary');

  const rng = createSeededRng(`${preset.name}:${wrong ? 'wrong' : 'correct'}`);
  /** Day index (0-based) on whose morning an item is at Guru. */
  const guruDay = new Map<string, number>();
  const result: RunResult = { preset, wrong, days: [], lessons: [], brakeDays: 0 };

  for (let day = 0; day < DAYS; day++) {
    const morning = new Date(2026, 10, 2 + day, 9, 0);

    // Review model: each Guru check that comes due today passes, or with
    // "20% wrong" fails with p = 0.2 and moves the item 2 days later.
    for (const [itemId, due] of guruDay) {
      if (due !== day) continue;
      if (wrong && rng() < 0.2) guruDay.set(itemId, day + GURU_AFTER_DAYS);
    }
    for (const [itemId, due] of guruDay) {
      userDb.runSync(
        'UPDATE srs_states SET srs_stage_label = ? WHERE item_id = ?',
        day >= due ? 'guru' : 'apprentice',
        Number(itemId),
      );
    }

    const pace = summarizeGrammarStarts(listGrammarStarts(userDb, grammarIds), morning);
    const grammarReady =
      countStartedOrKnownItems(userDb, vocabIds) >= 10 &&
      grammarIds.some((id) => !guruDay.has(id));
    if (grammarReady && pace.recentApprentice >= grammarPileLimit(preset.daily)) {
      result.brakeDays++;
    }

    const counts = zero();
    for (let lesson = 0; lesson < 100; lesson++) {
      const now = new Date(morning.getTime() + lesson * 60_000);
      const plan = buildLessonPlan(curriculumDb, userDb, { now });
      if (plan.items.length === 0) break;

      const lessonCounts = zero();
      userDb.withTransactionSync(() => {
        for (const item of plan.items) {
          userDb.runSync(
            `INSERT INTO item_study_status (item_id, status, updated_at) VALUES (?, 'in_progress', ?)
             ON CONFLICT(item_id) DO UPDATE SET status = excluded.status, updated_at = excluded.updated_at`,
            Number(item.id),
            now.toISOString(),
          );
          const upserted = upsertSrsState(userDb, {
            ...createInitialSrsState(item.id, now),
            dueDate: FAR_DUE,
            srsStageLabel: 'apprentice',
          });
          if (!upserted.ok) throw new Error(upserted.error.message);
          guruDay.set(item.id, day + GURU_AFTER_DAYS);
          lessonCounts[item.itemType]++;
          counts[item.itemType]++;
        }
        userDb.runSync(
          `INSERT INTO daily_lesson_log (date, items_started) VALUES (?, ?)
           ON CONFLICT(date) DO UPDATE SET items_started = items_started + excluded.items_started`,
          todayKey(now),
          plan.items.length,
        );
      });
      result.lessons.push({
        day: day + 1,
        key: TYPES.map((type) => lessonCounts[type]).join('/'),
      });
    }
    result.days.push(counts);
  }
  return result;
}

function share(days: Counts[], type: keyof Counts): number {
  const total = days.reduce((sum, d) => sum + TYPES.reduce((s, t) => s + d[t], 0), 0);
  return total === 0 ? 0 : days.reduce((sum, d) => sum + d[type], 0) / total;
}

function check(run: RunResult): string[] {
  const failures: string[] = [];
  const { days, preset } = run;
  const firstDay = (type: keyof Counts) => days.findIndex((d) => d[type] > 0) + 1 || Infinity;
  const cap = grammarDailyCap(preset.daily);

  days.forEach((d, i) => {
    if (d.grammar > cap) failures.push(`day ${i + 1}: ${d.grammar} grammar > cap ${cap}`);
  });

  if (run.wrong) {
    if (run.brakeDays > 3) failures.push(`grammar brake held ${run.brakeDays} of ${DAYS} days (> 3)`);
    return failures;
  }

  for (const i of [0, 1]) {
    const d = days[i];
    if (d.kanji + d.vocabulary + d.grammar > 0) failures.push(`day ${i + 1} is not radicals only`);
  }
  if (firstDay('kanji') > 3) failures.push(`first kanji on day ${firstDay('kanji')} (> 3)`);
  if (firstDay('vocabulary') > 4) failures.push(`first word on day ${firstDay('vocabulary')} (> 4)`);
  if (firstDay('grammar') > 7) failures.push(`first grammar on day ${firstDay('grammar')} (> 7)`);

  const later = run.lessons.filter((lesson) => lesson.day > 4);
  let pairs = 0;
  let differ = 0;
  for (let i = 1; i < later.length; i++) {
    pairs++;
    if (later[i].key !== later[i - 1].key) differ++;
  }
  if (pairs > 0 && differ / pairs < 0.8) {
    failures.push(`only ${differ}/${pairs} consecutive lessons differ after day 4 (< 80%)`);
  }

  const week1 = days.slice(0, 7);
  const week4 = days.slice(21, 28);
  if (!(share(week1, 'radical') > share(week4, 'radical'))) {
    failures.push('radical share did not fall from week 1 to week 4');
  }
  if (!(share(week1, 'vocabulary') < share(week4, 'vocabulary'))) {
    failures.push('vocabulary share did not rise from week 1 to week 4');
  }
  return failures;
}

function printTable(run: RunResult): void {
  const label = `${run.preset.name} (${run.preset.daily}/day, ${run.preset.perLesson}/lesson), ${
    run.wrong ? '20% wrong' : 'all correct'
  }`;
  console.log(`\n${label}`);
  console.log('Day |  R |  K |  V | G');
  run.days.forEach((d, i) => {
    const cell = (n: number) => String(n).padStart(2);
    console.log(
      `${String(i + 1).padStart(3)} | ${cell(d.radical)} | ${cell(d.kanji)} | ${cell(d.vocabulary)} | ${d.grammar}`,
    );
  });
  const sample = run.lessons.filter((lesson) => lesson.day >= 5 && lesson.day <= 9);
  console.log(`Lessons days 5–9 (R/K/V/G): ${sample.map((lesson) => lesson.key).join('  ')}`);
  if (run.wrong) console.log(`Grammar brake days: ${run.brakeDays}/${DAYS}`);
}

const LADDER_LEVELS = 10;
const LADDER_MAX_DAYS = 400;
const LADDER_TARGET_MEAN_DAYS = 14;

type LadderRow = { level: number; days: number; completedOnDay: number; testPassedOnOpen: boolean };

/**
 * One perfect learner on the `relaxed` preset: lessons every morning, every due
 * review graded Good by the real scheduler on its due day, and the level test
 * (passages, every answer correct) taken the day it opens.
 */
function simulateLadder(curriculumDb: SQLiteDatabase): LadderRow[] {
  const userDb = asExpo(new Database(':memory:'));
  const migrated = runMigrations(userDb, migrations);
  if (!migrated.ok) throw new Error(`migrations failed: ${migrated.error.message}`);
  const preset = PRESETS[1];
  setSessionIntensity(userDb, preset.name);
  setLessonItemCount(userDb, preset.perLesson);

  const rows: LadderRow[] = [];
  const completedOn = new Map<number, number>();
  const notePassed = (day: number) => {
    for (const level of getCompletedLevels(userDb)) {
      if (!completedOn.has(level)) completedOn.set(level, day);
    }
  };
  const testsTaken = new Set<number>();

  for (let day = 1; day <= LADDER_MAX_DAYS && completedOn.size < LADDER_LEVELS; day++) {
    const morning = new Date(2026, 10, 1 + day, 9, 0);
    const dayEnd = new Date(2026, 10, 1 + day, 23, 59, 59);

    // Reviews: everything due by the end of today is done today, at its due time
    // (or the morning, if it fell due overnight), until nothing is left due.
    for (let pass = 0; pass < 1000; pass++) {
      const due = getDueSrsStates(userDb, dayEnd, 100_000);
      if (due.length === 0) break;
      for (const state of due) {
        const at = new Date(Math.max(new Date(state.dueDate).getTime(), morning.getTime()));
        const graded = upsertSrsState(userDb, gradeItem(state, 3, at));
        if (!graded.ok) throw new Error(graded.error.message);
      }
    }
    const afterReviews = refreshLevelProgress(curriculumDb, userDb);
    if (!afterReviews.ok) throw new Error(afterReviews.error.message);
    notePassed(day);

    // Lessons.
    for (let lesson = 0; lesson < 100; lesson++) {
      const now = new Date(morning.getTime() + lesson * 60_000);
      const plan = buildLessonPlan(curriculumDb, userDb, { now });
      if (plan.items.length === 0) break;
      userDb.withTransactionSync(() => {
        for (const item of plan.items) {
          userDb.runSync(
            `INSERT INTO item_study_status (item_id, status, updated_at) VALUES (?, 'in_progress', ?)
             ON CONFLICT(item_id) DO UPDATE SET status = excluded.status, updated_at = excluded.updated_at`,
            Number(item.id),
            now.toISOString(),
          );
          const upserted = upsertSrsState(userDb, createInitialSrsState(item.id, now));
          if (!upserted.ok) throw new Error(upserted.error.message);
        }
        userDb.runSync(
          `INSERT INTO daily_lesson_log (date, items_started) VALUES (?, ?)
           ON CONFLICT(date) DO UPDATE SET items_started = items_started + excluded.items_started`,
          todayKey(now),
          plan.items.length,
        );
      });
    }

    // Level tests: any level whose test is takeable today is passed today.
    for (let level = 2; level <= 20; level++) {
      if (getCompletedLevels(userDb).includes(level) || testsTaken.has(level)) continue;
      const progress = getLevelTestProgress(curriculumDb, userDb, level);
      if (!progress.ok) throw new Error(progress.error.message);
      const takeable = progress.value.passages.filter((passage) => passage.canTake);
      if (takeable.length < progress.value.needed) continue;
      testsTaken.add(level);
      for (const passage of takeable.slice(0, progress.value.needed)) {
        for (const question of getPassageQuestions(curriculumDb, passage.passageId)) {
          recordTestAnswer(userDb, passage.passageId, question.id, 'correct', true);
        }
      }
    }
    const afterTests = refreshLevelProgress(curriculumDb, userDb);
    if (!afterTests.ok) throw new Error(afterTests.error.message);
    notePassed(day);
  }

  let previous = 0;
  for (let level = 1; level <= LADDER_LEVELS; level++) {
    const day = completedOn.get(level);
    if (day === undefined) break;
    rows.push({ level, days: day - previous, completedOnDay: day, testPassedOnOpen: testsTaken.has(level) });
    previous = day;
  }
  return rows;
}

function mainLadder(): void {
  const curriculumDb = asExpo(new Database(CURRICULUM_PATH, { readonly: true, fileMustExist: true }));
  const rows = simulateLadder(curriculumDb);
  console.log('\nLadder: perfect learner, relaxed preset, real FSRS scheduler');
  console.log('Level | Days | Done on day | Level test');
  for (const row of rows) {
    const test = row.level < 2 ? 'none' : row.testPassedOnOpen ? 'passed on open day' : 'not needed';
    console.log(
      `${String(row.level).padStart(5)} | ${String(row.days).padStart(4)} | ${String(row.completedOnDay).padStart(11)} | ${test}`,
    );
  }
  if (rows.length < LADDER_LEVELS) {
    console.log(`\nOnly ${rows.length} of ${LADDER_LEVELS} levels completed in ${LADDER_MAX_DAYS} days.`);
    process.exit(1);
  }
  const mean = rows.reduce((sum, row) => sum + row.days, 0) / rows.length;
  console.log(`\nMean days per level (1–${LADDER_LEVELS}): ${mean.toFixed(2)}`);
  console.log(
    mean > LADDER_TARGET_MEAN_DAYS
      ? `STOP: mean is above ${LADDER_TARGET_MEAN_DAYS} days; report to the operator (spec §9).`
      : `Within the ${LADDER_TARGET_MEAN_DAYS}-day limit.`,
  );
}

function main(): void {
  if (process.argv.includes('--ladder')) {
    mainLadder();
    return;
  }
  const curriculumDb = asExpo(new Database(CURRICULUM_PATH, { readonly: true, fileMustExist: true }));
  let failed = false;
  for (const wrong of [false, true]) {
    for (const preset of PRESETS) {
      const run = simulate(curriculumDb, preset, wrong);
      printTable(run);
      const failures = check(run);
      for (const failure of failures) console.log(`  FAIL: ${failure}`);
      if (failures.length === 0) console.log('  PASS');
      failed ||= failures.length > 0;
    }
  }
  process.exit(failed ? 1 : 0);
}

main();

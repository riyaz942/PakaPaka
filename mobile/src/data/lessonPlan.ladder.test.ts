import { readFileSync, statSync } from 'node:fs';
import path from 'node:path';

import { buildLessonPlan } from '@/data/lessonPlan';
import { setActiveLevel } from '@/data/user/preferencesRepository';
import {
  openTestCurriculumDb,
  openTestUserDb,
  type TestDb,
} from '@/test-support/sqliteTestDb';

/**
 * Real ladder data: the compiled `curriculum.db` (`npm run compile-curriculum` at the repo
 * root), not a fixture. A simulated learner starts every lesson offered on levels 1–5. An item
 * reaches Guru only when the simulation asks for it: when no lesson is offered, every started
 * item moves to Guru. A kanji must never be offered while one of its radicals is below Guru,
 * and a word never while one of its kanji is below Guru.
 */
const CURRICULUM_DB = path.join(__dirname, '../../assets/curriculum-seed/curriculum.db');
const LAST_LEVEL = 5;
const LESSON_SIZE = 20;
const DAY_MS = 24 * 60 * 60 * 1000;

type ItemRow = { id: number; item_type: string; level: number; primary_form: string };
type EdgeRow = { child: number; parent: number };

function parentsByChild(curriculumDb: TestDb, childType: string, parentType: string) {
  const rows = curriculumDb.getAllSync<EdgeRow>(
    `SELECT r.child_item_id AS child, r.parent_item_id AS parent
     FROM item_relationships r
     JOIN items c ON c.id = r.child_item_id
     JOIN items p ON p.id = r.parent_item_id
     WHERE c.item_type = ? AND p.item_type = ? AND r.relationship_type IN ('requires', 'builds_on')`,
    childType,
    parentType,
  );
  const result = new Map<string, string[]>();
  for (const row of rows) {
    const list = result.get(String(row.child)) ?? [];
    list.push(String(row.parent));
    result.set(String(row.child), list);
  }
  return result;
}

function startItem(userDb: TestDb, itemId: string, now: Date): void {
  const iso = now.toISOString();
  userDb.runSync(
    `INSERT INTO item_study_status (item_id, status, updated_at) VALUES (?, 'in_progress', ?)`,
    Number(itemId),
    iso,
  );
  userDb.runSync(
    `INSERT INTO srs_states (item_id, stability, difficulty, due_date, fsrs_state, reps, lapses,
       is_burned, srs_stage_label, updated_at)
     VALUES (?, 1, 5, '2099-01-01T00:00:00.000Z', 'learning', 0, 0, 0, 'apprentice', ?)`,
    Number(itemId),
    iso,
  );
}

/** Moves every started item below Guru to Guru. Returns how many moved. */
function promoteAllToGuru(userDb: TestDb): number {
  return userDb.runSync(
    `UPDATE srs_states SET srs_stage_label = 'guru' WHERE srs_stage_label = 'apprentice'`,
  ).changes;
}

function guruIds(userDb: TestDb): Set<string> {
  return new Set(
    userDb
      .getAllSync<{ item_id: number }>(
        `SELECT item_id FROM srs_states WHERE srs_stage_label IN ('guru', 'master', 'enlightened', 'burned')`,
      )
      .map((row) => String(row.item_id)),
  );
}

describe('buildLessonPlan on the real ladder (compiled curriculum.db)', () => {
  let curriculumDb: TestDb;
  let userDb: TestDb;

  beforeAll(async () => {
    // Fail loudly on a missing file or a Git LFS pointer instead of passing on no data.
    expect(statSync(CURRICULUM_DB).size).toBeGreaterThan(1_000_000);
    curriculumDb = await openTestCurriculumDb(new Uint8Array(readFileSync(CURRICULUM_DB)));
    userDb = await openTestUserDb();
  });

  it(`never offers a kanji before its radicals, or a word before its kanji, on levels 1–${LAST_LEVEL}`, () => {
    const items = new Map(
      curriculumDb
        .getAllSync<ItemRow>('SELECT id, item_type, level, primary_form FROM items')
        .map((row) => [String(row.id), row]),
    );
    const radicalsOfKanji = parentsByChild(curriculumDb, 'kanji', 'radical');
    const kanjiOfWord = parentsByChild(curriculumDb, 'vocabulary', 'kanji');
    const label = (id: string) => {
      const row = items.get(id)!;
      return `${row.item_type} ${row.primary_form} (id ${id}, level ${row.level})`;
    };

    const faults: string[] = [];
    const started = new Set<string>();
    let now = new Date(2026, 0, 5, 9);

    for (let level = 1; level <= LAST_LEVEL; level++) {
      setActiveLevel(userDb, level);

      for (let round = 0; ; round++) {
        if (round > 2000) throw new Error(`level ${level}: the simulation did not settle`);
        const plan = buildLessonPlan(curriculumDb, userDb, {
          ignoreAllowance: true,
          sizeOverride: LESSON_SIZE,
          now,
        });
        if (plan.items.length === 0) {
          if (promoteAllToGuru(userDb) === 0) break;
          continue;
        }

        const guru = guruIds(userDb);
        for (const candidate of plan.items) {
          const row = items.get(candidate.id)!;
          if (row.level > level) {
            faults.push(`level ${level}: offered ${label(candidate.id)} above the active level`);
          }
          const parents =
            row.item_type === 'kanji'
              ? (radicalsOfKanji.get(candidate.id) ?? [])
              : row.item_type === 'vocabulary'
                ? (kanjiOfWord.get(candidate.id) ?? [])
                : [];
          for (const parent of parents.filter((id) => !guru.has(id))) {
            faults.push(
              `level ${level}: offered ${label(candidate.id)} while ${label(parent)} is below Guru`,
            );
          }
          startItem(userDb, candidate.id, now);
          started.add(candidate.id);
        }
        now = new Date(now.getTime() + DAY_MS);
      }

      // Without this the check above could pass on a plan that never offers anything.
      for (const [id, row] of items) {
        if (row.level <= level && row.item_type !== 'grammar' && !started.has(id)) {
          faults.push(`level ${level}: ${label(id)} was never offered`);
        }
      }
    }

    expect(faults).toEqual([]);
  });
});

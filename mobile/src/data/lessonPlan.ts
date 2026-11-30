import type { SQLiteDatabase } from 'expo-sqlite';

import type { ContentParentItem, ContentStudyStatus } from '@/core/content/content.types';
import { isGrammarSlotOpen, summarizeGrammarStarts } from '@/core/lesson/grammarPace';
import { computeDailyAllowance, type DailyAllowance } from '@/core/lesson/lessonAllowance';
import {
  hasStartableItems,
  isReadyToLearn,
  planLesson,
  type LessonCandidate,
  type LessonLearnerContext,
  type LessonPlanInput,
} from '@/core/lesson/lessonPlanner';
import { dropPassedReadOnce } from '@/core/lesson/readOnce';
import { lessonWeight } from '@/core/lesson/lessonWeight';
import { levelNeedsTest } from '@/core/level/levelState';
import type { SRSStageLabel } from '@/core/srs/srs.types';
import {
  getOptInPoolForItems,
  getRadicalComponentsForItems,
  getRequiredParentsForItems,
  getVocabularyWeightFacts,
  listItemIdsByType,
  listItemsByLevelAndType,
  listLessonCandidatePool,
  listReadOnceGrammarIds,
  type CurriculumListItem,
} from '@/data/curriculum/itemRepository';
import { getLevelGateProgress } from '@/data/level/levelGate';
import { todayKey } from '@/data/user/cognitiveLoadRepository';
import { listStudyStatusesForItems } from '@/data/user/itemStudyStatusRepository';
import {
  countStartedOrKnownItems,
  listGrammarStarts,
} from '@/data/user/lessonLearnerRepository';
import { listLessonOptInIds } from '@/data/user/lessonOptInRepository';
import { getLessonItemsStartedOn } from '@/data/user/lessonProgressRepository';
import {
  getActiveLevel,
  getCompletedLevels,
  getDailyLessonItems,
  getLessonItemCount,
} from '@/data/user/preferencesRepository';
import { getDueSrsStates, getSrsStatesForItems } from '@/data/user/srsStateRepository';
import { isVacationActive } from '@/data/user/vacationRepository';
import { createSeededRng } from '@/utils/seededRng';

export type LessonPlan = {
  items: LessonCandidate[];
  /** The active level: lessons come from every item at this level or below (spec §7.4). */
  level: number | null;
  size: number;
  /** Today's lesson allowance (advisory daily cap on new items), capped at what is startable. */
  allowance: DailyAllowance;
  /**
   * True when new items exist but the daily allowance blocks them — distinct
   * from items being empty because nothing new is available.
   */
  capReached: boolean;
  /** Startable radicals/kanji/words exist but none is ready (waiting on Guru). */
  waiting: boolean;
  /** Nothing in the pool can be started and the active level is not complete. */
  gateBlocked: boolean;
  /** Why the gate blocks: kanji below the gate, or (levels 2–20) the level test. */
  gateReason: 'kanji' | 'test' | null;
};

export type BuildLessonPlanOptions = {
  /** Bypass the daily allowance ("Learn anyway"). The cap is advisory, not a hard block. */
  ignoreAllowance?: boolean;
  now?: Date;
  /** Plan this many items instead of the Settings lesson size. */
  sizeOverride?: number;
};

const EMPTY_ALLOWANCE: DailyAllowance = { total: 0, remaining: 0 };

export const EMPTY_LESSON_PLAN: LessonPlan = {
  items: [],
  level: null,
  size: 0,
  allowance: EMPTY_ALLOWANCE,
  capReached: false,
  waiting: false,
  gateBlocked: false,
  gateReason: null,
};

type PoolEntry = { item: CurriculumListItem; optedIn: boolean; lowerLevelPart: boolean };

function isUnstarted(
  itemId: string,
  statuses: Map<string, ContentStudyStatus>,
  startedIds: Set<string>,
): boolean {
  const status = statuses.get(itemId);
  return status !== 'known' && status !== 'in_progress' && !startedIds.has(itemId);
}

/** Item ids among `itemIds` with no SRS row and no in_progress / known status. */
function unstartedIds(userDb: SQLiteDatabase, itemIds: string[]): string[] {
  const statuses = listStudyStatusesForItems(userDb, itemIds);
  const startedIds = new Set(getSrsStatesForItems(userDb, itemIds).keys());
  return itemIds.filter((id) => isUnstarted(id, statuses, startedIds));
}

/**
 * D3: radicals and kanji below the active level that an active-level kanji or
 * word needs and the learner has not started or marked known — with the
 * radicals those kanji need in turn. They are already in the pool (every level
 * ≤ the active level); the flag puts them first.
 */
function lowerLevelPartIds(
  curriculumDb: SQLiteDatabase,
  userDb: SQLiteDatabase,
  activeLevel: number,
): Set<string> {
  const levelKanji = listItemsByLevelAndType(curriculumDb, activeLevel, 'kanji').map(
    (item) => item.id,
  );
  const levelWords = listItemsByLevelAndType(curriculumDb, activeLevel, 'vocabulary').map(
    (item) => item.id,
  );
  const atLevel = new Set([
    ...listItemsByLevelAndType(curriculumDb, activeLevel, 'radical').map((item) => item.id),
    ...levelKanji,
    ...levelWords,
  ]);
  const outside = (parents: Map<string, ContentParentItem[]>) => [
    ...new Set(
      [...parents.values()]
        .flat()
        .map((parent) => parent.id)
        .filter((id) => !atLevel.has(id)),
    ),
  ];

  const kanjiParts = unstartedIds(
    userDb,
    outside(getRequiredParentsForItems(curriculumDb, levelWords)),
  );
  const radicalParts = unstartedIds(userDb, [
    ...new Set([
      ...outside(getRadicalComponentsForItems(curriculumDb, levelKanji)),
      ...outside(getRadicalComponentsForItems(curriculumDb, kanjiParts)),
    ]),
  ]);
  return new Set([...radicalParts, ...kanjiParts]);
}

function buildInput(
  curriculumDb: SQLiteDatabase,
  userDb: SQLiteDatabase,
  activeLevel: number,
  optInIds: string[],
  learner: LessonLearnerContext,
  size: number,
  readOnceIds: ReadonlySet<string>,
): LessonPlanInput {
  const levelPool = listLessonCandidatePool(curriculumDb, activeLevel);
  // Grammar comes from the same pool, paced by the grammar pace rules. A read-once
  // card the learner has moved past is hidden.
  const allGrammar = levelPool.filter((item) => item.itemType === 'grammar');
  const unstartedGrammar = new Set(unstartedIds(userDb, allGrammar.map((item) => item.id)));
  const grammar = dropPassedReadOnce(
    allGrammar,
    readOnceIds,
    new Set(allGrammar.map((item) => item.id).filter((id) => !unstartedGrammar.has(id))),
  );
  const parts = lowerLevelPartIds(curriculumDb, userDb, activeLevel);

  const pool: PoolEntry[] = [
    ...levelPool
      .filter((item) => item.itemType !== 'grammar')
      .map((item) => ({ item, optedIn: false, lowerLevelPart: parts.has(item.id) })),
    // The items this learner asked for ahead of their level, and everything
    // those are built from. They keep their own level in Browse and detail;
    // only the lesson sequence moves.
    ...getOptInPoolForItems(curriculumDb, optInIds).map((item) => ({
      item,
      optedIn: true,
      lowerLevelPart: false,
    })),
    ...grammar.map((item) => ({ item, optedIn: false, lowerLevelPart: false })),
  ];

  // Deduplicated by id, first wins: an opt-in the learner has since caught up
  // to is already in the level pool.
  const seen = new Set<string>();
  const entries = pool.filter(({ item }) => {
    if (seen.has(item.id)) return false;
    seen.add(item.id);
    return true;
  });
  const candidateIds = entries.map(({ item }) => item.id);

  const parentsByItemId = getRequiredParentsForItems(curriculumDb, candidateIds);
  const radicalComponents = getRadicalComponentsForItems(
    curriculumDb,
    entries.filter(({ item }) => item.itemType === 'kanji').map(({ item }) => item.id),
  );
  const vocabFacts = getVocabularyWeightFacts(
    curriculumDb,
    entries.filter(({ item }) => item.itemType === 'vocabulary').map(({ item }) => item.id),
  );

  const candidates: LessonCandidate[] = entries.map(({ item, optedIn, lowerLevelPart }) => {
    const components = radicalComponents.get(item.id) ?? [];
    const facts = vocabFacts.get(item.id);
    const gateParents =
      item.itemType === 'kanji'
        ? components
        : item.itemType === 'vocabulary'
          ? (parentsByItemId.get(item.id) ?? []).filter((parent) => parent.itemType === 'kanji')
          : [];
    return {
      id: item.id,
      itemType: item.itemType,
      primaryForm: item.primaryForm,
      meaning: item.meaning,
      sortOrder: item.sortOrder,
      optedIn,
      lowerLevelPart,
      ...(readOnceIds.has(item.id) ? { readOnce: true } : {}),
      weight: lessonWeight({
        itemType: item.itemType,
        radicalComponentCount: components.length,
        readingComposition: facts?.readingComposition,
        wordType: facts?.wordType,
      }),
      gateParentIds: gateParents.map((parent) => parent.id),
    };
  });

  const parentIds = [
    ...new Set([
      ...[...parentsByItemId.values()].flat().map((parent) => parent.id),
      ...candidates.flatMap((candidate) => candidate.gateParentIds),
    ]),
  ];
  const parentStages = new Map<string, SRSStageLabel>();
  for (const [id, state] of getSrsStatesForItems(userDb, parentIds)) {
    parentStages.set(id, state.srsStageLabel);
  }

  return {
    candidates,
    studyStatuses: listStudyStatusesForItems(userDb, candidateIds),
    startedItemIds: new Set(getSrsStatesForItems(userDb, candidateIds).keys()),
    parentsByItemId,
    parentStatuses: listStudyStatusesForItems(userDb, parentIds),
    parentStages,
    learner,
    size,
    rng: Math.random,
  };
}

/** Unstarted items a lesson could give now: ready radicals/kanji/words, plus one grammar when its pace allows. */
function countStartable(input: LessonPlanInput): number {
  const ready = input.candidates.filter(
    (candidate) =>
      isUnstarted(candidate.id, input.studyStatuses, input.startedItemIds) &&
      isReadyToLearn(candidate, input),
  );
  const grammarOpen =
    ready.some((candidate) => candidate.itemType === 'grammar') &&
    isGrammarSlotOpen(input.learner.grammarPace, input.learner.dailyLessonItems);
  return ready.filter((candidate) => candidate.itemType !== 'grammar').length + (grammarOpen ? 1 : 0);
}

/** Kanji below the gate, or — kanji gate passed on a level 2–20 — the level test. */
function gateReasonFor(
  curriculumDb: SQLiteDatabase,
  userDb: SQLiteDatabase,
  level: number,
): 'kanji' | 'test' | null {
  const gate = getLevelGateProgress(curriculumDb, userDb, level);
  if (!gate.ok || gate.value.needed > 0) return 'kanji';
  return levelNeedsTest(level) ? 'test' : null;
}

/**
 * Today's lesson from the active level, lesson size and readiness gates (spec
 * 2026-10-24-lesson-mix §5, level ladder §7.4). The pool is every item at the
 * active level or below; nothing above it opens except opt-ins. When nothing in
 * the pool can be started and the level is not complete, the gate blocks. The
 * batch is clamped to the remaining daily allowance, which counts only what is
 * startable today.
 */
export function buildLessonPlan(
  curriculumDb: SQLiteDatabase,
  userDb: SQLiteDatabase,
  options: BuildLessonPlanOptions = {},
): LessonPlan {
  const { ignoreAllowance = false, now = new Date(), sizeOverride } = options;

  // Vacation mode pauses lessons as well as reviews. Home hides the entry
  // point; this covers deep links straight into /lesson.
  if (isVacationActive(userDb)) {
    return EMPTY_LESSON_PLAN;
  }

  const level = getActiveLevel(userDb) ?? 1;
  const size = sizeOverride ?? getLessonItemCount(userDb);
  const dailyLessonItems = getDailyLessonItems(userDb);
  const itemsStartedToday = getLessonItemsStartedOn(userDb, todayKey(now));

  const learner: LessonLearnerContext = {
    kanjiStartedOrKnown: countStartedOrKnownItems(userDb, listItemIdsByType(curriculumDb, 'kanji')),
    vocabStartedOrKnown: countStartedOrKnownItems(userDb, listItemIdsByType(curriculumDb, 'vocabulary')),
    grammarPace: summarizeGrammarStarts(
      listGrammarStarts(userDb, listItemIdsByType(curriculumDb, 'grammar')),
      now,
    ),
    dailyLessonItems,
  };

  const input = buildInput(
    curriculumDb,
    userDb,
    level,
    listLessonOptInIds(userDb),
    learner,
    size,
    listReadOnceGrammarIds(curriculumDb),
  );

  const allowance = computeDailyAllowance({
    dailyLessonItems,
    itemsPerLesson: size,
    itemsStartedToday,
    reviewsDueCount: getDueSrsStates(userDb, now).length,
    startableCount: countStartable(input),
  });
  const effectiveSize = ignoreAllowance ? size : Math.min(size, allowance.remaining);

  // A fresh rng per call, seeded by the local day and today's progress, so a
  // re-mount and the clamped re-plan return the same lesson (D14).
  const plan = (lessonSize: number) =>
    planLesson({
      ...input,
      size: lessonSize,
      rng: createSeededRng(`${todayKey(now)}:${itemsStartedToday}`),
    });

  // Plan with the full batch size to learn whether new items exist at all,
  // then re-plan at the clamped size so the type mix stays correct.
  const full = plan(size);
  const items = effectiveSize < size ? (effectiveSize > 0 ? plan(effectiveSize) : []) : full;
  const capReached = full.length > 0 && effectiveSize < Math.min(size, full.length);
  const startable = hasStartableItems(input);
  const waiting = startable && !full.some((item) => item.itemType !== 'grammar');

  const gateReason =
    full.length === 0 && !startable && !getCompletedLevels(userDb).includes(level)
      ? gateReasonFor(curriculumDb, userDb, level)
      : null;

  return {
    items,
    level,
    size,
    allowance,
    capReached,
    waiting,
    gateBlocked: gateReason !== null,
    gateReason,
  };
}

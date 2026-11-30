import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from 'react';

import { MAX_PREFETCH } from '@/config/constants';
import { normalizeMeaning } from '@/core/answer/meaningEvaluator';
import { normalizeKana } from '@/core/answer/readingEvaluator';
import { normalizeBuildText } from '@/core/grammar/buildEvaluator';
import { computeLoadPercent } from '@/core/cognitive-load/loadTracker';
import { computeBoosts } from '@/core/srs/boostEngine';
import { gradeItem } from '@/core/srs/fsrsScheduler';
import { combinePairGrades } from '@/core/srs/pairGrading';
import type {
  ReviewGrade,
  ReviewItem,
  SRSStageLabel,
  SRSState,
  StageTransition,
} from '@/core/srs/srs.types';
import type { ItemType } from '@/data/curriculum/itemRepository';
import { useDatabase } from '@/data/hooks/useDatabase';
import { useReviewQueue } from '@/data/hooks/useReviewQueue';
import { refreshLevelProgress } from '@/data/level/levelGate';
import { addDailyLoad, getDailyLoad, todayKey } from '@/data/user/cognitiveLoadRepository';
import { resolveDailyGoalTarget } from '@/data/user/goalRingRepository';
import { addGrammarAnswer, setGrammarSentenceHistory } from '@/data/user/grammarAnswerRepository';
import { applyBoosts, clearBoosts } from '@/data/user/relatedItemBoostRepository';
import { recordReviewAndUpdateStreak } from '@/data/user/streakRepository';
import { recordOutcome } from '@/data/user/weaknessRepository';
import { upsertSrsState } from '@/data/user/srsStateRepository';
import { addSynonym } from '@/data/user/userSynonymRepository';
import type { AppError } from '@/types/result.types';

/** An item this session pushed back down the stage ladder. */
export type SlippedItem = {
  itemId: string;
  primaryForm: string;
  from: SRSStageLabel;
  to: SRSStageLabel;
};

type SessionSummary = {
  domainCounts: Record<ItemType, number>;
  itemsReviewed: number;
  correctCount: number;
  durationMs: number;
  sessionEndAt: number;
  /** Today's goal ring percent after this session — unclamped, so overshoot reads >100. */
  goalPercent: number;
  /** The share of today's goal this session alone added. */
  goalDeltaPercent: number;
  /** Items that dropped a stage here, newest last. Display only. */
  slipped: SlippedItem[];
};

/** Ladder order, for spotting a demotion. Ranking only — never scheduling. */
const STAGE_RANK: Record<SRSStageLabel, number> = {
  apprentice: 0,
  guru: 1,
  master: 2,
  enlightened: 3,
  burned: 4,
};

type ReviewSessionState = {
  currentItem: ReviewItem | null;
  prefetchBuffer: ReviewItem[];
  /** Count of cards retired (answered correctly at least once). Never decreases. */
  currentIndex: number;
  totalItems: number;
  /** Position in the working queue (including retries). Increments on every grade — key card resets on this. */
  cursor: number;
  isLoading: boolean;
  isComplete: boolean;
  error: AppError | null;
  cognitiveLoadPercent: number;
  cognitiveLoadComplete: boolean;
  sessionSummary: SessionSummary;
  snapshotSessionDuration: () => void;
  refetch: () => void;
  gradeCurrentItem: (grade: ReviewGrade) => void;
  /**
   * Stage movement the given grade would produce for the current card, or null
   * when the stage wouldn't change or the card is a retry (retries write nothing).
   */
  peekStageTransition: (grade: ReviewGrade) => StageTransition | null;
  /**
   * Record a typo outcome for the current item without advancing (non-terminal).
   * Called from the typo branch in review/index.tsx which never calls gradeCurrentItem.
   */
  recordTypoForCurrentItem: () => void;
  /**
   * Persist a user-added accepted answer for the current item, and patch it
   * into this session's in-memory copy so a same-session retry of this item
   * accepts it too — never retroactively changes the outcome already recorded
   * for this attempt. Returns 'collision' (without saving) when the answer is
   * already accepted by a different item in this queue, unless `force` is set.
   */
  addSynonymForCurrentItem: (
    answerText: string,
    options?: { force?: boolean },
  ) => AddSynonymOutcome;
  /**
   * "My answer is correct too" on a grammar Build card (D4): save the answer
   * for this sentence and patch it into the card so a same-session retry
   * accepts it. The screen regrades the card itself.
   */
  addGrammarAnswerForCurrentItem: (answerText: string) => AddGrammarAnswerOutcome;
};

export type AddSynonymOutcome =
  | { status: 'added' }
  | { status: 'collision'; collidesWith: string }
  | { status: 'error' };

export type AddGrammarAnswerOutcome = { status: 'added' } | { status: 'error' };

/** A card in the session working queue. Retries are pedagogical re-asks: they write nothing. */
type QueueEntry = { item: ReviewItem; isRetry: boolean };

const ReviewSessionContext = createContext<ReviewSessionState | null>(null);

export function useReviewSession(): ReviewSessionState {
  const ctx = useContext(ReviewSessionContext);
  if (!ctx) {
    throw new Error('useReviewSession must be used inside ReviewSessionProvider');
  }
  return ctx;
}

type Props = {
  children: React.ReactNode;
};

export function ReviewSessionProvider({ children }: Props) {
  const { curriculumDb, userDb } = useDatabase();
  const { queue, isLoading, error, refetch } = useReviewQueue();
  const [cursor, setCursor] = useState(0);
  // Incorrect cards re-asked later in the session. Always appended at the tail
  // of the working queue so the maximum number of other items intervene before
  // the re-ask (WaniKani-style: don't let the user pattern-match off the reveal).
  const [retryItems, setRetryItems] = useState<ReviewItem[]>([]);
  // Cards answered correctly at least once — drives header progress. Card-
  // scoped, not item-scoped, so a two-card kanji advances the header per card.
  const [retiredCount, setRetiredCount] = useState(0);
  const [baseLoad, setBaseLoad] = useState(0);
  const [sessionLoad, setSessionLoad] = useState(0);
  const thresholdRef = useRef(30);
  const loadInitialized = useRef(false);
  const isGrading = useRef(false);
  // Blocks a second gradeCurrentItem for the same working-queue entry before
  // React re-renders on cursor advance (e.g. double-tap Continue on incorrect).
  // Cleared when cursor moves; isGrading alone is insufficient on the incomplete
  // two-card path because that path never opens applyItemGrade's async latch.
  const gradedEntryKeyRef = useRef<string | null>(null);
  const pendingWrites = useRef<SRSState[]>([]);
  const sessionStartRef = useRef<number | null>(null);
  const durationSnapshotRef = useRef<number | null>(null);
  const sessionEndAtRef = useRef<number | null>(null);
  const domainCountsRef = useRef<Record<ItemType, number>>({
    radical: 0,
    kanji: 0,
    vocabulary: 0,
    grammar: 0,
  });
  // Additive counter for shadow-mode retention rate (Epic 8). Never read by the
  // review queue builder, FSRS scheduler, or gradeCurrentItem's scheduling logic.
  const correctCountRef = useRef(0);
  // Stage demotions caused by this session, for the summary's "slipped again"
  // line. Read off the FSRS write that already happened — display only.
  const slippedRef = useRef<SlippedItem[]>([]);
  // Streak credit is earned by the first graded item of a session (any review
  // activity that day counts), not by finishing the whole queue.
  const streakRecordedRef = useRef(false);
  // First-attempt terminal grades per two-card item (kanji, vocabulary, grammar),
  // keyed by the card's promptType, held until both cards are terminal — then a single worst-of-both FSRS
  // write fires (FR83). In-memory only; abandoning the session mid-pair writes
  // nothing, exactly like abandoning before a single card's first attempt.
  const pairGradesRef = useRef<Map<string, Partial<Record<ReviewItem['promptType'], ReviewGrade>>>>(
    new Map(),
  );

  useEffect(() => {
    setCursor(0);
    setRetryItems([]);
    setRetiredCount(0);
    setSessionLoad(0);
    loadInitialized.current = false;
    sessionStartRef.current = null;
    durationSnapshotRef.current = null;
    sessionEndAtRef.current = null;
    domainCountsRef.current = {
      radical: 0,
      kanji: 0,
      vocabulary: 0,
      grammar: 0,
    };
    correctCountRef.current = 0;
    slippedRef.current = [];
    streakRecordedRef.current = false;
    pairGradesRef.current = new Map();
    gradedEntryKeyRef.current = null;
  }, [queue]);

  useEffect(() => {
    gradedEntryKeyRef.current = null;
  }, [cursor]);

  useEffect(() => {
    if (loadInitialized.current || isLoading) return;
    loadInitialized.current = true;
    sessionStartRef.current = Date.now();

    const today = todayKey();
    const daily = getDailyLoad(userDb, today);
    // Same denominator as the Home ring (FR55). Answering a review moves it
    // from "due" to "done", so the target holds steady for the session.
    thresholdRef.current = resolveDailyGoalTarget(curriculumDb, userDb);
    setBaseLoad(daily?.load ?? 0);
  }, [curriculumDb, userDb, isLoading]);

  useEffect(() => {
    return () => {
      for (const state of pendingWrites.current) {
        upsertSrsState(userDb, state);
      }
    };
  }, [userDb]);

  const totalItems = queue.length;
  // Working queue = first-attempt cards followed by retry cards. Retries are
  // derived state so the queue stays consistent with `queue` within a render.
  const workingQueue = useMemo<QueueEntry[]>(
    () => [
      ...queue.map((item) => ({ item, isRetry: false })),
      ...retryItems.map((item) => ({ item, isRetry: true })),
    ],
    [queue, retryItems],
  );
  const currentEntry = workingQueue[cursor] ?? null;
  const currentItem = currentEntry?.item ?? null;
  // The session completes only when the working queue — retries included — is
  // exhausted, i.e. every item has been answered correctly at least once.
  const isComplete =
    !isLoading && !error && totalItems > 0 && cursor >= workingQueue.length;

  useEffect(() => {
    if (!isComplete) return;
    if (durationSnapshotRef.current === null && sessionStartRef.current !== null) {
      const now = Date.now();
      durationSnapshotRef.current = now - sessionStartRef.current;
      sessionEndAtRef.current = now;
    }
    // Level gate (spec §7.4). Queued as a microtask so it runs after the last grade's SRS write,
    // which applyItemGrade queued earlier. A failure is not shown: Home focus refreshes again.
    void Promise.resolve().then(() => refreshLevelProgress(curriculumDb, userDb));
  }, [curriculumDb, isComplete, userDb]);

  const prefetchBuffer = workingQueue
    .slice(cursor + 1, cursor + 1 + MAX_PREFETCH)
    .map((entry) => entry.item);

  /**
   * Item-level grade application: the single FSRS write plus every once-per-item
   * side effect (boost consume, streak, related boosts, cognitive load, summary
   * counters). Single-card items call this on their first attempt; a two-card
   * kanji calls it exactly once, when the pair's worst-of-both grade is known.
   * Weakness is per terminal card, so pair completion passes recordWeakness: false.
   */
  const applyItemGrade = useCallback(
    (item: ReviewItem, grade: ReviewGrade, options: { recordWeakness: boolean }) => {
      isGrading.current = true;
      const nextState = gradeItem(item.srsState, grade, new Date(), {
        capAtMaster: item.readingLocked,
      });
      const outcomeResult: 'correct' | 'incorrect' = grade === 1 ? 'incorrect' : 'correct';
      const promptType = item.promptType;
      const itemId = item.itemId;

      Promise.resolve()
        .then(() => {
          const result = upsertSrsState(userDb, nextState);
          if (!result.ok) {
            pendingWrites.current.push(nextState);
          } else if (pendingWrites.current.length > 0) {
            const retries = [...pendingWrites.current];
            pendingWrites.current = [];
            for (const state of retries) {
              const retryResult = upsertSrsState(userDb, state);
              if (!retryResult.ok) {
                pendingWrites.current.push(state);
              }
            }
          }

          // The item has now actually been reviewed — consume any reinforcement
          // boost it carried into this queue (boosts are cleared on grade, not
          // at queue-build time, so backing out of a session preserves them).
          const clearBoostResult = clearBoosts(userDb, [itemId]);
          if (!clearBoostResult.ok && __DEV__) {
            console.warn('[ReviewSession] boost clear failed', clearBoostResult.error);
          }

          // D9: the next review of this grammar point avoids both sentences.
          if (item.grammarRead && item.grammarBuild) {
            const historyResult = setGrammarSentenceHistory(userDb, itemId, [
              item.grammarRead.sentenceKey,
              item.grammarBuild.sentenceKey,
            ]);
            if (!historyResult.ok && __DEV__) {
              console.warn('[ReviewSession] grammar history write failed', historyResult.error);
            }
          }

          // Streak credit: first graded item of the session counts as review
          // activity for today, even if the queue is never finished.
          if (!streakRecordedRef.current) {
            streakRecordedRef.current = true;
            const streakResult = recordReviewAndUpdateStreak(userDb, todayKey());
            if (!streakResult.ok && __DEV__) {
              console.warn('[ReviewSession] streak update failed', streakResult.error);
            }
          }

          // Related-item boosts on any non-Again grade (correct answers only).
          if (grade !== 1 && item.relatedItems.length > 0) {
            const deltas = computeBoosts(item.relatedItems);
            const boostResult = applyBoosts(userDb, deltas);
            if (!boostResult.ok && __DEV__) {
              console.warn('[ReviewSession] boost persist failed', boostResult.error);
            }
          }

          if (options.recordWeakness) {
            // Weakness outcome recording — best-effort, never blocks or crashes.
            const weaknessResult = recordOutcome(userDb, {
              itemId,
              result: outcomeResult,
              promptType,
            });
            if (!weaknessResult.ok && __DEV__) {
              console.warn('[ReviewSession] weakness record failed', weaknessResult.error);
            }
          }

          // Each answered card counts as one toward the daily goal (FR55),
          // regardless of item type, SRS stage, or correctness.
          const increment = 1;
          const loadResult = addDailyLoad(userDb, {
            date: todayKey(),
            increment,
            threshold: thresholdRef.current,
          });
          if (!loadResult.ok && __DEV__) {
            console.warn('[ReviewSession] cognitive load persist failed', loadResult.error);
          }
          setSessionLoad((load) => load + increment);
        })
        .catch((cause) => {
          pendingWrites.current.push(nextState);
          if (__DEV__) {
            console.warn('[ReviewSession] grade persist failed', cause);
          }
        })
        .finally(() => {
          isGrading.current = false;
        });

      domainCountsRef.current[item.itemType] += 1;
      if (outcomeResult === 'correct') {
        correctCountRef.current += 1;
      }

      // `nextState` is the stage the FSRS write just persisted, so a drop here
      // is the real one — nothing is recomputed for the summary.
      const from = item.srsState.srsStageLabel;
      const to = nextState.srsStageLabel;
      if (STAGE_RANK[to] < STAGE_RANK[from]) {
        slippedRef.current = [
          ...slippedRef.current,
          { itemId, primaryForm: item.primaryForm, from, to },
        ];
      }
    },
    [userDb],
  );

  const gradeCurrentItem = useCallback(
    (grade: ReviewGrade) => {
      if (!currentEntry || isGrading.current) return;
      const entryKey = `${cursor}:${currentEntry.item.itemId}:${currentEntry.item.promptType}:${currentEntry.isRetry ? 'r' : 'f'}`;
      if (gradedEntryKeyRef.current === entryKey) return;
      gradedEntryKeyRef.current = entryKey;

      const currentItem = currentEntry.item;
      // grade === 1 (Again) → incorrect; anything else → correct.
      const outcomeResult: 'correct' | 'incorrect' = grade === 1 ? 'incorrect' : 'correct';

      // Retry cards are pedagogical only: the FSRS grade, weakness outcome,
      // cognitive load, boosts, and summary counters were all written on the
      // first attempt. Correct retires the card; incorrect re-queues it again.
      if (currentEntry.isRetry) {
        if (outcomeResult === 'correct') {
          setRetiredCount((count) => count + 1);
        } else {
          setRetryItems((items) => [...items, currentItem]);
        }
        setCursor((i) => i + 1);
        return;
      }

      // Per-card progress and retry: correct retires the card; incorrect
      // re-queues only this card (the pair's other card is unaffected).
      if (outcomeResult === 'correct') {
        setRetiredCount((count) => count + 1);
      } else {
        setRetryItems((items) => [...items, currentItem]);
      }

      if (currentItem.isTwoCardItem) {
        // Weakness is recorded per terminal card with that card's promptType,
        // so meaning-vs-reading weakness stays meaningful (Story 1.1).
        const itemId = currentItem.itemId;
        const promptType = currentItem.promptType;
        Promise.resolve()
          .then(() => {
            const weaknessResult = recordOutcome(userDb, {
              itemId,
              result: outcomeResult,
              promptType,
            });
            if (!weaknessResult.ok && __DEV__) {
              console.warn('[ReviewSession] weakness record failed', weaknessResult.error);
            }
          })
          .catch((cause) => {
            if (__DEV__) {
              console.warn('[ReviewSession] weakness write failed', cause);
            }
          });

        const entry = pairGradesRef.current.get(itemId) ?? {};
        entry[currentItem.promptType] = grade;
        pairGradesRef.current.set(itemId, entry);

        const grades = Object.values(entry).filter(
          (value): value is ReviewGrade => value !== undefined,
        );
        if (grades.length === 2) {
          pairGradesRef.current.delete(itemId);
          applyItemGrade(currentItem, combinePairGrades(grades[0], grades[1]), {
            recordWeakness: false,
          });
        }
        setCursor((i) => i + 1);
        return;
      }

      applyItemGrade(currentItem, grade, { recordWeakness: true });
      setCursor((i) => i + 1);
    },
    [applyItemGrade, currentEntry, cursor, userDb],
  );

  const peekStageTransition = useCallback(
    (grade: ReviewGrade): StageTransition | null => {
      if (!currentEntry || currentEntry.isRetry) return null;
      const item = currentEntry.item;
      let effectiveGrade = grade;
      if (item.isTwoCardItem) {
        // The item-level grade is unknown until both cards are terminal — only
        // the pair-completing card may peek, and it peeks the combined grade.
        const entry = pairGradesRef.current.get(item.itemId);
        const otherGrade = Object.entries(entry ?? {}).find(
          ([prompt]) => prompt !== item.promptType,
        )?.[1];
        if (otherGrade === undefined) return null;
        effectiveGrade = combinePairGrades(otherGrade, grade);
      }
      const from = item.srsState.srsStageLabel;
      const to = gradeItem(item.srsState, effectiveGrade, new Date(), {
        capAtMaster: item.readingLocked,
      }).srsStageLabel;
      return from === to ? null : { from, to };
    },
    [currentEntry],
  );

  /**
   * Record a typo for the current item without advancing.
   * The typo branch in review/index.tsx re-prompts and never calls gradeCurrentItem,
   * so we record the typo here separately.
   *
   * Rule: a typo followed by a correct retry records one typo + one correct.
   */
  const recordTypoForCurrentItem = useCallback(() => {
    // Retry cards record nothing — the item's outcomes were counted on first attempt.
    if (!currentEntry || currentEntry.isRetry) return;
    const itemId = currentEntry.item.itemId;
    const promptType = currentEntry.item.promptType;

    Promise.resolve()
      .then(() => {
        const weaknessResult = recordOutcome(userDb, {
          itemId,
          result: 'typo',
          promptType,
        });
        if (!weaknessResult.ok && __DEV__) {
          console.warn('[ReviewSession] weakness typo record failed', weaknessResult.error);
        }
      })
      .catch((cause) => {
        if (__DEV__) {
          console.warn('[ReviewSession] weakness typo write failed', cause);
        }
      });
  }, [currentEntry, userDb]);

  const addSynonymForCurrentItem = useCallback(
    (answerText: string, options?: { force?: boolean }): AddSynonymOutcome => {
      if (!currentEntry) return { status: 'error' };
      const item = currentEntry.item;
      const trimmed = answerText.trim();
      if (!trimmed) return { status: 'error' };

      const answerType = item.promptType === 'meaning' ? 'meaning' : 'reading';

      if (!options?.force) {
        // Guardrail: warn when the answer is already accepted by a *different*
        // item in this queue (会 and 合 must not both become "meet") — but
        // don't hard-block; the caller can retry with force.
        const normalize = answerType === 'meaning' ? normalizeMeaning : normalizeKana;
        const normalized = normalize(trimmed);
        for (const other of queue) {
          if (other.itemId === item.itemId) continue;
          const accepted =
            answerType === 'meaning'
              ? other.answerKey.acceptedMeanings
              : other.answerKey.acceptedReadings;
          if (accepted.some((candidate) => normalize(candidate) === normalized)) {
            return { status: 'collision', collidesWith: other.primaryForm };
          }
        }
      }

      const result = addSynonym(userDb, item.itemId, answerType, trimmed);
      if (result.ok) {
        // `item` is the same object reference `gradeCurrentItem` re-queues into
        // `retryItems` on Continue — patch it in place so this session's retry
        // accepts the answer immediately, not just the next day's queue build.
        if (answerType === 'meaning') {
          item.answerKey.acceptedMeanings.push(trimmed);
        } else {
          item.answerKey.acceptedReadings.push(trimmed);
        }
      }
      return result.ok ? { status: 'added' } : { status: 'error' };
    },
    [currentEntry, queue, userDb],
  );

  const addGrammarAnswerForCurrentItem = useCallback(
    (answerText: string): AddGrammarAnswerOutcome => {
      const item = currentEntry?.item;
      const card = item?.promptType === 'production' ? item.grammarBuild : undefined;
      if (!item || !card) return { status: 'error' };
      const normalized = normalizeBuildText(answerText);
      if (!normalized) return { status: 'error' };

      const result = addGrammarAnswer(userDb, item.itemId, card.sentenceKey, normalized);
      if (!result.ok) return { status: 'error' };
      // Same object the retry re-queues (see addSynonymForCurrentItem).
      card.userAnswers.push(normalized);
      return { status: 'added' };
    },
    [currentEntry, userDb],
  );

  const totalLoad = baseLoad + sessionLoad;
  const cognitiveLoadPercent = computeLoadPercent(totalLoad, thresholdRef.current);
  const cognitiveLoadComplete = cognitiveLoadPercent >= 100;

  const domainCounts = domainCountsRef.current;
  const itemsReviewed =
    domainCounts.radical +
    domainCounts.kanji +
    domainCounts.vocabulary +
    domainCounts.grammar;
  const durationMs =
    durationSnapshotRef.current ??
    (sessionStartRef.current !== null ? Date.now() - sessionStartRef.current : 0);

  const snapshotSessionDuration = useCallback(() => {
    if (durationSnapshotRef.current !== null || sessionStartRef.current === null) return;
    const now = Date.now();
    durationSnapshotRef.current = now - sessionStartRef.current;
    sessionEndAtRef.current = now;
  }, []);

  const sessionSummary: SessionSummary = {
    domainCounts: { ...domainCounts },
    itemsReviewed,
    correctCount: correctCountRef.current,
    durationMs,
    sessionEndAt: sessionEndAtRef.current ?? Date.now(),
    goalPercent: cognitiveLoadPercent,
    // What this session alone put on the ring — the same load the header has
    // been counting up, expressed against the same denominator.
    goalDeltaPercent: computeLoadPercent(sessionLoad, thresholdRef.current),
    slipped: slippedRef.current,
  };

  const value: ReviewSessionState = {
    currentItem,
    prefetchBuffer,
    currentIndex: retiredCount,
    totalItems,
    cursor,
    isLoading,
    isComplete,
    error,
    cognitiveLoadPercent,
    cognitiveLoadComplete,
    sessionSummary,
    snapshotSessionDuration,
    refetch,
    gradeCurrentItem,
    peekStageTransition,
    recordTypoForCurrentItem,
    addSynonymForCurrentItem,
    addGrammarAnswerForCurrentItem,
  };

  return (
    <ReviewSessionContext.Provider value={value}>
      {children}
    </ReviewSessionContext.Provider>
  );
}

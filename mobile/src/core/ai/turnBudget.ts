/**
 * Turn budget (FR94, open item **OA4**).
 *
 * The budget is a *steer*, not a cutoff: it is injected into the system prompt
 * so the model paces the scene toward a natural end, and the app never
 * truncates a conversation when it is reached. A hard cutoff would drop the
 * learner mid-exchange, which is exactly what the wrap-up marker exists to
 * avoid.
 *
 * The constants below are placeholders. OA4 — the calibrated relationship
 * between level, completion, and a comfortable scene length — is an explicitly
 * deferred open item, not a blocker for this story.
 */

/** OA4 placeholder: turns a complete beginner should be steered toward. */
const BASE_TURNS = 8;

/** OA4 placeholder: extra turns granted at full completion of the level. */
const COMPLETION_BONUS_TURNS = 6;

/** OA4 placeholder: extra turns per band above the first. */
const LEVEL_BONUS_TURNS = 2;

/** OA4 placeholder: hard bounds so a malformed stat can't produce a silly prompt. */
const MIN_TURNS = 4;
const MAX_TURNS = 30;

/**
 * Last ladder level of each band, lowest band first: levels 1-10, 11-20, 21-35, 36-45 and 46-60 keep
 * the five budgets the app gave before the ladder. A level above the last band gets the last band.
 */
const BAND_LAST_LEVELS: readonly number[] = [10, 20, 35, 45, 60];

function bandIndex(level: number): number {
  const index = BAND_LAST_LEVELS.findIndex((last) => level <= last);
  return index === -1 ? BAND_LAST_LEVELS.length - 1 : index;
}

export type CompletionStats = {
  /** Items the learner has studied at the active level. */
  studiedItems: number;
  /** Total items available at the active level. */
  totalItems: number;
};

/**
 * How many exchanges to steer the scene toward. Pure — takes stats, returns a
 * number, reads nothing.
 */
export function computeTurnBudget(activeLevel: number, stats: CompletionStats): number {
  const levelIndex = bandIndex(activeLevel);

  const completion =
    stats.totalItems > 0
      ? Math.min(1, Math.max(0, stats.studiedItems / stats.totalItems))
      : 0;

  const budget = Math.round(
    BASE_TURNS + levelIndex * LEVEL_BONUS_TURNS + completion * COMPLETION_BONUS_TURNS,
  );

  return Math.min(MAX_TURNS, Math.max(MIN_TURNS, budget));
}

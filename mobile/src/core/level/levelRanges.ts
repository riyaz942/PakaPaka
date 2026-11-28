/**
 * @shared Used by:
 *   - Placement: core/placement/placementEngine.ts, app/onboarding/placement.tsx
 *   - Browse level facet: core/browse/browseFilters.ts
 *
 * Levels per range (spec §7.5, §7.8: "level range (1-10, 11-20 ...)").
 */
export const LEVEL_RANGE_SIZE = 10;

/** A block of ladder levels, ends included. */
export type LevelRange = { firstLevel: number; lastLevel: number };

/** The ladder cut into ranges of `LEVEL_RANGE_SIZE`; the last one ends at `maxLevel`. */
export function levelRanges(maxLevel: number): LevelRange[] {
  const ranges: LevelRange[] = [];
  for (let first = 1; first <= maxLevel; first += LEVEL_RANGE_SIZE) {
    ranges.push({ firstLevel: first, lastLevel: Math.min(maxLevel, first + LEVEL_RANGE_SIZE - 1) });
  }
  return ranges;
}

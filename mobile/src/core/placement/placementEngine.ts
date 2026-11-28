import { LEVEL_RANGE_SIZE } from '@/core/level/levelRanges';
import { LEVEL_GATE_RATIO } from '@/core/level/levelState';

export type PlacementItemType = 'radical' | 'kanji' | 'vocabulary' | 'grammar';

export type PlacementSampleItem = {
  id: string;
  itemType: PlacementItemType;
  /** First level of the item's level range (`levelRanges`): the unit of sampling and scoring. */
  rangeStart: number;
  primaryForm: string;
  meaning: string;
  sortOrder: number;
};

export type PlacementAnswer = {
  itemId: string;
  itemType: PlacementItemType;
  rangeStart: number;
  known: boolean;
};

/** Every curriculum item of each tested range, keyed by the range's first level. */
export type PlacementItemsByRange = ReadonlyMap<number, PlacementSampleItem[]>;

/** Scoring is per (range, item type) cell — never one blended ratio. */
type PlacementCellKey = `${number}:${PlacementItemType}`;

/**
 * One (range, item type) cell's result — the same granularity the cutoffs are
 * computed at. Reported per cell rather than flattened per range because a
 * blended "380 of 972 items" hides which types the estimate actually landed
 * on, and it is the estimate the learner is asked to sanity-check.
 */
export type PlacementCellOutcome = {
  rangeStart: number;
  itemType: PlacementItemType;
  /**
   * Ids this cell's cutoff marks as known, most-confident first: items the
   * learner explicitly claimed, then the rest by curriculum position. Lowering
   * the count by hand drops from the tail.
   */
  knownIds: string[];
  /**
   * Candidates beyond the cutoff, in curriculum order — used when the count is
   * raised. Never contains an explicitly-claimed item (those always land in
   * `knownIds`) nor one answered "not yet" (those are dropped outright).
   */
  extraIds: string[];
};

/** Canonical reporting order, so output does not depend on input grouping. */
const ITEM_TYPE_ORDER: readonly PlacementItemType[] = [
  'radical',
  'kanji',
  'vocabulary',
  'grammar',
];

/**
 * Cards drawn per tested range. The budget is *per range*, not shared across the
 * test: splitting a fixed total would shrink each (range, type) cell as the
 * test widens, until one tap decided a whole cell — or the cell got no card at
 * all and was scored as entirely unknown.
 */
export const PLACEMENT_SAMPLE_SIZE_PER_RANGE = 12;

function cellKey(rangeStart: number, itemType: PlacementItemType): PlacementCellKey {
  return `${rangeStart}:${itemType}`;
}

/** Tested ranges, lowest first, whatever order the caller inserted them in. */
function orderedRanges(itemsByRange: PlacementItemsByRange): number[] {
  return [...itemsByRange.keys()].sort((a, b) => a - b);
}

/** Groups one range's items by type, preserving the caller's type ordering. */
function groupByType(
  items: PlacementSampleItem[],
): Map<PlacementItemType, PlacementSampleItem[]> {
  const byType = new Map<PlacementItemType, PlacementSampleItem[]>();
  for (const item of items) {
    const bucket = byType.get(item.itemType);
    if (bucket) {
      bucket.push(item);
    } else {
      byType.set(item.itemType, [item]);
    }
  }
  return byType;
}

/** Splits `total` across `buckets` as evenly as possible, remainder to the front. */
function distribute(total: number, buckets: number): number[] {
  if (buckets <= 0) {
    return [];
  }
  const base = Math.floor(total / buckets);
  const remainder = total % buckets;
  return Array.from({ length: buckets }, (_, index) => base + (index < remainder ? 1 : 0));
}

/**
 * Stratified, evenly-spaced sample across the tested ranges: every range gets its
 * own full budget, split across that range's item types, then spread evenly over
 * each type's curriculum order so the self-check spans easy → hard items instead
 * of only the first few. A wider test means a longer quiz, not a coarser one.
 */
export function samplePlacementItems(
  itemsByRange: PlacementItemsByRange,
  sampleSizePerRange: number = PLACEMENT_SAMPLE_SIZE_PER_RANGE,
): PlacementSampleItem[] {
  const ranges = orderedRanges(itemsByRange).filter(
    (rangeStart) => (itemsByRange.get(rangeStart) ?? []).length > 0,
  );
  if (ranges.length === 0 || sampleSizePerRange <= 0) {
    return [];
  }

  const sample: PlacementSampleItem[] = [];

  ranges.forEach((rangeStart) => {
    const byType = groupByType(itemsByRange.get(rangeStart) ?? []);
    const types = [...byType.entries()].filter(([, items]) => items.length > 0);
    const perType = distribute(sampleSizePerRange, types.length);

    types.forEach(([, items], typeIndex) => {
      const sorted = [...items].sort((a, b) => a.sortOrder - b.sortOrder);
      const take = Math.min(perType[typeIndex], sorted.length);
      for (let i = 0; i < take; i++) {
        // Even spacing across the ordered list, midpoint of each stratum.
        const index = Math.min(
          sorted.length - 1,
          Math.floor(((i + 0.5) * sorted.length) / take),
        );
        sample.push(sorted[index]);
      }
    });
  });

  return sample;
}

/**
 * Known ratio per (range, item type) → how far into that cell's curriculum
 * order the learner likely is. Because sampled items are evenly spaced by
 * difficulty order, the fraction of "know it" answers approximates the fraction
 * of the cell already covered. Cells with no answers get no entry, so no cutoff
 * is applied there.
 */
export function computeKnownRatios(
  answers: PlacementAnswer[],
): Map<PlacementCellKey, number> {
  const tally = new Map<PlacementCellKey, { known: number; total: number }>();

  for (const answer of answers) {
    const key = cellKey(answer.rangeStart, answer.itemType);
    const cell = tally.get(key) ?? { known: 0, total: 0 };
    cell.total += 1;
    if (answer.known) {
      cell.known += 1;
    }
    tally.set(key, cell);
  }

  return new Map([...tally].map(([key, cell]) => [key, cell.known / cell.total]));
}

/**
 * Per (range, item type) cell: the ids to mark as known — the first `ratio`
 * fraction of that cell's curriculum order — plus the remaining candidates in
 * the same confidence order so the learner can adjust the count before
 * confirming. Items they explicitly said they don't know are never included,
 * and items they said they do know always are.
 *
 * Cells with no items are omitted rather than reported empty: there is nothing
 * to show and nothing to adjust.
 */
export function resolvePlacementOutcomes(
  itemsByRange: PlacementItemsByRange,
  answers: PlacementAnswer[],
): PlacementCellOutcome[] {
  const ratios = computeKnownRatios(answers);
  const saidKnown = new Set(answers.filter((a) => a.known).map((a) => a.itemId));
  const saidUnknown = new Set(answers.filter((a) => !a.known).map((a) => a.itemId));

  const outcomes: PlacementCellOutcome[] = [];

  for (const rangeStart of orderedRanges(itemsByRange)) {
    const byType = groupByType(itemsByRange.get(rangeStart) ?? []);

    for (const itemType of ITEM_TYPE_ORDER) {
      const typeItems = byType.get(itemType);
      if (!typeItems || typeItems.length === 0) {
        continue;
      }

      const sorted = [...typeItems].sort((a, b) => a.sortOrder - b.sortOrder);
      const ratio = ratios.get(cellKey(rangeStart, itemType)) ?? 0;
      const cut = Math.floor(sorted.length * ratio);

      // Explicit claims lead so a hand-lowered count drops inferred items before
      // anything the learner actually answered; `extraIds` holds no explicit
      // entries by construction, so it stays in plain curriculum order.
      const explicitKnown: string[] = [];
      const inferredKnown: string[] = [];
      const extraIds: string[] = [];

      sorted.forEach((item, index) => {
        if (saidUnknown.has(item.id)) {
          return;
        }
        if (saidKnown.has(item.id)) {
          explicitKnown.push(item.id);
        } else if (index < cut) {
          inferredKnown.push(item.id);
        } else {
          extraIds.push(item.id);
        }
      });

      outcomes.push({
        rangeStart,
        itemType,
        knownIds: [...explicitKnown, ...inferredKnown],
        extraIds,
      });
    }
  }

  return outcomes;
}

/**
 * The suggested start level (spec §7.8): the first level of the lowest tested range that is not
 * passed. A range is passed when at least `LEVEL_GATE_RATIO` of its answered cards are "know it"
 * (a range with no answers is not passed). Ranges below the lowest tested one count as passed, and
 * a passed range above a failed one does not move the start. `maxLevel + 1` means every level up
 * to the top is passed.
 *
 * `testedRangeStarts` are the first levels of the tested ranges, contiguous.
 */
export function suggestPlacementStartLevel(
  testedRangeStarts: readonly number[],
  answers: readonly PlacementAnswer[],
  maxLevel: number,
): number {
  const tally = new Map<number, { known: number; total: number }>();
  for (const answer of answers) {
    const cell = tally.get(answer.rangeStart) ?? { known: 0, total: 0 };
    cell.total += 1;
    if (answer.known) cell.known += 1;
    tally.set(answer.rangeStart, cell);
  }

  const ordered = [...testedRangeStarts].sort((a, b) => a - b);
  for (const rangeStart of ordered) {
    const cell = tally.get(rangeStart);
    // The epsilon keeps 9 of 10 (0.9 within float error) a pass, as the kanji gate does.
    if (!cell || cell.known / cell.total < LEVEL_GATE_RATIO - 1e-9) {
      return rangeStart;
    }
  }
  const last = ordered[ordered.length - 1];
  return last === undefined ? 1 : Math.min(maxLevel + 1, last + LEVEL_RANGE_SIZE);
}

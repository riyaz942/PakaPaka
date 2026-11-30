import { levelRanges, type LevelRange } from '@/core/level/levelRanges';
import type { SRSStageLabel } from '@/core/srs/srs.types';
import { ITEM_TYPES, type ItemType } from '@/data/curriculum/itemRepository';
import { STUDY_STATUS_VALUES, type StudyStatus } from '@/data/user/studyStatus.types';

/** Reading passages sit alongside the four item types in the Type facet. */
export type BrowseTypeValue = ItemType | 'passage';

export type BrowseLockValue = 'locked' | 'unlocked';

/**
 * Browse facets (FR64). Every facet is multi-select and an empty facet means
 * "no constraint" — never "match nothing".
 *
 * Facets that cannot apply to a row kind leave that kind unconstrained rather
 * than excluding it: Performance and SRS stage describe items, so an active
 * selection narrows items while passages still show; Lock describes passages,
 * so it narrows passages while items still show. Narrowing to one kind is what
 * the Type facet is for.
 */
export type BrowseFilters = {
  /** Level range values, `"11-20"` (spec §7.5: Browse filters by level range). */
  levels: string[];
  types: BrowseTypeValue[];
  performance: StudyStatus[];
  srsStages: SRSStageLabel[];
  lock: BrowseLockValue[];
};

export type BrowseFacetKey = keyof BrowseFilters;

export const BROWSE_FACET_KEYS: readonly BrowseFacetKey[] = [
  'levels',
  'types',
  'performance',
  'srsStages',
  'lock',
] as const;

export const EMPTY_BROWSE_FILTERS: BrowseFilters = {
  levels: [],
  types: [],
  performance: [],
  srsStages: [],
  lock: [],
};

export const BROWSE_TYPE_VALUES: readonly BrowseTypeValue[] = [
  ...ITEM_TYPES,
  'passage',
] as const;

export function isBrowseTypeValue(value: string): value is BrowseTypeValue {
  return (BROWSE_TYPE_VALUES as readonly string[]).includes(value);
}

export const BROWSE_SRS_STAGES: readonly SRSStageLabel[] = [
  'apprentice',
  'guru',
  'master',
  'enlightened',
  'burned',
] as const;

export const BROWSE_LOCK_VALUES: readonly BrowseLockValue[] = ['locked', 'unlocked'] as const;

/** The facet value of a level range: `"11-20"`. */
function levelRangeValue(range: LevelRange): string {
  return `${range.firstLevel}-${range.lastLevel}`;
}

/** The level facet's values for a ladder of `maxLevel` levels, lowest range first. */
export function browseLevelOptions(maxLevel: number): string[] {
  return levelRanges(maxLevel).map(levelRangeValue);
}

/** `"11-20"` → levels 11–20; anything else (an old `"N5"`, a reversed range) → `null`. */
export function parseLevelRangeValue(value: string): LevelRange | null {
  const match = /^(\d+)-(\d+)$/.exec(value);
  if (!match) return null;
  const firstLevel = Number(match[1]);
  const lastLevel = Number(match[2]);
  if (firstLevel < 1 || lastLevel < firstLevel) return null;
  return { firstLevel, lastLevel };
}

/** The level facet value whose range holds `level`, or `null` outside 1–`maxLevel`. */
export function levelRangeValueForLevel(level: number, maxLevel: number): string | null {
  const range = levelRanges(maxLevel).find(
    (candidate) => level >= candidate.firstLevel && level <= candidate.lastLevel,
  );
  return range ? levelRangeValue(range) : null;
}

/** Facet chip title, also the pill label when a facet has no selection. */
export const BROWSE_FACET_LABELS: Record<BrowseFacetKey, string> = {
  levels: 'Level',
  types: 'Type',
  performance: 'Performance',
  srsStages: 'SRS stage',
  lock: 'Lock',
};

/** Plural noun used when a facet collapses to "3 levels" style summaries. */
const BROWSE_FACET_PLURALS: Record<BrowseFacetKey, string> = {
  levels: 'level ranges',
  types: 'types',
  performance: 'statuses',
  srsStages: 'stages',
  lock: 'lock states',
};

const VALUE_LABELS: Record<BrowseFacetKey, Record<string, string>> = {
  levels: {},
  types: {
    radical: 'Radicals',
    kanji: 'Kanji',
    vocabulary: 'Vocab',
    grammar: 'Grammar',
    passage: 'Passages',
  },
  performance: {
    known: 'Known',
    in_progress: 'In progress',
    not_started: 'Not started',
  },
  srsStages: {
    apprentice: 'Apprentice',
    guru: 'Guru',
    master: 'Master',
    enlightened: 'Enlightened',
    burned: 'Burned',
  },
  lock: {
    locked: 'Locked',
    unlocked: 'Unlocked',
  },
};

/**
 * Selectable values per facet, in display order. The level facet depends on the ladder's size, so
 * its values come from `browseLevelOptions(maxLevel)` at run time.
 */
export const BROWSE_FACET_OPTIONS: Record<BrowseFacetKey, readonly string[]> = {
  levels: [],
  types: BROWSE_TYPE_VALUES,
  performance: STUDY_STATUS_VALUES,
  srsStages: BROWSE_SRS_STAGES,
  lock: BROWSE_LOCK_VALUES,
};

export function facetValueLabel(facet: BrowseFacetKey, value: string): string {
  if (facet === 'levels') {
    const range = parseLevelRangeValue(value);
    if (range) return `Levels ${range.firstLevel}–${range.lastLevel}`;
  }
  return VALUE_LABELS[facet][value] ?? value;
}

export function isBrowseFiltersEmpty(filters: BrowseFilters): boolean {
  return BROWSE_FACET_KEYS.every((key) => filters[key].length === 0);
}

export function countActiveFacetValues(filters: BrowseFilters): number {
  return BROWSE_FACET_KEYS.reduce((total, key) => total + filters[key].length, 0);
}

export function toggleFacetValue(
  filters: BrowseFilters,
  facet: BrowseFacetKey,
  value: string,
): BrowseFilters {
  const current = filters[facet] as readonly string[];
  const next = current.includes(value)
    ? current.filter((entry) => entry !== value)
    : [...current, value];

  return { ...filters, [facet]: next } as BrowseFilters;
}

export function clearFacet(filters: BrowseFilters, facet: BrowseFacetKey): BrowseFilters {
  return { ...filters, [facet]: [] } as BrowseFilters;
}

/**
 * Pill text that says what the facet is doing without needing the facet name
 * next to it: "Levels 1–10", "Vocab + Grammar", "3 stages".
 */
export function summarizeFacet(facet: BrowseFacetKey, values: readonly string[]): string {
  if (values.length === 0) return BROWSE_FACET_LABELS[facet];
  if (values.length === 1) return facetValueLabel(facet, values[0]);
  if (values.length === 2) {
    return `${facetValueLabel(facet, values[0])} + ${facetValueLabel(facet, values[1])}`;
  }
  return `${values.length} ${BROWSE_FACET_PLURALS[facet]}`;
}

export type BrowseFilterPill = {
  facet: BrowseFacetKey;
  label: string;
};

/** One pill per active facet, in facet declaration order. */
export function listFilterPills(filters: BrowseFilters): BrowseFilterPill[] {
  return BROWSE_FACET_KEYS.filter((facet) => filters[facet].length > 0).map((facet) => ({
    facet,
    label: summarizeFacet(facet, filters[facet]),
  }));
}

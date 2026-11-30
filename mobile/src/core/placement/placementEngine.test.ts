import {
  computeKnownRatios,
  resolvePlacementOutcomes,
  samplePlacementItems,
  suggestPlacementStartLevel,
  type PlacementItemType,
  type PlacementSampleItem,
} from './placementEngine';

function items(
  type: PlacementItemType,
  count: number,
  prefix: string,
  rangeStart = 1,
): PlacementSampleItem[] {
  return Array.from({ length: count }, (_, i) => ({
    id: `${prefix}${i + 1}`,
    itemType: type,
    rangeStart,
    primaryForm: `${prefix}${i + 1}`,
    meaning: `meaning-${prefix}${i + 1}`,
    sortOrder: i + 1,
  }));
}

function answer(item: PlacementSampleItem, known: boolean) {
  return { itemId: item.id, itemType: item.itemType, rangeStart: item.rangeStart, known };
}

describe('samplePlacementItems', () => {
  it('returns an empty sample when there are no items', () => {
    expect(samplePlacementItems(new Map())).toEqual([]);
  });

  it('spreads the sample evenly across each type in curriculum order', () => {
    const byLevel = new Map<number, PlacementSampleItem[]>([
      [1, [...items('kanji', 100, 'k'), ...items('vocabulary', 100, 'v')]],
    ]);

    const sample = samplePlacementItems(byLevel, 12);
    expect(sample).toHaveLength(12);

    const kanjiOrders = sample
      .filter((item) => item.itemType === 'kanji')
      .map((item) => item.sortOrder);
    expect(kanjiOrders).toHaveLength(6);
    // Evenly spaced strata midpoints: spans early and late items.
    expect(Math.min(...kanjiOrders)).toBeLessThanOrEqual(15);
    expect(Math.max(...kanjiOrders)).toBeGreaterThanOrEqual(85);
  });

  it('never samples more items than a type contains', () => {
    const byLevel = new Map<number, PlacementSampleItem[]>([
      [1, items('grammar', 2, 'g')],
    ]);
    const sample = samplePlacementItems(byLevel, 12);
    expect(sample.length).toBeLessThanOrEqual(2);
  });

  it('gives every level range tested its own full budget', () => {
    const byLevel = new Map<number, PlacementSampleItem[]>([
      [1, [...items('kanji', 50, 'k5', 1), ...items('vocabulary', 50, 'v5', 1)]],
      [11, [...items('kanji', 50, 'k4', 11), ...items('vocabulary', 50, 'v4', 11)]],
    ]);

    const sample = samplePlacementItems(byLevel, 12);
    // A wider range means a longer quiz, not a coarser one.
    expect(sample).toHaveLength(24);

    const byLevelCount = new Map<number, number>();
    for (const item of sample) {
      byLevelCount.set(item.rangeStart, (byLevelCount.get(item.rangeStart) ?? 0) + 1);
    }
    expect(byLevelCount.get(1)).toBe(12);
    expect(byLevelCount.get(11)).toBe(12);

    const n4Kanji = sample.filter(
      (item) => item.rangeStart === 11 && item.itemType === 'kanji',
    );
    expect(n4Kanji).toHaveLength(6);
  });

  it('keeps every item type sampled in every level range however wide the test', () => {
    const levels = [1, 11, 21, 31, 41];
    const byLevel = new Map<number, PlacementSampleItem[]>(
      levels.map((level) => [
        level,
        [
          ...items('radical', 20, `r${level}`, level),
          ...items('kanji', 20, `k${level}`, level),
          ...items('vocabulary', 20, `v${level}`, level),
          ...items('grammar', 20, `g${level}`, level),
        ],
      ]),
    );

    const sample = samplePlacementItems(byLevel, 12);
    expect(sample).toHaveLength(60);

    // Every (range, type) cell gets cards — an unsampled cell would be scored as
    // entirely unknown no matter what the learner answered.
    for (const level of levels) {
      for (const itemType of ['radical', 'kanji', 'vocabulary', 'grammar'] as const) {
        const cell = sample.filter(
          (item) => item.rangeStart === level && item.itemType === itemType,
        );
        expect(cell).toHaveLength(3);
      }
    }
  });
});

describe('computeKnownRatios', () => {
  it('returns no ratios for no answers', () => {
    expect(computeKnownRatios([]).size).toBe(0);
  });

  it('keys the ratio by level range and item type instead of blending them', () => {
    const kanji = items('kanji', 2, 'k', 1);
    const vocabulary = items('vocabulary', 2, 'v', 1);
    const n4Kanji = items('kanji', 2, 'k4', 11);

    const ratios = computeKnownRatios([
      answer(kanji[0], true),
      answer(kanji[1], true),
      answer(vocabulary[0], false),
      answer(vocabulary[1], false),
      answer(n4Kanji[0], true),
      answer(n4Kanji[1], false),
    ]);

    expect(ratios.get('1:kanji')).toBe(1);
    expect(ratios.get('1:vocabulary')).toBe(0);
    expect(ratios.get('11:kanji')).toBe(0.5);
    expect(ratios.get('11:vocabulary')).toBeUndefined();
  });
});

describe('resolvePlacementOutcomes', () => {
  const kanji = items('kanji', 10, 'k', 1);
  const byLevel = new Map<number, PlacementSampleItem[]>([[1, kanji]]);

  it('marks the leading fraction of a type as known', () => {
    const answers = [answer(kanji[0], true), answer(kanji[8], false)];
    // ratio 0.5 → first 5 kanji known, minus explicit unknowns
    const [outcome] = resolvePlacementOutcomes(byLevel, answers);
    const known = new Set(outcome.knownIds);
    expect(known.has('k1')).toBe(true);
    expect(known.has('k5')).toBe(true);
    expect(known.has('k6')).toBe(false);
    expect(known.has('k9')).toBe(false);
  });

  it('never includes items the user said they do not know', () => {
    const answers = [answer(kanji[1], false), answer(kanji[0], true)];
    const [outcome] = resolvePlacementOutcomes(byLevel, answers);
    expect(outcome.knownIds).not.toContain('k2');
    // Excluded outright — raising the count must never resurrect it.
    expect(outcome.extraIds).not.toContain('k2');
  });

  it('always includes items the user said they know, even past the cut', () => {
    const answers = [
      answer(kanji[9], true),
      answer(kanji[0], false),
      answer(kanji[1], false),
      answer(kanji[2], false),
    ];
    const [outcome] = resolvePlacementOutcomes(byLevel, answers);
    expect(outcome.knownIds).toContain('k10');
    // Explicit answers survive a hand-lowered count: they sort first.
    expect(outcome.knownIds[0]).toBe('k10');
  });

  it('marks nothing when every answer is unknown', () => {
    const answers = [answer(kanji[0], false), answer(kanji[4], false)];
    const [outcome] = resolvePlacementOutcomes(byLevel, answers);
    expect(outcome.knownIds).toEqual([]);
  });

  it('applies each item type cutoff independently', () => {
    const kanjiItems = items('kanji', 10, 'k', 1);
    const vocabularyItems = items('vocabulary', 10, 'v', 1);
    const pool = new Map<number, PlacementSampleItem[]>([
      [1, [...kanjiItems, ...vocabularyItems]],
    ]);

    const answers = [
      answer(kanjiItems[0], true),
      answer(kanjiItems[4], true),
      answer(vocabularyItems[0], false),
      answer(vocabularyItems[4], false),
    ];

    const outcomes = resolvePlacementOutcomes(pool, answers);
    // Kanji ratio 1.0 → all ten; vocabulary ratio 0 → none. A blended 0.5 would
    // have marked five of each.
    expect(outcomes.map((outcome) => outcome.itemType)).toEqual(['kanji', 'vocabulary']);
    expect(outcomes[0].knownIds).toHaveLength(10);
    expect(outcomes[1].knownIds).toHaveLength(0);
  });

  it('reports one outcome per level range and type cell, in canonical order', () => {
    const pool = new Map<number, PlacementSampleItem[]>([
      [11, items('kanji', 4, 'k4', 11)],
      [1, [...items('grammar', 4, 'g5', 1), ...items('radical', 4, 'r5', 1)]],
    ]);

    const outcomes = resolvePlacementOutcomes(pool, []);
    // Ranges lowest first, types radical → grammar, whatever order the caller grouped
    // them in. Cells the range does not contain are simply absent.
    expect(outcomes.map((outcome) => `${outcome.rangeStart}:${outcome.itemType}`)).toEqual([
      '1:radical',
      '1:grammar',
      '11:kanji',
    ]);
  });

  it('applies each level range cutoff independently', () => {
    const n5 = items('kanji', 10, 'k5', 1);
    const n4 = items('kanji', 10, 'k4', 11);
    const pool = new Map<number, PlacementSampleItem[]>([
      [1, n5],
      [11, n4],
    ]);

    const answers = [answer(n5[0], true), answer(n5[4], true), answer(n4[0], false)];

    const outcomes = resolvePlacementOutcomes(pool, answers);
    expect(outcomes.map((outcome) => outcome.rangeStart)).toEqual([1, 11]);
    // Aced 1-10 → all ten; struggled 11-20 → none. One flat ratio would have split both.
    expect(outcomes[0].knownIds).toHaveLength(10);
    expect(outcomes[1].knownIds).toHaveLength(0);
  });

  it('leaves a level range and type pair with no sampled items untouched', () => {
    const kanjiItems = items('kanji', 4, 'k', 1);
    const grammarItems = items('grammar', 4, 'g', 1);
    const pool = new Map<number, PlacementSampleItem[]>([
      [1, [...kanjiItems, ...grammarItems]],
      [11, []],
    ]);

    const outcomes = resolvePlacementOutcomes(pool, [answer(kanjiItems[0], true)]);
    // Grammar was never sampled → no cutoff there; the empty 11-20 range yields no
    // cells at all, so there is nothing to render or adjust.
    expect(outcomes.map((outcome) => `${outcome.rangeStart}:${outcome.itemType}`)).toEqual([
      '1:kanji',
      '1:grammar',
    ]);
    expect(outcomes[0].knownIds).toEqual(['k1', 'k2', 'k3', 'k4']);
    expect(outcomes[1].knownIds).toEqual([]);
  });

  it('offers the remaining items as ordered extras for a hand-raised count', () => {
    const answers = [answer(kanji[0], true), answer(kanji[8], false)];
    const [outcome] = resolvePlacementOutcomes(byLevel, answers);
    expect(outcome.knownIds).toHaveLength(5);
    // 10 items − 5 known − 1 explicit unknown
    expect(outcome.extraIds).toEqual(['k6', 'k7', 'k8', 'k10']);
  });
});

describe('suggestPlacementStartLevel', () => {
  const low = items('kanji', 10, 'a', 1);
  const mid = items('kanji', 10, 'b', 11);
  const high = items('kanji', 10, 'c', 21);
  const allKnown = (list: PlacementSampleItem[]) => list.map((item) => answer(item, true));

  it('suggests 11 when range 1-10 is passed and 11-20 is not', () => {
    const answers = [...allKnown(low), ...mid.map((item) => answer(item, false))];
    expect(suggestPlacementStartLevel([1, 11], answers, 60)).toBe(11);
  });

  it('suggests the level after a single passed range', () => {
    expect(suggestPlacementStartLevel([1], allKnown(low), 60)).toBe(11);
  });

  it('suggests the first level of the lowest tested range that is not passed', () => {
    expect(suggestPlacementStartLevel([1, 11, 21], [...allKnown(low)], 60)).toBe(11);
    expect(suggestPlacementStartLevel([11, 21], [], 60)).toBe(11);
  });

  it('stops at the first range that is not passed, even when a higher one is', () => {
    const answers = [
      ...allKnown(low),
      ...mid.map((item) => answer(item, false)),
      ...allKnown(high),
    ];
    expect(suggestPlacementStartLevel([1, 11, 21], answers, 60)).toBe(11);
  });

  it('passes a range at 90% known and not below', () => {
    const nineOfTen = low.map((item, index) => answer(item, index !== 0));
    expect(suggestPlacementStartLevel([1], nineOfTen, 60)).toBe(11);

    const eightOfTen = low.map((item, index) => answer(item, index > 1));
    expect(suggestPlacementStartLevel([1], eightOfTen, 60)).toBe(1);
  });

  it('does not pass a range with no answers', () => {
    expect(suggestPlacementStartLevel([1], [], 60)).toBe(1);
  });

  it('suggests one past the highest level when every range up to it is passed', () => {
    const top = items('kanji', 10, 'z', 51);
    expect(suggestPlacementStartLevel([51], allKnown(top), 60)).toBe(61);
  });
});

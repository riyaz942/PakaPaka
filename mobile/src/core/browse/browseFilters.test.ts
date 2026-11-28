import {
  BROWSE_FACET_KEYS,
  EMPTY_BROWSE_FILTERS,
  browseLevelOptions,
  clearFacet,
  countActiveFacetValues,
  facetValueLabel,
  isBrowseFiltersEmpty,
  levelRangeValueForLevel,
  listFilterPills,
  parseLevelRangeValue,
  summarizeFacet,
  toggleFacetValue,
} from '@/core/browse/browseFilters';

describe('level range facet values', () => {
  it('offers one value per range of 10 levels', () => {
    expect(browseLevelOptions(60)).toEqual(['1-10', '11-20', '21-30', '31-40', '41-50', '51-60']);
    expect(browseLevelOptions(25)).toEqual(['1-10', '11-20', '21-25']);
  });

  it('labels a range value', () => {
    expect(facetValueLabel('levels', '11-20')).toBe('Levels 11–20');
  });

  it('parses a range value and nothing else', () => {
    expect(parseLevelRangeValue('11-20')).toEqual({ firstLevel: 11, lastLevel: 20 });
    expect(parseLevelRangeValue('N5')).toBeNull();
    expect(parseLevelRangeValue('20-11')).toBeNull();
    expect(parseLevelRangeValue('0-10')).toBeNull();
    expect(parseLevelRangeValue('1-10x')).toBeNull();
  });

  it('finds the range value that holds a level', () => {
    expect(levelRangeValueForLevel(7, 60)).toBe('1-10');
    expect(levelRangeValueForLevel(12, 60)).toBe('11-20');
    expect(levelRangeValueForLevel(60, 60)).toBe('51-60');
    expect(levelRangeValueForLevel(61, 60)).toBeNull();
    expect(levelRangeValueForLevel(0, 60)).toBeNull();
  });
});

describe('EMPTY_BROWSE_FILTERS', () => {
  it('constrains nothing', () => {
    expect(isBrowseFiltersEmpty(EMPTY_BROWSE_FILTERS)).toBe(true);
    expect(countActiveFacetValues(EMPTY_BROWSE_FILTERS)).toBe(0);
  });

  it('covers every declared facet key', () => {
    for (const key of BROWSE_FACET_KEYS) {
      expect(EMPTY_BROWSE_FILTERS[key]).toEqual([]);
    }
  });
});

describe('toggleFacetValue', () => {
  it('adds a value that is not selected', () => {
    const next = toggleFacetValue(EMPTY_BROWSE_FILTERS, 'levels', '1-10');
    expect(next.levels).toEqual(['1-10']);
  });

  it('removes a value that is already selected', () => {
    const selected = toggleFacetValue(EMPTY_BROWSE_FILTERS, 'levels', '1-10');
    expect(toggleFacetValue(selected, 'levels', '1-10').levels).toEqual([]);
  });

  it('does not mutate the input filters', () => {
    const before = { ...EMPTY_BROWSE_FILTERS };
    toggleFacetValue(EMPTY_BROWSE_FILTERS, 'types', 'kanji');
    expect(EMPTY_BROWSE_FILTERS).toEqual(before);
  });

  it('keeps facets independent', () => {
    const next = toggleFacetValue(
      toggleFacetValue(EMPTY_BROWSE_FILTERS, 'levels', '1-10'),
      'types',
      'kanji',
    );
    expect(next.levels).toEqual(['1-10']);
    expect(next.types).toEqual(['kanji']);
  });
});

describe('clearFacet', () => {
  it('empties only the named facet', () => {
    const filters = toggleFacetValue(
      toggleFacetValue(EMPTY_BROWSE_FILTERS, 'levels', '1-10'),
      'types',
      'kanji',
    );

    const cleared = clearFacet(filters, 'levels');
    expect(cleared.levels).toEqual([]);
    expect(cleared.types).toEqual(['kanji']);
  });
});

describe('summarizeFacet', () => {
  it('names a single selection', () => {
    expect(summarizeFacet('levels', ['1-10'])).toBe('Levels 1–10');
    expect(summarizeFacet('lock', ['locked'])).toBe('Locked');
  });

  it('joins exactly two selections', () => {
    expect(summarizeFacet('types', ['vocabulary', 'grammar'])).toBe('Vocab + Grammar');
  });

  it('collapses three or more selections to a count', () => {
    expect(summarizeFacet('levels', ['1-10', '11-20', '21-30'])).toBe('3 level ranges');
    expect(summarizeFacet('srsStages', ['guru', 'master', 'burned'])).toBe('3 stages');
  });

  it('falls back to the facet name when nothing is selected', () => {
    expect(summarizeFacet('levels', [])).toBe('Level');
    expect(summarizeFacet('performance', [])).toBe('Performance');
  });
});

describe('listFilterPills', () => {
  it('is empty when no facet is active', () => {
    expect(listFilterPills(EMPTY_BROWSE_FILTERS)).toEqual([]);
  });

  it('emits one self-summarizing pill per active facet', () => {
    const filters = {
      ...EMPTY_BROWSE_FILTERS,
      levels: ['1-10' as const],
      types: ['vocabulary' as const, 'grammar' as const],
    };

    expect(listFilterPills(filters)).toEqual([
      { facet: 'levels', label: 'Levels 1–10' },
      { facet: 'types', label: 'Vocab + Grammar' },
    ]);
  });
});

import type { SQLiteDatabase } from 'expo-sqlite';

import { openTestUserDb } from '../../../test-support/sqliteTestDb';

import { EMPTY_BROWSE_FILTERS, type BrowseFilters } from '@/core/browse/browseFilters';
import { buildSearchBranches } from '@/core/browse/browseSearch';
import type { PassageUnlockStatus } from '@/core/content/passageUnlock';
import {
  buildBrowseCountQuery,
  buildBrowsePageQuery,
  countBrowse,
  listBrowsePage,
  type BrowseQueryInput,
} from '@/data/curriculum/browseRepository';

function unlock(overrides: Partial<PassageUnlockStatus> = {}): PassageUnlockStatus {
  return {
    unlocked: true,
    linkedCount: 10,
    guruOrAboveCount: 10,
    coverage: 1,
    itemsRemainingToUnlock: 0,
    ...overrides,
  };
}

function input(overrides: Partial<BrowseQueryInput> = {}): BrowseQueryInput {
  return {
    filters: EMPTY_BROWSE_FILTERS,
    search: null,
    passageUnlock: new Map(),
    ...overrides,
  };
}

function withFilters(filters: Partial<BrowseFilters>): BrowseQueryInput {
  return input({ filters: { ...EMPTY_BROWSE_FILTERS, ...filters } });
}

describe('buildBrowsePageQuery', () => {
  it('treats grammar like every other type for the No mnemonic pill', () => {
    const query = buildBrowsePageQuery(input(), { limit: 40, offset: 0 });

    expect(query?.sql).not.toContain("i.item_type = 'grammar' OR");
    expect(query?.sql).toContain('(i.mnemonic_text IS NOT NULL');
  });

  it('unions items and reading passages by default', () => {
    const query = buildBrowsePageQuery(input(), { limit: 40, offset: 0 });

    expect(query).not.toBeNull();
    expect(query?.sql).toContain('UNION ALL');
    // Both branches must select the same columns in the same order, or a
    // positional UNION silently reads a passage's title as an item's meaning.
    expect(query?.sql.match(/has_mnemonic/g)).toHaveLength(2);
    expect(query?.sql).toContain('curriculum.items');
    expect(query?.sql).toContain('curriculum.reading_passages');
  });

  it('orders lowest level first with a stable kind+id tie-break so pages do not skip rows', () => {
    const query = buildBrowsePageQuery(input(), { limit: 40, offset: 0 });

    expect(query?.sql).toContain('ORDER BY level ASC, sort_order ASC, kind ASC, id ASC');
  });

  it('binds limit and offset last', () => {
    const query = buildBrowsePageQuery(input(), { limit: 40, offset: 80 });

    expect(query?.sql).toContain('LIMIT ? OFFSET ?');
    expect(query?.params.slice(-2)).toEqual([40, 80]);
  });

  it('constrains both kinds by the level range facet with BETWEEN', () => {
    const query = buildBrowsePageQuery(withFilters({ levels: ['11-20'] }), {
      limit: 40,
      offset: 0,
    });

    expect(query?.sql).toContain('(i.level BETWEEN ? AND ?)');
    expect(query?.sql).toContain('(p.level BETWEEN ? AND ?)');
    expect(query?.params).toEqual([11, 20, 11, 20, 40, 0]);
  });

  it('ORs several level ranges together', () => {
    const query = buildBrowsePageQuery(withFilters({ levels: ['1-10', '21-30'] }), {
      limit: 40,
      offset: 0,
    });

    expect(query?.sql).toContain('(i.level BETWEEN ? AND ? OR i.level BETWEEN ? AND ?)');
    expect(query?.params.slice(0, 4)).toEqual([1, 10, 21, 30]);
  });

  it('ignores a level value that is not a range', () => {
    const query = buildBrowsePageQuery(withFilters({ levels: ['N5'] }), {
      limit: 40,
      offset: 0,
    });

    expect(query?.sql).not.toContain('level BETWEEN');
    expect(query?.params).toEqual([40, 0]);
  });

  it('drops the passage branch when the type facet excludes passages', () => {
    const query = buildBrowsePageQuery(withFilters({ types: ['kanji'] }), {
      limit: 40,
      offset: 0,
    });

    expect(query?.sql).toContain('curriculum.items');
    expect(query?.sql).not.toContain('curriculum.reading_passages');
    expect(query?.sql).not.toContain('UNION ALL');
    expect(query?.sql).toContain('i.item_type IN (?)');
  });

  it('drops the item branch when the type facet selects passages only', () => {
    const query = buildBrowsePageQuery(withFilters({ types: ['passage'] }), {
      limit: 40,
      offset: 0,
    });

    expect(query?.sql).toContain('curriculum.reading_passages');
    expect(query?.sql).not.toContain('curriculum.items');
  });

  describe('performance facet', () => {
    it('treats a missing study status row as not_started', () => {
      const query = buildBrowsePageQuery(withFilters({ performance: ['not_started'] }), {
        limit: 40,
        offset: 0,
      });

      expect(query?.sql).toContain("COALESCE(s.status, 'not_started') IN (?)");
      expect(query?.params).toContain('not_started');
    });

    it('narrows items without excluding passages', () => {
      const query = buildBrowsePageQuery(withFilters({ performance: ['known'] }), {
        limit: 40,
        offset: 0,
      });

      expect(query?.sql).toContain('curriculum.reading_passages');
      expect(query?.sql).toContain('UNION ALL');
    });
  });

  describe('SRS stage facet', () => {
    it('matches real stage labels only — items with no SRS row are not given a fake stage', () => {
      const query = buildBrowsePageQuery(withFilters({ srsStages: ['guru', 'master'] }), {
        limit: 40,
        offset: 0,
      });

      expect(query?.sql).toContain('r.srs_stage_label IN (?, ?)');
      expect(query?.sql).not.toContain('COALESCE(r.srs_stage_label');
      expect(query?.params).toEqual(expect.arrayContaining(['guru', 'master']));
    });
  });

  describe('lock facet', () => {
    it('scopes passages to the ids the unlock helper resolved, and never touches items', () => {
      const passageUnlock = new Map([
        ['1', unlock({ unlocked: false, itemsRemainingToUnlock: 3 })],
        ['2', unlock({ unlocked: true })],
      ]);

      const query = buildBrowsePageQuery(
        input({ filters: { ...EMPTY_BROWSE_FILTERS, lock: ['locked'] }, passageUnlock }),
        { limit: 40, offset: 0 },
      );

      expect(query?.sql).toContain('p.id IN (?)');
      expect(query?.params).toContain(1);
      expect(query?.params).not.toContain(2);
      // Items must remain completely unaffected by the lock facet (BUG7).
      expect(query?.sql).not.toContain('i.id IN');
    });

    it('drops the passage branch when no passage matches the lock selection', () => {
      const passageUnlock = new Map([['1', unlock({ unlocked: true })]]);

      const query = buildBrowsePageQuery(
        input({ filters: { ...EMPTY_BROWSE_FILTERS, lock: ['locked'] }, passageUnlock }),
        { limit: 40, offset: 0 },
      );

      expect(query?.sql).not.toContain('curriculum.reading_passages');
      expect(query?.sql).toContain('curriculum.items');
    });

    it('returns no query at all when lock excludes every passage and type excludes items', () => {
      const passageUnlock = new Map([['1', unlock({ unlocked: true })]]);

      const query = buildBrowsePageQuery(
        input({
          filters: { ...EMPTY_BROWSE_FILTERS, types: ['passage'], lock: ['locked'] },
          passageUnlock,
        }),
        { limit: 40, offset: 0 },
      );

      expect(query).toBeNull();
    });
  });

  describe('search fan-out', () => {
    it('ORs every branch across item forms, meanings, accepted answers and readings', () => {
      const query = buildBrowsePageQuery(
        input({ search: buildSearchBranches('nihon') }),
        { limit: 40, offset: 0 },
      );

      expect(query?.sql).toContain("i.primary_form LIKE ? ESCAPE '\\'");
      expect(query?.sql).toContain("i.meaning LIKE ? ESCAPE '\\'");
      expect(query?.sql).toContain('curriculum.accepted_answers');
      expect(query?.sql).toContain('curriculum.kanji_readings');
      expect(query?.params).toEqual(expect.arrayContaining(['%nihon%', '%にほん%', '%ニホン%']));
    });

    it('escapes LIKE wildcards in the bound patterns', () => {
      const query = buildBrowsePageQuery(
        input({ search: buildSearchBranches('100%_off') }),
        { limit: 40, offset: 0 },
      );

      expect(query?.params).toEqual(
        expect.arrayContaining(['%100\\%\\_off%']),
      );
      expect(query?.sql).toContain("ESCAPE '\\'");
    });

    it('searches passage title and english translation', () => {
      const query = buildBrowsePageQuery(
        input({ search: buildSearchBranches('market') }),
        { limit: 40, offset: 0 },
      );

      expect(query?.sql).toContain("p.title LIKE ? ESCAPE '\\'");
      expect(query?.sql).toContain("p.english_translation LIKE ? ESCAPE '\\'");
    });

    it('omits the search predicate entirely for a blank query', () => {
      const query = buildBrowsePageQuery(input({ search: buildSearchBranches('  ') }), {
        limit: 40,
        offset: 0,
      });

      expect(query?.sql).not.toContain('LIKE');
    });
  });
});

describe('buildBrowseCountQuery', () => {
  it('counts over exactly the same rows the page query selects', () => {
    const queryInput = withFilters({ levels: ['1-10'], types: ['kanji', 'passage'] });

    const page = buildBrowsePageQuery(queryInput, { limit: 40, offset: 0 });
    const count = buildBrowseCountQuery(queryInput);

    // The page query is the counted subquery plus ordering and paging, so the
    // count can never drift from what the list actually returns.
    const pageBody = page!.sql.slice(0, page!.sql.indexOf('ORDER BY')).trim();
    expect(count?.sql).toContain(pageBody.slice(pageBody.indexOf('FROM')));
    expect(count?.params).toEqual(page!.params.slice(0, -2));
  });

  it('is null when the page query is null', () => {
    const queryInput = input({
      filters: { ...EMPTY_BROWSE_FILTERS, types: ['passage'], lock: ['locked'] },
      passageUnlock: new Map([['1', unlock({ unlocked: true })]]),
    });

    expect(buildBrowseCountQuery(queryInput)).toBeNull();
    expect(buildBrowsePageQuery(queryInput, { limit: 40, offset: 0 })).toBeNull();
  });
});

// The shared expo-sqlite mock has no ATTACH support (see masteryRepository.test.ts),
// so execution is verified against a stub handle that returns fixed rows.
function fakeDb(rows: Record<string, unknown>[]): SQLiteDatabase {
  return {
    getAllSync: jest.fn().mockReturnValue(rows),
    getFirstSync: jest.fn().mockReturnValue(rows[0] ?? null),
  } as unknown as SQLiteDatabase;
}

describe('listBrowsePage', () => {
  it('maps item rows without any lock or dependency field (BUG7)', () => {
    const db = fakeDb([
      {
        kind: 'item',
        id: 7,
        level: 1,
        sort_order: 3,
        item_type: 'kanji',
        primary_form: '水',
        meaning: 'water',
        reading: 'みず',
        study_status: 'in_progress',
        srs_stage: 'guru',
        has_mnemonic: 1,
        title: null,
        english_translation: null,
      },
    ]);

    const [row] = listBrowsePage(db, input(), { limit: 40, offset: 0 });

    expect(row).toEqual({
      kind: 'item',
      id: '7',
      level: 1,
      sortOrder: 3,
      itemType: 'kanji',
      primaryForm: '水',
      meaning: 'water',
      reading: 'みず',
      studyStatus: 'in_progress',
      srsStage: 'guru',
      hasMnemonic: true,
    });
    expect(row).not.toHaveProperty('locked');
    expect(row).not.toHaveProperty('isLocked');
  });

  it('reports a skeleton item as having no mnemonic (plan v2 Phase D)', () => {
    const db = fakeDb([
      {
        kind: 'item',
        id: 9,
        level: 3,
        sort_order: 1,
        item_type: 'vocabulary',
        primary_form: '安保',
        meaning: 'security',
        reading: 'あんぽ',
        study_status: null,
        srs_stage: null,
        has_mnemonic: 0,
      },
    ]);

    const [row] = listBrowsePage(db, input(), { limit: 40, offset: 0 });

    expect(row).toMatchObject({ hasMnemonic: false });
  });

  it('defaults a missing study status to not_started and a missing SRS stage to null', () => {
    const db = fakeDb([
      {
        kind: 'item',
        id: 7,
        level: 1,
        sort_order: 3,
        item_type: 'vocabulary',
        primary_form: '水',
        meaning: 'water',
        study_status: null,
        srs_stage: null,
      },
    ]);

    const [row] = listBrowsePage(db, input(), { limit: 40, offset: 0 });

    expect(row).toMatchObject({ studyStatus: 'not_started', srsStage: null });
  });

  it('carries passage lock state from the unlock helper onto the row', () => {
    const db = fakeDb([
      {
        kind: 'passage',
        id: 4,
        level: 2,
        sort_order: 1,
        item_type: null,
        primary_form: null,
        meaning: null,
        study_status: null,
        srs_stage: null,
        title: 'At the market',
        english_translation: 'A short trip to the market.',
      },
    ]);

    const passageUnlock = new Map([
      ['4', unlock({ unlocked: false, itemsRemainingToUnlock: 3 })],
    ]);

    const [row] = listBrowsePage(db, input({ passageUnlock }), { limit: 40, offset: 0 });

    expect(row).toEqual({
      kind: 'passage',
      id: '4',
      level: 2,
      sortOrder: 1,
      title: 'At the market',
      summaryJa: null,
      summaryEn: 'A short trip to the market.',
      locked: true,
      itemsRemainingToUnlock: 3,
    });
  });

  it('returns an empty page without querying when the filters can match nothing', () => {
    const db = fakeDb([]);
    const queryInput = input({
      filters: { ...EMPTY_BROWSE_FILTERS, types: ['passage'], lock: ['locked'] },
      passageUnlock: new Map([['1', unlock({ unlocked: true })]]),
    });

    expect(listBrowsePage(db, queryInput, { limit: 40, offset: 0 })).toEqual([]);
    expect(db.getAllSync).not.toHaveBeenCalled();
  });
});

describe('countBrowse', () => {
  it('returns the counted total', () => {
    const db = fakeDb([{ count: 137 }]);
    expect(countBrowse(db, input())).toBe(137);
  });

  it('returns zero without querying when the filters can match nothing', () => {
    const db = fakeDb([{ count: 5 }]);
    const queryInput = input({
      filters: { ...EMPTY_BROWSE_FILTERS, types: ['passage'], lock: ['locked'] },
      passageUnlock: new Map([['1', unlock({ unlocked: true })]]),
    });

    expect(countBrowse(db, queryInput)).toBe(0);
    expect(db.getFirstSync).not.toHaveBeenCalled();
  });
});

describe('listBrowsePage on a real database', () => {
  /** sql.js user db; its attached curriculum gets the columns the Browse query reads. */
  async function browseDb(itemLevels: number[], passageLevels: number[]) {
    const db = await openTestUserDb();
    db.execSync(`
      DROP TABLE curriculum.items;
      CREATE TABLE curriculum.items (
        id INTEGER PRIMARY KEY, item_type TEXT NOT NULL, slug TEXT NOT NULL, level INTEGER NOT NULL,
        sort_order INTEGER NOT NULL, primary_form TEXT NOT NULL, meaning TEXT NOT NULL,
        mnemonic_text TEXT, meaning_mnemonic TEXT, reading_mnemonic TEXT
      );
      DROP TABLE curriculum.reading_passages;
      CREATE TABLE curriculum.reading_passages (
        id INTEGER PRIMARY KEY, level INTEGER NOT NULL, sort_order INTEGER NOT NULL, title TEXT,
        english_translation TEXT, summary_ja TEXT, summary_en TEXT
      );
      CREATE TABLE curriculum.accepted_answers (
        id INTEGER PRIMARY KEY, item_id INTEGER, answer_type TEXT, answer_text TEXT, is_primary INTEGER
      );
    `);
    itemLevels.forEach((level, index) => {
      db.runSync(
        'INSERT INTO curriculum.items (id, item_type, slug, level, sort_order, primary_form, meaning) VALUES (?, ?, ?, ?, ?, ?, ?)',
        index + 1,
        'kanji',
        `k-${index + 1}`,
        level,
        index + 1,
        `k${index + 1}`,
        `meaning ${index + 1}`,
      );
    });
    passageLevels.forEach((level, index) => {
      db.runSync(
        'INSERT INTO curriculum.reading_passages (id, level, sort_order, title) VALUES (?, ?, ?, ?)',
        100 + index,
        level,
        index + 1,
        `Passage ${index}`,
      );
    });
    return db;
  }

  it('returns only levels 11-20 for the 11-20 range', async () => {
    const db = await browseDb([5, 10, 11, 15, 20, 21, 40], [10, 12, 21]);

    const rows = listBrowsePage(db, withFilters({ levels: ['11-20'] }), { limit: 40, offset: 0 });

    expect(rows.map((row) => [row.kind, row.level])).toEqual([
      ['item', 11],
      ['passage', 12],
      ['item', 15],
      ['item', 20],
    ]);
    expect(countBrowse(db, withFilters({ levels: ['11-20'] }))).toBe(4);
  });

  it('returns the union of two ranges', async () => {
    const db = await browseDb([5, 15, 25, 35], []);

    const rows = listBrowsePage(db, withFilters({ levels: ['1-10', '21-30'] }), {
      limit: 40,
      offset: 0,
    });

    expect(rows.map((row) => row.level)).toEqual([5, 25]);
  });
});

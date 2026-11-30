import type { ContentStudyStatus } from '@/core/content/content.types';
import type { LessonCandidate } from '@/core/lesson/lessonPlanner';
import type { SRSStageLabel } from '@/core/srs/srs.types';
import type {
  CurriculumListItem,
  CurriculumParentItem,
  ItemType,
  OptInPoolItem,
} from '@/data/curriculum/itemRepository';
import { buildLessonPlan } from '@/data/lessonPlan';

type FakeItem = { id: string; type: ItemType; level: number; sort: number };
type FakeEdge = { child: string; parent: string; type: 'requires' | 'builds_on' };

const mockState = {
  items: [] as FakeItem[],
  edges: [] as FakeEdge[],
  statuses: new Map<string, ContentStudyStatus>(),
  stages: new Map<string, SRSStageLabel>(),
  startedAt: new Map<string, string>(),
  optInIds: [] as string[],
  readOnceIds: [] as string[],
  optInPool: [] as OptInPoolItem[],
  startedToday: 0,
  vacation: false,
  activeLevel: 1 as number | null,
  completedLevels: [] as number[],
  /** Kanji still needed for the active level's gate (`getLevelGateProgress().needed`). */
  gateNeeded: 5,
  seeds: [] as string[],
};

function mockListItem(item: FakeItem): CurriculumListItem {
  return {
    id: item.id,
    slug: `slug-${item.id}`,
    primaryForm: `form-${item.id}`,
    meaning: `meaning-${item.id}`,
    itemType: item.type,
    sortOrder: item.sort,
  };
}

function mockParents(ids: string[], type: FakeEdge['type'], parentType?: ItemType) {
  const result = new Map<string, CurriculumParentItem[]>();
  for (const edge of mockState.edges) {
    if (edge.type !== type || !ids.includes(edge.child)) continue;
    const parent = mockState.items.find((item) => item.id === edge.parent)!;
    if (parentType && parent.type !== parentType) continue;
    const list = result.get(edge.child) ?? [];
    list.push({
      id: parent.id,
      primaryForm: `form-${parent.id}`,
      itemType: parent.type,
      meaning: `meaning-${parent.id}`,
      inBand: true,
    });
    result.set(edge.child, list);
  }
  return result;
}

const mockIsStarted = (id: string) =>
  mockState.stages.has(id) ||
  mockState.statuses.get(id) === 'in_progress' ||
  mockState.statuses.get(id) === 'known';

jest.mock('@/data/curriculum/itemRepository', () => ({
  listLessonCandidatePool: (_db: unknown, level: number) =>
    mockState.items
      .filter((item) => item.level <= level)
      .sort((a, b) => a.level - b.level || a.sort - b.sort)
      .map(mockListItem),
  listItemsByLevelAndType: (_db: unknown, level: number, type: ItemType) =>
    mockState.items
      .filter((item) => item.level === level && item.type === type)
      .map(mockListItem),
  listItemIdsByType: (_db: unknown, type: ItemType) =>
    mockState.items.filter((item) => item.type === type).map((item) => item.id),
  listItemSummariesByIds: (_db: unknown, ids: string[]) =>
    mockState.items.filter((item) => ids.includes(item.id)).map(mockListItem),
  getOptInPoolForItems: (_db: unknown, ids: string[]) =>
    ids.length > 0 ? mockState.optInPool : [],
  getRequiredParentsForItems: (_db: unknown, ids: string[]) => mockParents(ids, 'requires'),
  getRadicalComponentsForItems: (_db: unknown, ids: string[]) =>
    mockParents(ids, 'builds_on', 'radical'),
  getVocabularyWeightFacts: () => new Map(),
  listReadOnceGrammarIds: () => new Set(mockState.readOnceIds),
}));

jest.mock('@/data/user/lessonOptInRepository', () => ({
  listLessonOptInIds: () => mockState.optInIds,
}));

jest.mock('@/data/user/itemStudyStatusRepository', () => ({
  listStudyStatusesForItems: (_db: unknown, ids: string[]) =>
    new Map(ids.flatMap((id) => (mockState.statuses.has(id) ? [[id, mockState.statuses.get(id)!]] : []))),
}));

jest.mock('@/data/user/srsStateRepository', () => ({
  getSrsStatesForItems: (_db: unknown, ids: string[]) =>
    new Map(
      ids.flatMap((id) =>
        mockState.stages.has(id)
          ? [[id, { itemId: id, srsStageLabel: mockState.stages.get(id)! }]]
          : [],
      ),
    ),
  getDueSrsStates: () => [],
}));

jest.mock('@/data/user/lessonLearnerRepository', () => ({
  countStartedOrKnownItems: (_db: unknown, ids: string[]) => ids.filter(mockIsStarted).length,
  listGrammarStarts: (_db: unknown, ids: string[]) =>
    ids
      .filter((id) => mockState.statuses.get(id) === 'in_progress')
      .map((id) => ({
        itemId: id,
        startedAt: mockState.startedAt.get(id) ?? '2026-01-01T00:00:00.000Z',
        stage: mockState.stages.get(id) ?? null,
      })),
}));

jest.mock('@/data/user/lessonProgressRepository', () => ({
  getLessonItemsStartedOn: () => mockState.startedToday,
}));

jest.mock('@/data/level/levelGate', () => ({
  getLevelGateProgress: () => ({
    ok: true,
    value: { passed: 0, total: 10, needed: mockState.gateNeeded },
  }),
}));

jest.mock('@/data/user/preferencesRepository', () => ({
  getActiveLevel: () => mockState.activeLevel,
  getCompletedLevels: () => mockState.completedLevels,
  getLessonItemCount: () => 5,
  getDailyLessonItems: () => 15,
}));

jest.mock('@/data/user/vacationRepository', () => ({
  isVacationActive: () => mockState.vacation,
}));

jest.mock('@/utils/seededRng', () => {
  const actual = jest.requireActual('@/utils/seededRng');
  return {
    createSeededRng: (seed: string) => {
      mockState.seeds.push(seed);
      return actual.createSeededRng(seed);
    },
  };
});

const db = {} as never;
const ids = (items: LessonCandidate[]) => items.map((item) => item.id);
const item = (id: string, type: ItemType, level: number, sort: number): FakeItem => ({
  id,
  type,
  level,
  sort,
});
function start(id: string, stage: SRSStageLabel = 'apprentice') {
  mockState.statuses.set(id, 'in_progress');
  mockState.stages.set(id, stage);
}

beforeEach(() => {
  mockState.items = [];
  mockState.edges = [];
  mockState.statuses = new Map();
  mockState.stages = new Map();
  mockState.startedAt = new Map();
  mockState.optInIds = [];
  mockState.readOnceIds = [];
  mockState.optInPool = [];
  mockState.startedToday = 0;
  mockState.vacation = false;
  mockState.activeLevel = 1;
  mockState.completedLevels = [];
  mockState.gateNeeded = 5;
  mockState.seeds = [];
});

describe('buildLessonPlan opt-in unlock', () => {
  beforeEach(() => {
    mockState.items = [
      item('r1', 'radical', 1, 1),
      item('k1', 'kanji', 1, 1),
      item('k2', 'kanji', 1, 2),
      item('v1', 'vocabulary', 1, 1),
    ];
    // 昨 (level 9) and the level-7 radical 乍 it is built from.
    mockState.optInPool = [
      { ...mockListItem(item('1091', 'radical', 7, 170)), level: 7 },
      { ...mockListItem(item('2552', 'kanji', 9, 267)), level: 9 },
    ];
  });

  it('offers only the level pool when nothing is opted into', () => {
    const plan = buildLessonPlan(db, db);
    expect(ids(plan.items)).not.toContain('2552');
    expect(plan.level).toBe(1);
  });

  it('unions the opt-in and everything it is built from into the pool', () => {
    mockState.optInIds = ['2552'];
    const planned = ids(buildLessonPlan(db, db).items);

    expect(planned).toContain('2552');
    expect(planned).toContain('1091');
    // The radical the kanji needs is never taught after it.
    expect(planned.indexOf('1091')).toBeLessThan(planned.indexOf('2552'));
    // Ahead of the level's own items, because the learner asked for them.
    expect(planned.indexOf('2552')).toBeLessThan(planned.indexOf('k1'));
    expect(planned.indexOf('1091')).toBeLessThan(planned.indexOf('r1'));
  });

  it('keeps an opted-in level-9 word, its kanji and radicals in the plan while active is 2', () => {
    mockState.activeLevel = 2;
    mockState.optInIds = ['w9'];
    mockState.optInPool = [
      { ...mockListItem(item('r9', 'radical', 9, 300)), level: 9 },
      { ...mockListItem(item('k9', 'kanji', 9, 300)), level: 9 },
      { ...mockListItem(item('w9', 'vocabulary', 9, 300)), level: 9 },
    ];
    const planned = ids(buildLessonPlan(db, db).items);

    expect(planned).toEqual(expect.arrayContaining(['r9', 'k9', 'w9']));
  });

  it('does not displace the rest of the level', () => {
    mockState.optInIds = ['2552'];
    const levelIds = ['r1', 'k1', 'k2', 'v1'];
    // The batch is 5: the two opt-ins leave three slots for the level.
    expect(ids(buildLessonPlan(db, db).items).filter((id) => levelIds.includes(id))).toHaveLength(
      3,
    );
  });

  it('lists an item once when the learner has caught up to their own opt-in', () => {
    mockState.optInIds = ['k2'];
    mockState.optInPool = [{ ...mockListItem(item('k2', 'kanji', 1, 2)), level: 1 }];
    expect(ids(buildLessonPlan(db, db).items).filter((id) => id === 'k2')).toHaveLength(1);
  });
});

describe('buildLessonPlan on the active level', () => {
  it('offers only items at the active level or below', () => {
    mockState.activeLevel = 2;
    mockState.items = [
      item('r1', 'radical', 1, 1),
      item('r2', 'radical', 2, 2),
      item('r3', 'radical', 3, 3),
      item('g1', 'grammar', 1, 1),
      item('g3', 'grammar', 3, 2),
    ];

    const plan = buildLessonPlan(db, db);
    expect(plan.level).toBe(2);
    expect(ids(plan.items).sort()).toEqual(['r1', 'r2']);
  });

  it('reads a missing active level as level 1', () => {
    mockState.activeLevel = null;
    mockState.items = [item('r1', 'radical', 1, 1), item('r2', 'radical', 2, 2)];

    const plan = buildLessonPlan(db, db);
    expect(plan.level).toBe(1);
    expect(ids(plan.items)).toEqual(['r1']);
  });

  it('waits on Guru, without the gate blocking, when gated items exist but none is ready', () => {
    mockState.items = [
      item('r1', 'radical', 1, 1),
      item('k1', 'kanji', 1, 1),
      item('r4', 'radical', 2, 1),
    ];
    mockState.edges = [{ child: 'k1', parent: 'r1', type: 'builds_on' }];
    start('r1', 'apprentice');

    const plan = buildLessonPlan(db, db);
    expect(plan.items).toEqual([]);
    expect(plan.waiting).toBe(true);
    expect(plan.gateBlocked).toBe(false);
    expect(plan.gateReason).toBeNull();
    expect(plan.level).toBe(1);
  });

  describe('the level gate', () => {
    beforeEach(() => {
      mockState.activeLevel = 2;
      mockState.items = [
        item('r1', 'radical', 1, 1),
        item('k1', 'kanji', 1, 1),
        item('v1', 'vocabulary', 1, 1),
        item('g1', 'grammar', 1, 1),
        item('r2', 'radical', 2, 2),
        item('k2', 'kanji', 2, 2),
        item('r3', 'radical', 3, 3),
        item('k3', 'kanji', 3, 3),
      ];
      for (const id of ['r1', 'k1', 'v1', 'g1', 'r2', 'k2']) start(id, 'apprentice');
    });

    it('blocks on the kanji gate when every item at or below the level is started', () => {
      const plan = buildLessonPlan(db, db);
      expect(plan.items).toEqual([]);
      expect(plan.gateBlocked).toBe(true);
      expect(plan.gateReason).toBe('kanji');
      expect(plan.waiting).toBe(false);
      expect(plan.level).toBe(2);
    });

    it('blocks on the level test when the kanji gate passes and the level is not complete', () => {
      mockState.gateNeeded = 0;

      const plan = buildLessonPlan(db, db);
      expect(plan.items).toEqual([]);
      expect(plan.gateBlocked).toBe(true);
      expect(plan.gateReason).toBe('test');
    });

    it("keeps the level's own lessons open while the test is open", () => {
      mockState.gateNeeded = 0;
      mockState.items.push(item('r2x', 'radical', 2, 3));

      const plan = buildLessonPlan(db, db);
      expect(ids(plan.items)).toEqual(['r2x']);
      expect(plan.gateBlocked).toBe(false);
      expect(plan.gateReason).toBeNull();
    });

    it('does not block a level with no test once its kanji gate passes', () => {
      mockState.activeLevel = 21;
      mockState.gateNeeded = 0;
      for (const id of ['r3', 'k3']) start(id, 'apprentice');

      const plan = buildLessonPlan(db, db);
      expect(plan.gateBlocked).toBe(false);
      expect(plan.gateReason).toBeNull();
    });

    it('does not block when the active level is completed (the last level)', () => {
      mockState.activeLevel = 60;
      mockState.completedLevels = [60];
      for (const id of ['r3', 'k3']) start(id, 'apprentice');

      const plan = buildLessonPlan(db, db);
      expect(plan.items).toEqual([]);
      expect(plan.gateBlocked).toBe(false);
      expect(plan.gateReason).toBeNull();
    });

    it('caps the allowance at the startable items', () => {
      mockState.items.push(
        item('r2b', 'radical', 2, 3),
        item('r2c', 'radical', 2, 4),
        item('r2d', 'radical', 2, 5),
        item('r2e', 'radical', 2, 6),
      );

      const plan = buildLessonPlan(db, db);
      expect(plan.allowance.total).toBe(4);
      expect(plan.allowance.remaining).toBe(4);
    });

    it('gives a zero allowance when the gate blocks', () => {
      expect(buildLessonPlan(db, db).allowance).toEqual({ total: 0, remaining: 0 });
    });
  });

  it('takes grammar from the same pool, paced by the grammar pace rules', () => {
    const words = Array.from({ length: 10 }, (_, i) => item(`v${i}`, 'vocabulary', 1, i));
    mockState.activeLevel = 2;
    mockState.items = [
      item('r1', 'radical', 1, 1),
      item('k1', 'kanji', 1, 1),
      ...words,
      item('g1', 'grammar', 1, 1),
      item('g2', 'grammar', 2, 2),
      item('g3', 'grammar', 3, 3),
      item('r2', 'radical', 2, 2),
    ];
    for (const { id } of [mockState.items[0], mockState.items[1], ...words]) start(id, 'guru');

    const planned = ids(buildLessonPlan(db, db).items);
    expect(planned).toContain('g1');
    expect(planned).not.toContain('g2');
    expect(planned).not.toContain('g3');
  });

  describe('lower-level parts (D3)', () => {
    beforeEach(() => {
      mockState.activeLevel = 2;
      mockState.items = [
        item('rx', 'radical', 1, 1),
        item('kx', 'kanji', 1, 1),
        item('r5', 'radical', 1, 2),
        item('k5', 'kanji', 1, 2),
        item('w4', 'vocabulary', 2, 1),
      ];
      mockState.edges = [
        { child: 'w4', parent: 'k5', type: 'requires' },
        { child: 'k5', parent: 'r5', type: 'builds_on' },
      ];
    });

    it('offers the radical an active-level word needs before other lower radicals', () => {
      const plan = buildLessonPlan(db, db);
      const radicals = plan.items.filter((candidate) => candidate.itemType === 'radical');
      expect(ids(radicals)).toEqual(['r5', 'rx']);
      expect(radicals[0].lowerLevelPart).toBe(true);
      expect(radicals[1].lowerLevelPart).toBe(false);
    });

    it('offers the kanji once its radical is at Guru, flagged as a lower-level part', () => {
      start('r5', 'guru');
      const k5 = buildLessonPlan(db, db).items.find((candidate) => candidate.id === 'k5');
      expect(k5?.lowerLevelPart).toBe(true);
    });

    it('offers neither when the kanji is known', () => {
      mockState.statuses.set('k5', 'known');
      const plan = buildLessonPlan(db, db);
      expect(ids(plan.items)).not.toContain('k5');
      expect(plan.items.find((candidate) => candidate.id === 'r5')?.lowerLevelPart).toBe(false);
    });
  });

  it('seeds by local day and items started today', () => {
    mockState.items = Array.from({ length: 20 }, (_, i) => item(`r${i}`, 'radical', 1, i));
    const now = new Date(2026, 9, 24, 9);

    const first = buildLessonPlan(db, db, { now });
    expect(mockState.seeds).toContain('2026-10-24:0');
    expect(buildLessonPlan(db, db, { now }).items).toEqual(first.items);

    mockState.seeds = [];
    mockState.startedToday = 5;
    buildLessonPlan(db, db, { now });
    expect(mockState.seeds).toContain('2026-10-24:5');
  });

  it('returns an empty plan on vacation', () => {
    mockState.items = [item('r1', 'radical', 1, 1)];
    mockState.vacation = true;

    const plan = buildLessonPlan(db, db);
    expect(plan.items).toEqual([]);
    expect(plan.level).toBeNull();
    expect(plan.gateBlocked).toBe(false);
  });
});

describe('buildLessonPlan read-once primer', () => {
  // は / です / ではありません, then the primer, then ます. Ten started words open the grammar slot.
  const words = Array.from({ length: 10 }, (_, i) => item(`v${i}`, 'vocabulary', 1, i + 1));

  beforeEach(() => {
    mockState.items = [
      item('r1', 'radical', 1, 1),
      item('k1', 'kanji', 1, 1),
      ...words,
      item('wa', 'grammar', 1, 1),
      item('desu', 'grammar', 1, 2),
      item('dewa', 'grammar', 1, 3),
      item('primer', 'grammar', 1, 4),
      item('masu', 'grammar', 1, 5),
      item('g2', 'grammar', 2, 6),
    ];
    mockState.readOnceIds = ['primer'];
    for (const { id } of [mockState.items[0], mockState.items[1], ...words]) start(id, 'guru');
    for (const id of ['wa', 'desu', 'dewa']) start(id, 'guru');
  });

  it('offers the read-once primer before masu to a fresh learner', () => {
    const grammar = ids(buildLessonPlan(db, db).items).filter((id) => id === 'primer' || id === 'masu');
    expect(grammar[0]).toBe('primer');
  });

  it('marks the primer as read-once on its candidate', () => {
    const primer = buildLessonPlan(db, db).items.find((candidate) => candidate.id === 'primer');
    expect(primer?.readOnce).toBe(true);
  });

  it('hides the read-once primer once masu is started', () => {
    start('masu');

    expect(ids(buildLessonPlan(db, db).items)).not.toContain('primer');
  });

  it('hides the read-once primer once a later level grammar is started', () => {
    mockState.activeLevel = 2;
    start('g2');

    const planned = ids(buildLessonPlan(db, db).items);
    expect(planned).not.toContain('primer');
    expect(planned).toContain('masu');
  });
});

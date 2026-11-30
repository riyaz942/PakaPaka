import type { SQLiteBindValue, SQLiteDatabase } from 'expo-sqlite';

import {
  parseLevelRangeValue,
  type BrowseFilters,
  type BrowseTypeValue,
} from '@/core/browse/browseFilters';
import type { BrowseSearchBranches } from '@/core/browse/browseSearch';
import { computePassageUnlock, type PassageUnlockStatus } from '@/core/content/passageUnlock';
import type { SRSStageLabel } from '@/core/srs/srs.types';
import type { ItemType } from '@/data/curriculum/itemRepository';
import {
  getAllPassageLinkedItemIds,
  listAllPassages,
} from '@/data/curriculum/passageRepository';
import { CURRICULUM_ATTACH_ALIAS } from '@/data/database';
import { listKnownItemIds } from '@/data/user/itemStudyStatusRepository';
import { getSrsStatesForItems } from '@/data/user/srsStateRepository';
import type { StudyStatus } from '@/data/user/studyStatus.types';

/**
 * Unified Browse query layer (FR62–FR67).
 *
 * Everything here runs against the **user** database handle, which has
 * curriculum.db attached under the `curriculum` alias (see
 * `attachCurriculumForQuery` in database.ts). That is what lets one query join
 * curriculum content against the user's study status and SRS state instead of
 * fetching both and stitching them together in JS.
 *
 * Passage lock state is the one thing that cannot be expressed in SQL: unlock
 * is derived from `computePassageUnlock` over each passage's linked items, and
 * is deliberately never persisted. `listPassageUnlockStates` resolves it up
 * front and the resulting ids are bound into the query, so the Lock facet still
 * paginates correctly without inventing an unlock table.
 */

const C = CURRICULUM_ATTACH_ALIAS;

export type BrowseItemRow = {
  kind: 'item';
  id: string;
  level: number;
  sortOrder: number;
  itemType: ItemType;
  primaryForm: string;
  meaning: string;
  /**
   * Display-only: the item's primary reading, for the row's caption
   * ("Kanji · いち"). Null for radicals and anything with no authored reading
   * answer — it never takes part in filtering or ordering.
   */
  reading: string | null;
  studyStatus: StudyStatus;
  /** Null when the item has never entered SRS — never a placeholder stage. */
  srsStage: SRSStageLabel | null;
  /**
   * Whether the curriculum carries mnemonic prose for this item (plan v2 Phase
   * D). Most of the ladder is a derived skeleton — 8,500 N3+ words and 1,778
   * kanji ship with readings and meanings and no story — so the row says which
   * kind of entry it is instead of letting the learner find out by tapping.
   */
  hasMnemonic: boolean;
};

export type BrowsePassageRow = {
  kind: 'passage';
  id: string;
  level: number;
  sortOrder: number;
  title: string;
  /**
   * Bilingual one-line summaries (FR66), read from the compiled
   * `summary_ja` / `summary_en` columns. `summaryEn` falls back to the
   * passage's full English translation only when no one-liner is authored.
   */
  summaryJa: string | null;
  summaryEn: string | null;
  locked: boolean;
  itemsRemainingToUnlock: number;
};

export type BrowseRowModel = BrowseItemRow | BrowsePassageRow;

export type BrowseQueryInput = {
  filters: BrowseFilters;
  search: BrowseSearchBranches | null;
  passageUnlock: ReadonlyMap<string, PassageUnlockStatus>;
};

export type BrowsePageRequest = {
  limit: number;
  offset: number;
};

export type BrowseQuery = {
  sql: string;
  params: SQLiteBindValue[];
};

type QueryFragment = {
  sql: string;
  params: SQLiteBindValue[];
};

const ITEM_TYPE_VALUES: readonly BrowseTypeValue[] = [
  'radical',
  'kanji',
  'vocabulary',
  'grammar',
];

function placeholders(count: number): string {
  return Array.from({ length: count }, () => '?').join(', ');
}

/** Escape SQLite LIKE metacharacters so `%` / `_` / `\` match literally. */
function escapeLikeLiteral(value: string): string {
  return value.replace(/([\\%_])/g, '\\$1');
}

function likeParams(search: BrowseSearchBranches, perBranch: number): string[] {
  const params: string[] = [];
  for (const branch of search.all) {
    const pattern = `%${escapeLikeLiteral(branch)}%`;
    for (let index = 0; index < perBranch; index += 1) {
      params.push(pattern);
    }
  }
  return params;
}

/** LIKE predicate with a fixed ESCAPE so bound patterns treat `%`/`_` as literals. */
function likeClause(column: string): string {
  return `${column} LIKE ? ESCAPE '\\'`;
}

/**
 * The level facet (spec §7.5): one `BETWEEN` per selected range, ORed. Values that are not a
 * range (an old `"N5"`) are ignored; none left means no constraint.
 */
function levelRangeCondition(column: string, values: readonly string[]): QueryFragment | null {
  const ranges = values
    .map(parseLevelRangeValue)
    .filter((range): range is NonNullable<typeof range> => range !== null);
  if (ranges.length === 0) return null;
  return {
    sql: `(${ranges.map(() => `${column} BETWEEN ? AND ?`).join(' OR ')})`,
    params: ranges.flatMap((range) => [range.firstLevel, range.lastLevel]),
  };
}

function selectedItemTypes(filters: BrowseFilters): ItemType[] {
  if (filters.types.length === 0) return [];
  return filters.types.filter((type): type is ItemType =>
    (ITEM_TYPE_VALUES as readonly string[]).includes(type),
  );
}

function includesPassages(filters: BrowseFilters): boolean {
  return filters.types.length === 0 || filters.types.includes('passage');
}

function includesItems(filters: BrowseFilters): boolean {
  return filters.types.length === 0 || selectedItemTypes(filters).length > 0;
}

/**
 * Passage ids matching the Lock facet. Returns `null` when the facet is
 * inactive (no constraint) and `[]` when it is active but nothing matches.
 */
function lockedScopeIds(
  filters: BrowseFilters,
  passageUnlock: ReadonlyMap<string, PassageUnlockStatus>,
): string[] | null {
  if (filters.lock.length === 0) return null;
  // Selecting both states is the same as selecting neither.
  if (filters.lock.length === 2) return null;

  const wantUnlocked = filters.lock[0] === 'unlocked';
  const ids: string[] = [];
  for (const [passageId, status] of passageUnlock) {
    if (status.unlocked === wantUnlocked) ids.push(passageId);
  }
  return ids;
}

function buildItemBranch(input: BrowseQueryInput): QueryFragment | null {
  const { filters, search } = input;
  if (!includesItems(filters)) return null;

  const conditions: string[] = [];
  const params: SQLiteBindValue[] = [];

  const itemLevels = levelRangeCondition('i.level', filters.levels);
  if (itemLevels) {
    conditions.push(itemLevels.sql);
    params.push(...itemLevels.params);
  }

  const itemTypes = selectedItemTypes(filters);
  if (itemTypes.length > 0) {
    conditions.push(`i.item_type IN (${placeholders(itemTypes.length)})`);
    params.push(...itemTypes);
  }

  if (filters.performance.length > 0) {
    conditions.push(
      `COALESCE(s.status, 'not_started') IN (${placeholders(filters.performance.length)})`,
    );
    params.push(...filters.performance);
  }

  if (filters.srsStages.length > 0) {
    // No COALESCE here on purpose: an item with no SRS row has no stage, and
    // giving it a stand-in would let it match a facet the learner never earned.
    conditions.push(`r.srs_stage_label IN (${placeholders(filters.srsStages.length)})`);
    params.push(...filters.srsStages);
  }

  if (search) {
    const branchClauses = search.all.map(
      () =>
        `(${likeClause('i.primary_form')} OR ${likeClause('i.meaning')}` +
        ` OR EXISTS (SELECT 1 FROM ${C}.accepted_answers aa WHERE aa.item_id = i.id AND ${likeClause('aa.answer_text')})` +
        ` OR EXISTS (SELECT 1 FROM ${C}.kanji_readings kr WHERE kr.item_id = i.id AND ${likeClause('kr.reading')}))`,
    );
    conditions.push(`(${branchClauses.join(' OR ')})`);
    params.push(...likeParams(search, 4));
  }

  const where = conditions.length > 0 ? ` WHERE ${conditions.join(' AND ')}` : '';

  return {
    sql:
      `SELECT 'item' AS kind, i.id AS id, i.level AS level, i.sort_order AS sort_order,` +
      ` i.item_type AS item_type, i.primary_form AS primary_form, i.meaning AS meaning,` +
      // Display-only caption reading. Correlated rather than joined so it cannot
      // fan the row set out for items with several accepted readings.
      ` (SELECT aa.answer_text FROM ${C}.accepted_answers aa` +
      `  WHERE aa.item_id = i.id AND aa.answer_type = 'reading'` +
      `  ORDER BY aa.is_primary DESC, aa.id ASC LIMIT 1) AS reading,` +
      ` s.status AS study_status, r.srs_stage_label AS srs_stage,` +
      // Grammar has a curriculum mnemonic too (grammar mnemonics spec), so it
      // shows the pill like every other type until its mnemonic ships.
      ` (i.mnemonic_text IS NOT NULL` +
      `  OR i.meaning_mnemonic IS NOT NULL OR i.reading_mnemonic IS NOT NULL) AS has_mnemonic,` +
      ` NULL AS title, NULL AS english_translation, NULL AS summary_ja, NULL AS summary_en` +
      ` FROM ${C}.items i` +
      ` LEFT JOIN item_study_status s ON s.item_id = i.id` +
      ` LEFT JOIN srs_states r ON r.item_id = i.id` +
      where,
    params,
  };
}

function buildPassageBranch(input: BrowseQueryInput): QueryFragment | null {
  const { filters, search, passageUnlock } = input;
  if (!includesPassages(filters)) return null;

  const scopeIds = lockedScopeIds(filters, passageUnlock);
  if (scopeIds !== null && scopeIds.length === 0) return null;

  const conditions: string[] = [];
  const params: SQLiteBindValue[] = [];

  const passageLevels = levelRangeCondition('p.level', filters.levels);
  if (passageLevels) {
    conditions.push(passageLevels.sql);
    params.push(...passageLevels.params);
  }

  if (scopeIds !== null) {
    conditions.push(`p.id IN (${placeholders(scopeIds.length)})`);
    params.push(...scopeIds.map(Number));
  }

  if (search) {
    // Summaries are searchable alongside the title (FR66): the one-liner is
    // often what a learner remembers about a passage.
    const branchClauses = search.all.map(
      () =>
        `(${likeClause('p.title')} OR ${likeClause('p.english_translation')}` +
        ` OR ${likeClause('p.summary_ja')} OR ${likeClause('p.summary_en')})`,
    );
    conditions.push(`(${branchClauses.join(' OR ')})`);
    params.push(...likeParams(search, 4));
  }

  const where = conditions.length > 0 ? ` WHERE ${conditions.join(' AND ')}` : '';

  return {
    sql:
      `SELECT 'passage' AS kind, p.id AS id, p.level AS level, p.sort_order AS sort_order,` +
      ` NULL AS item_type, NULL AS primary_form, NULL AS meaning, NULL AS reading,` +
      ` NULL AS study_status, NULL AS srs_stage, NULL AS has_mnemonic,` +
      ` p.title AS title, p.english_translation AS english_translation,` +
      ` p.summary_ja AS summary_ja, p.summary_en AS summary_en` +
      ` FROM ${C}.reading_passages p` +
      where,
    params,
  };
}

/**
 * The unioned row set, before ordering and paging. Returns `null` when the
 * filters provably match nothing (e.g. passages-only plus a lock state no
 * passage is in), so callers can skip the round-trip.
 */
function buildBrowseUnion(input: BrowseQueryInput): QueryFragment | null {
  const branches = [buildItemBranch(input), buildPassageBranch(input)].filter(
    (branch): branch is QueryFragment => branch !== null,
  );

  if (branches.length === 0) return null;

  return {
    sql: branches.map((branch) => branch.sql).join(' UNION ALL '),
    params: branches.flatMap((branch) => branch.params),
  };
}

export function buildBrowsePageQuery(
  input: BrowseQueryInput,
  page: BrowsePageRequest,
): BrowseQuery | null {
  const union = buildBrowseUnion(input);
  if (!union) return null;

  return {
    // kind + id tie-break keeps the ordering total, so paging cannot repeat or
    // skip a row when two entries share a level and sort_order.
    sql: `${union.sql} ORDER BY level ASC, sort_order ASC, kind ASC, id ASC LIMIT ? OFFSET ?`,
    params: [...union.params, page.limit, page.offset],
  };
}

export function buildBrowseCountQuery(input: BrowseQueryInput): BrowseQuery | null {
  const union = buildBrowseUnion(input);
  if (!union) return null;

  return {
    sql: `SELECT COUNT(*) AS count FROM (${union.sql})`,
    params: union.params,
  };
}

type BrowseRow = {
  kind: 'item' | 'passage';
  id: number | string;
  level: number;
  sort_order: number;
  item_type: ItemType | null;
  primary_form: string | null;
  meaning: string | null;
  reading: string | null;
  study_status: StudyStatus | null;
  srs_stage: SRSStageLabel | null;
  /** SQLite has no boolean: 1 / 0 on item rows, null on passage rows. */
  has_mnemonic: number | null;
  title: string | null;
  english_translation: string | null;
  summary_ja: string | null;
  summary_en: string | null;
};

function mapRow(
  row: BrowseRow,
  passageUnlock: ReadonlyMap<string, PassageUnlockStatus>,
): BrowseRowModel {
  const id = String(row.id);

  if (row.kind === 'passage') {
    const status = passageUnlock.get(id);
    // Fail closed when unlock status is missing (e.g. unlock map failed to
    // load): treat as locked rather than showing a false "open" chip.
    return {
      kind: 'passage',
      id,
      level: row.level,
      sortOrder: row.sort_order,
      title: row.title ?? '',
      summaryJa: row.summary_ja ?? null,
      // The full English translation is only a fallback for passages that have
      // no authored one-liner yet.
      summaryEn: row.summary_en ?? row.english_translation ?? null,
      locked: status ? !status.unlocked : true,
      itemsRemainingToUnlock: status?.itemsRemainingToUnlock ?? 0,
    };
  }

  // Item rows deliberately carry no lock or prerequisite field. Browse shows
  // every kanji, vocabulary and grammar point regardless of lesson eligibility
  // (FR67) — that is the BUG7 fix, and it is enforced by this shape.
  return {
    kind: 'item',
    id,
    level: row.level,
    sortOrder: row.sort_order,
    itemType: row.item_type as ItemType,
    primaryForm: row.primary_form ?? '',
    meaning: row.meaning ?? '',
    reading: row.reading ?? null,
    studyStatus: row.study_status ?? 'not_started',
    srsStage: row.srs_stage ?? null,
    hasMnemonic: row.has_mnemonic === 1,
  };
}

export function listBrowsePage(
  userDb: SQLiteDatabase,
  input: BrowseQueryInput,
  page: BrowsePageRequest,
): BrowseRowModel[] {
  const query = buildBrowsePageQuery(input, page);
  if (!query) return [];

  const rows = userDb.getAllSync<BrowseRow>(query.sql, ...query.params);
  return rows.map((row) => mapRow(row, input.passageUnlock));
}

export function countBrowse(userDb: SQLiteDatabase, input: BrowseQueryInput): number {
  const query = buildBrowseCountQuery(input);
  if (!query) return 0;

  const row = userDb.getFirstSync<{ count: number }>(query.sql, ...query.params);
  return row?.count ?? 0;
}

/**
 * Derived unlock status for every passage (FR68), reusing the Story 2.2 helper.
 * Passages with no linked items are reported unlocked — there is nothing to
 * study toward, so gating them would be a dead end.
 */
export function listPassageUnlockStates(
  curriculumDb: SQLiteDatabase,
  userDb: SQLiteDatabase,
): Map<string, PassageUnlockStatus> {
  const states = new Map<string, PassageUnlockStatus>();
  const passages = listAllPassages(curriculumDb);

  // Batched: one pass over each link table, then a single SRS read for the
  // union of linked ids — instead of two link queries plus one SRS query per
  // passage (the N+1 deferred from 2.2).
  const linkedByPassageId = getAllPassageLinkedItemIds(curriculumDb);
  const allLinkedIds = new Set<string>();
  for (const linkedIds of linkedByPassageId.values()) {
    for (const itemId of linkedIds) allLinkedIds.add(itemId);
  }

  const stageByItemId = new Map<string, SRSStageLabel>();
  for (const [itemId, state] of getSrsStatesForItems(userDb, [...allLinkedIds])) {
    stageByItemId.set(itemId, state.srsStageLabel);
  }
  const knownItemIds = listKnownItemIds(userDb, [...allLinkedIds]);

  for (const passage of passages) {
    const linkedIds = linkedByPassageId.get(passage.id) ?? [];

    // Empty-link policy (Story 3.2): a passage with no authored links is
    // surfaced as unlocked here so Browse never shows a padlock the learner
    // has no way to open. `computePassageUnlock` itself stays pure and reports
    // such a passage as locked with 0 remaining; Home readiness skips them.
    if (linkedIds.length === 0) {
      states.set(passage.id, {
        unlocked: true,
        linkedCount: 0,
        guruOrAboveCount: 0,
        coverage: 1,
        itemsRemainingToUnlock: 0,
      });
      continue;
    }

    states.set(passage.id, computePassageUnlock(linkedIds, stageByItemId, knownItemIds));
  }

  return states;
}

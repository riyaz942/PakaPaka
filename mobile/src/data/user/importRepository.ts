import type { SQLiteDatabase } from 'expo-sqlite';

import type { ImportPreview, ImportSummary, MappedImportItem } from '@/core/import/import.types';
import { mapAnkiCards } from '@/core/import/ankiMapper';
import { mapBunproGrammarItems } from '@/core/import/bunproMapper';
import {
  mapWaniKaniAssignments,
  matchWaniKaniSubjects,
  type CurriculumItemForm,
} from '@/core/import/wanikaniMapper';
import { getExternalIdMappings } from '@/data/curriculum/externalIdMappingRepository';
import {
  cleanupAnkiImportFile,
  readAnkiApkgFile,
  type AnkiFileReaderDeps,
} from '@/data/import/ankiFileReader';
import { fetchBunproGrammarProgress, type BunproClientDeps } from '@/data/import/bunproClient';
import { WaniKaniClient, type WaniKaniClientDeps } from '@/data/import/wanikaniClient';
import { discardImportCredential, getImportCredential } from '@/data/user/credentialStore';
import { setStudyStatus } from '@/data/user/itemStudyStatusRepository';
import type { AppError, Result } from '@/types/result.types';

const BUNPRO_PARTIAL_IMPORT_WARNING =
  'Imported partial Bunpro progress. Some SRS levels were unavailable, so higher-level or burned grammar may be missing. You can retry later or mark grammar manually.';

type PersistMappedImportOptions = {
  onBeforeInsert?: (item: MappedImportItem, index: number) => void;
};

function parseItemId(itemId: string): number {
  const parsed = Number(itemId);
  if (!Number.isInteger(parsed) || parsed <= 0) {
    throw new Error(`Invalid item id: ${itemId}`);
  }
  return parsed;
}

export function persistMappedImportItems(
  userDb: SQLiteDatabase,
  mapped: MappedImportItem[],
  summary: ImportSummary,
  options: PersistMappedImportOptions = {},
): Result<void, AppError> {
  try {
    const updatedAt = new Date().toISOString();

    userDb.withTransactionSync(() => {
      for (const [index, item] of mapped.entries()) {
        options.onBeforeInsert?.(item, index);

        userDb.runSync(
          `INSERT INTO srs_states (
             item_id, stability, difficulty, due_date, fsrs_state,
             reps, lapses, learning_steps, is_burned, srs_stage_label, last_reviewed_at, updated_at
           ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, NULL, ?)
           ON CONFLICT(item_id) DO UPDATE SET
             stability = excluded.stability,
             difficulty = excluded.difficulty,
             due_date = excluded.due_date,
             fsrs_state = excluded.fsrs_state,
             reps = excluded.reps,
             lapses = excluded.lapses,
             learning_steps = excluded.learning_steps,
             is_burned = excluded.is_burned,
             srs_stage_label = excluded.srs_stage_label,
             last_reviewed_at = excluded.last_reviewed_at,
             updated_at = excluded.updated_at`,
          parseItemId(item.itemId),
          item.fsrsState.stability,
          item.fsrsState.difficulty,
          item.fsrsState.dueDate,
          item.fsrsState.state,
          item.fsrsState.reps,
          item.fsrsState.lapses,
          item.fsrsState.learningSteps,
          item.fsrsState.isBurned ? 1 : 0,
          item.fsrsState.srsStageLabel,
          updatedAt,
        );

        // Not bulkSetStudyStatusKnown: it opens its own transaction, and SQLite cannot nest one.
        setStudyStatus(userDb, item.itemId, item.fsrsState.isBurned ? 'known' : 'in_progress');
      }

      userDb.runSync(
        `INSERT INTO import_metadata (source, imported_at, mapped_count, unmatched_count)
         VALUES (?, ?, ?, ?)`,
        summary.source,
        updatedAt,
        summary.mappedCount,
        summary.unmatchedCount,
      );
    });

    return { ok: true, value: undefined };
  } catch (cause) {
    return {
      ok: false,
      error: {
        code: 'import_persist_failed',
        message: 'Failed to persist imported progress',
        userMessage: 'Import could not be saved. Your previous progress was not changed.',
        cause,
      },
    };
  }
}

/** The WaniKani key is used for this call only and is never stored. */
export async function previewWaniKaniImport(
  curriculumDb: SQLiteDatabase,
  apiKey: string,
  deps: WaniKaniClientDeps = {},
): Promise<Result<ImportPreview, AppError>> {
  const client = new WaniKaniClient(apiKey.trim(), deps);
  const assignmentsResult = await client.fetchAllAssignments();
  if (!assignmentsResult.ok) {
    return assignmentsResult;
  }

  // Unstarted assignments are skipped by the mapper, so their subjects are not fetched.
  const startedSubjectIds = assignmentsResult.value
    .filter((assignment) => assignment.srs_stage > 0)
    .map((assignment) => assignment.subject_id);
  const subjectsResult = await client.fetchSubjects(startedSubjectIds);
  if (!subjectsResult.ok) {
    return subjectsResult;
  }

  const items = curriculumDb.getAllSync<CurriculumItemForm>(
    'SELECT id, item_type, primary_form FROM items ORDER BY id',
  );
  const mappingLookup = matchWaniKaniSubjects(subjectsResult.value, items);
  const mapResult = mapWaniKaniAssignments(assignmentsResult.value, mappingLookup);

  return {
    ok: true,
    value: {
      source: 'wanikani',
      mapped: mapResult.mapped,
      unmatched: mapResult.unmatched,
      summary: mapResult.summary,
    },
  };
}

export async function previewBunproImport(
  curriculumDb: SQLiteDatabase,
  deps: BunproClientDeps = {},
): Promise<Result<ImportPreview, AppError>> {
  const credentialResult = await getImportCredential('bunpro');
  if (!credentialResult.ok) {
    return credentialResult;
  }

  if (!credentialResult.value) {
    return {
      ok: false,
      error: {
        code: 'import_credential_missing',
        message: 'Bunpro frontend token is not stored',
        userMessage: 'Add your Bunpro frontend token before importing.',
      },
    };
  }

  const grammarResult = await fetchBunproGrammarProgress(credentialResult.value, deps);
  if (!grammarResult.ok) {
    return grammarResult;
  }

  const { items, unavailableLevelCount } = grammarResult.value;
  const externalIds = items.map((item) => item.grammarPointId);
  const mappingLookup = getExternalIdMappings(curriculumDb, 'bunpro', externalIds);
  const mapResult = mapBunproGrammarItems(items, mappingLookup);

  if (unavailableLevelCount > 0) {
    mapResult.summary.warningMessage = BUNPRO_PARTIAL_IMPORT_WARNING;
  }

  return {
    ok: true,
    value: {
      source: 'bunpro',
      mapped: mapResult.mapped,
      unmatched: mapResult.unmatched,
      summary: mapResult.summary,
    },
  };
}

export async function previewAnkiImport(
  curriculumDb: SQLiteDatabase,
  filePath: string,
  deps: AnkiFileReaderDeps = {},
): Promise<Result<ImportPreview, AppError>> {
  const parseResult = await readAnkiApkgFile(filePath, deps);
  if (!parseResult.ok) {
    await cleanupAnkiImportFile(filePath, deps);
    return parseResult;
  }

  const externalIds = parseResult.value.notes.map((note) => note.sfld);
  const mappingLookup = getExternalIdMappings(curriculumDb, 'anki', externalIds);
  const mapResult = mapAnkiCards(parseResult.value, mappingLookup);

  await cleanupAnkiImportFile(filePath, deps);

  return {
    ok: true,
    value: {
      source: 'anki',
      mapped: mapResult.mapped,
      unmatched: mapResult.unmatched,
      summary: mapResult.summary,
    },
  };
}

export function confirmImport(
  userDb: SQLiteDatabase,
  preview: ImportPreview,
): Result<void, AppError> {
  return persistMappedImportItems(userDb, preview.mapped, preview.summary);
}

export async function confirmCredentialedImport(
  userDb: SQLiteDatabase,
  preview: ImportPreview,
): Promise<Result<void, AppError>> {
  const persistResult = confirmImport(userDb, preview);
  if (!persistResult.ok) {
    return persistResult;
  }

  if (preview.source === 'bunpro') {
    return discardImportCredential(preview.source);
  }

  return { ok: true, value: undefined };
}

export async function runWaniKaniImport(
  userDb: SQLiteDatabase,
  curriculumDb: SQLiteDatabase,
  apiKey: string,
  deps: WaniKaniClientDeps = {},
): Promise<Result<ImportSummary, AppError>> {
  const previewResult = await previewWaniKaniImport(curriculumDb, apiKey, deps);
  if (!previewResult.ok) {
    return previewResult;
  }

  const confirmResult = await confirmCredentialedImport(userDb, previewResult.value);
  if (!confirmResult.ok) {
    return confirmResult;
  }

  return { ok: true, value: previewResult.value.summary };
}

export async function runBunproImport(
  userDb: SQLiteDatabase,
  curriculumDb: SQLiteDatabase,
  deps: BunproClientDeps = {},
): Promise<Result<ImportSummary, AppError>> {
  const previewResult = await previewBunproImport(curriculumDb, deps);
  if (!previewResult.ok) {
    return previewResult;
  }

  const confirmResult = await confirmCredentialedImport(userDb, previewResult.value);
  if (!confirmResult.ok) {
    return confirmResult;
  }

  return { ok: true, value: previewResult.value.summary };
}

export async function runAnkiImport(
  userDb: SQLiteDatabase,
  curriculumDb: SQLiteDatabase,
  filePath: string,
  deps: AnkiFileReaderDeps = {},
): Promise<Result<ImportSummary, AppError>> {
  const previewResult = await previewAnkiImport(curriculumDb, filePath, deps);
  if (!previewResult.ok) {
    return previewResult;
  }

  const persistResult = confirmImport(userDb, previewResult.value);
  if (!persistResult.ok) {
    return persistResult;
  }

  return { ok: true, value: previewResult.value.summary };
}

export function countSrsStates(userDb: SQLiteDatabase): number {
  const row = userDb.getFirstSync<{ count: number }>('SELECT COUNT(*) AS count FROM srs_states');
  return row?.count ?? 0;
}

export function countImportMetadataRows(userDb: SQLiteDatabase): number {
  const row = userDb.getFirstSync<{ count: number }>(
    'SELECT COUNT(*) AS count FROM import_metadata',
  );
  return row?.count ?? 0;
}

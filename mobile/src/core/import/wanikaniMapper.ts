import { convertWaniKaniStageToFsrs } from '@/core/import/fsrsConverter';
import type {
  ImportSummary,
  MappedImportItem,
  UnmatchedImportItem,
  WaniKaniAssignment,
  WaniKaniMapResult,
  WaniKaniSubject,
} from '@/core/import/import.types';

const ITEM_TYPE_BY_WANIKANI_OBJECT: Record<string, string> = {
  radical: 'radical',
  kanji: 'kanji',
  vocabulary: 'vocabulary',
  kana_vocabulary: 'vocabulary',
};

export type CurriculumItemForm = { id: number | string; item_type: string; primary_form: string };

/**
 * WaniKani subject id → curriculum item id, matched on item type + characters.
 * Image-only radicals (no characters) and forms the curriculum does not teach stay unmatched.
 * shortcut: a form taught twice (七 しち / なな) maps to the first item only; map to all if users ask.
 */
export function matchWaniKaniSubjects(
  subjects: WaniKaniSubject[],
  items: CurriculumItemForm[],
): Map<string, string> {
  const itemIdByForm = new Map<string, string>();
  for (const item of items) {
    const key = `${item.item_type}:${item.primary_form}`;
    if (!itemIdByForm.has(key)) {
      itemIdByForm.set(key, String(item.id));
    }
  }

  const result = new Map<string, string>();
  for (const subject of subjects) {
    const itemType = ITEM_TYPE_BY_WANIKANI_OBJECT[subject.object];
    if (!itemType || !subject.characters) {
      continue;
    }
    const itemId = itemIdByForm.get(`${itemType}:${subject.characters}`);
    if (itemId) {
      result.set(String(subject.id), itemId);
    }
  }
  return result;
}

function isValidAssignment(value: unknown): value is WaniKaniAssignment {
  if (!value || typeof value !== 'object') {
    return false;
  }

  const record = value as Record<string, unknown>;
  return (
    typeof record.subject_id === 'number' &&
    typeof record.srs_stage === 'number' &&
    (record.burned_at === null || typeof record.burned_at === 'string')
  );
}

export function mapWaniKaniAssignments(
  assignments: unknown[],
  externalIdToItemId: Map<string, string>,
  now: Date = new Date(),
): WaniKaniMapResult {
  const mapped: MappedImportItem[] = [];
  const unmatched: UnmatchedImportItem[] = [];
  let burnedCount = 0;
  let apprenticeCount = 0;

  for (const assignment of assignments) {
    if (!isValidAssignment(assignment)) {
      continue;
    }

    if (assignment.srs_stage <= 0) {
      continue;
    }

    const fsrsState = convertWaniKaniStageToFsrs(assignment.srs_stage, now);
    if (!fsrsState) {
      continue;
    }

    const externalId = String(assignment.subject_id);
    const itemId = externalIdToItemId.get(externalId);

    if (itemId) {
      mapped.push({
        itemId,
        externalId,
        srsStage: assignment.srs_stage,
        srsStageName: fsrsState.srsStageLabel,
        fsrsState,
      });

      if (fsrsState.isBurned) {
        burnedCount += 1;
      } else if (assignment.srs_stage <= 4) {
        apprenticeCount += 1;
      }
    } else {
      unmatched.push({
        externalId,
        srsStage: assignment.srs_stage,
        srsStageName: fsrsState.srsStageLabel,
      });
    }
  }

  const summary: ImportSummary = {
    source: 'wanikani',
    mappedCount: mapped.length,
    unmatchedCount: unmatched.length,
    burnedCount,
    apprenticeCount,
  };

  return { mapped, unmatched, summary };
}

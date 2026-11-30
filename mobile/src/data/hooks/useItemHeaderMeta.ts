import { useMemo } from 'react';

import { jlptLabelForLevel } from '@/core/level/jlptLabel';
import type { SRSStageLabel } from '@/core/srs/srs.types';
import { getItemById } from '@/data/curriculum/itemRepository';
import type { ItemType } from '@/data/curriculum/itemRepository';
import { getJlptEquivalence } from '@/data/curriculum/levelRepository';
import { useDatabase } from '@/data/hooks/useDatabase';
import { getSrsState } from '@/data/user/srsStateRepository';

export type ItemHeaderMeta = {
  itemType: ItemType | null;
  level: number | null;
  /** Display text for the level's JLPT range ("N5 range", "Beyond N4"). `null` while `level` is. */
  jlptLabel: string | null;
  /** `null` until the item has an SRS row — i.e. it has never been taught. */
  srsStage: SRSStageLabel | null;
};

/**
 * The facts the detail header bar needs — type badge, level with its JLPT range, and SRS stage pill.
 *
 * Read here rather than lifted out of `useItemDetail` because the bar sits
 * outside the scroll, above `ItemDetailBody`, on both detail surfaces. Two
 * primary-key lookups (and the small JLPT table) against already-open handles is cheaper than threading
 * the whole detail result through two screens. Display only: neither value
 * feeds selection, ordering or scheduling.
 */
export function useItemHeaderMeta(itemId: string | null): ItemHeaderMeta {
  const { curriculumDb, userDb } = useDatabase();

  return useMemo(() => {
    if (!itemId) {
      return { itemType: null, level: null, jlptLabel: null, srsStage: null };
    }
    const item = getItemById(curriculumDb, itemId);
    const level = item?.level ?? null;
    return {
      itemType: item?.itemType ?? null,
      level,
      jlptLabel:
        level === null ? null : jlptLabelForLevel(getJlptEquivalence(curriculumDb), level),
      srsStage: getSrsState(userDb, itemId)?.srsStageLabel ?? null,
    };
  }, [curriculumDb, userDb, itemId]);
}

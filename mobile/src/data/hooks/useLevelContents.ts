import { useMemo } from 'react';

import {
  type CurriculumListItem,
  type ItemType,
  listItemsByLevelAndType,
} from '@/data/curriculum/itemRepository';
import { listPassagesByLevel, type PassageListItem } from '@/data/curriculum/passageRepository';
import { useDatabase } from '@/data/hooks/useDatabase';

const ITEM_TYPES: ItemType[] = ['radical', 'kanji', 'vocabulary', 'grammar'];

type LevelContents = {
  itemsByType: Record<ItemType, CurriculumListItem[]>;
  passages: PassageListItem[];
  isLoading: boolean;
};

function emptyContents(): LevelContents {
  return {
    itemsByType: { radical: [], kanji: [], vocabulary: [], grammar: [] },
    passages: [],
    isLoading: false,
  };
}

/**
 * The items and passages of one level, for the level detail screen. The reads are synchronous, so
 * `isLoading` is always false; it stays in the result so the screen's loading rule is uniform.
 * A null level, or a failed read, gives empty lists.
 */
export function useLevelContents(level: number | null): LevelContents {
  const { curriculumDb } = useDatabase();

  return useMemo(() => {
    if (level === null) return emptyContents();
    try {
      const contents = emptyContents();
      for (const itemType of ITEM_TYPES) {
        contents.itemsByType[itemType] = listItemsByLevelAndType(curriculumDb, level, itemType);
      }
      contents.passages = listPassagesByLevel(curriculumDb, level);
      return contents;
    } catch {
      return emptyContents();
    }
  }, [curriculumDb, level]);
}

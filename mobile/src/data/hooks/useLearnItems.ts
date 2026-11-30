import { useEffect, useState } from 'react';

import {
  listItemsByLevelAndType,
  type CurriculumListItem,
  type ItemType,
} from '@/data/curriculum/itemRepository';
import { useDatabase } from '@/data/hooks/useDatabase';

export function useLearnItems(
  level: number | null,
  itemType: ItemType,
): { items: CurriculumListItem[]; loading: boolean } {
  const { curriculumDb } = useDatabase();
  const [items, setItems] = useState<CurriculumListItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (level === null) {
      setItems([]);
      setLoading(false);
      return;
    }

    setLoading(true);
    const nextItems = listItemsByLevelAndType(curriculumDb, level, itemType);
    setItems(nextItems);
    setLoading(false);
  }, [curriculumDb, level, itemType]);

  return { items, loading };
}

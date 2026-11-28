import { useEffect, useState } from 'react';

import type { ItemType } from '@/data/curriculum/itemRepository';
import { countItemsByLevel } from '@/data/curriculum/levelRepository';
import { useDatabase } from '@/data/hooks/useDatabase';

export function useItemCountsByLevel(
  level: number | null,
): { counts: Record<ItemType, number>; loading: boolean } {
  const { curriculumDb } = useDatabase();
  const [counts, setCounts] = useState<Record<ItemType, number>>({
    radical: 0,
    kanji: 0,
    vocabulary: 0,
    grammar: 0,
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (level === null) {
      setCounts({ radical: 0, kanji: 0, vocabulary: 0, grammar: 0 });
      setLoading(false);
      return;
    }

    setLoading(true);
    setCounts(
      countItemsByLevel(curriculumDb).get(level) ?? {
        radical: 0,
        kanji: 0,
        vocabulary: 0,
        grammar: 0,
      },
    );
    setLoading(false);
  }, [curriculumDb, level]);

  return { counts, loading };
}

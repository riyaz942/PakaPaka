import { useEffect, useState } from 'react';

import {
  listPassagesByLevel,
  type PassageListItem,
} from '@/data/curriculum/passageRepository';
import { useDatabase } from '@/data/hooks/useDatabase';

export function usePassagesByLevel(
  level: number | null,
): { passages: PassageListItem[]; loading: boolean } {
  const { curriculumDb } = useDatabase();
  const [passages, setPassages] = useState<PassageListItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (level === null) {
      setPassages([]);
      setLoading(false);
      return;
    }

    setLoading(true);
    const nextPassages = listPassagesByLevel(curriculumDb, level);
    setPassages(nextPassages);
    setLoading(false);
  }, [curriculumDb, level]);

  return { passages, loading };
}

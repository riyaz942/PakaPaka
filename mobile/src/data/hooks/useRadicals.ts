import { useMemo } from 'react';

import { listRadicalsByLevel } from '@/data/curriculum/radicalRepository';
import { useDatabase } from '@/data/hooks/useDatabase';

export function useRadicals(level = 1) {
  const { curriculumDb } = useDatabase();

  return useMemo(
    () => listRadicalsByLevel(curriculumDb, level),
    [curriculumDb, level],
  );
}

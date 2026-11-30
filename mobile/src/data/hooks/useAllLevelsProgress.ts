import { useCallback, useEffect, useState } from 'react';

import {
  getJlptEquivalence,
  getMaxLevel,
  type JlptEquivalenceRow,
} from '@/data/curriculum/levelRepository';
import { listPassagesByLevel } from '@/data/curriculum/passageRepository';
import { useDatabase } from '@/data/hooks/useDatabase';
import {
  computeItemCategoryProgress,
  type CategoryProgress,
  type ItemProgressCategory,
} from '@/data/hooks/levelProgressShared';
import { countPassagesWithResultsByIds } from '@/data/user/passagePracticeRepository';
import { getActiveLevel, getCompletedLevels } from '@/data/user/preferencesRepository';
import type { AppError } from '@/types/result.types';

export type LevelProgressCategory = ItemProgressCategory | 'passage';

export type LevelProgressSummary = {
  level: number;
  perCategory: Record<LevelProgressCategory, CategoryProgress>;
  overallPercent: number;
};

type UseAllLevelsProgressResult = {
  levels: LevelProgressSummary[];
  activeLevel: number | null;
  completedLevels: ReadonlySet<number>;
  /** Display only, for `jlptLabelForLevel`. */
  jlptRows: JlptEquivalenceRow[];
  isLoading: boolean;
  error: AppError | null;
  refetch: () => void;
};

const ITEM_CATEGORIES: ItemProgressCategory[] = ['radical', 'kanji', 'vocabulary', 'grammar'];

const NO_LEVELS: ReadonlySet<number> = new Set();

export function useAllLevelsProgress(): UseAllLevelsProgressResult {
  const { curriculumDb, userDb } = useDatabase();
  const [levels, setLevels] = useState<LevelProgressSummary[]>([]);
  const [activeLevel, setActiveLevel] = useState<number | null>(null);
  const [completedLevels, setCompletedLevels] = useState<ReadonlySet<number>>(NO_LEVELS);
  const [jlptRows, setJlptRows] = useState<JlptEquivalenceRow[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<AppError | null>(null);
  const [fetchCount, setFetchCount] = useState(0);

  useEffect(() => {
    setIsLoading(true);
    setError(null);

    try {
      const maxLevel = getMaxLevel(curriculumDb);
      const nextLevels: LevelProgressSummary[] = [];

      for (let level = 1; level <= maxLevel; level++) {
        const itemCategories = computeItemCategoryProgress(curriculumDb, userDb, level, ITEM_CATEGORIES);
        const passages = listPassagesByLevel(curriculumDb, level);
        const passageStarted = countPassagesWithResultsByIds(
          userDb,
          passages.map((passage) => passage.id),
        );

        const perCategory: Record<LevelProgressCategory, CategoryProgress> = {
          ...itemCategories,
          passage: { started: passageStarted, total: passages.length },
        };

        let sumStarted = 0;
        let sumTotal = 0;
        for (const category of Object.values(perCategory)) {
          sumStarted += category.started;
          sumTotal += category.total;
        }

        nextLevels.push({
          level,
          perCategory,
          overallPercent: sumTotal > 0 ? Math.round((100 * sumStarted) / sumTotal) : 0,
        });
      }

      setLevels(nextLevels);
      // A missing active level reads as 1, as in the level gate (Task 13).
      setActiveLevel(getActiveLevel(userDb) ?? 1);
      setCompletedLevels(new Set(getCompletedLevels(userDb)));
      setJlptRows(getJlptEquivalence(curriculumDb));
    } catch (cause) {
      setLevels([]);
      setActiveLevel(null);
      setCompletedLevels(NO_LEVELS);
      setJlptRows([]);
      setError({
        code: 'all_levels_progress_load_failed',
        message: 'Failed to load levels progress',
        cause,
      });
    } finally {
      setIsLoading(false);
    }
  }, [curriculumDb, userDb, fetchCount]);

  const refetch = useCallback(() => {
    setFetchCount((current) => current + 1);
  }, []);

  return {
    levels,
    activeLevel,
    completedLevels,
    jlptRows,
    isLoading,
    error,
    refetch,
  };
}

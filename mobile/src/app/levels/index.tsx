import { useFocusEffect, useLocalSearchParams } from 'expo-router';
import { useCallback, useRef } from 'react';
import { ScrollView, Text, View } from 'react-native';

import { ScreenHeader } from '@/components/common/ScreenHeader';
import { LevelOverviewCard } from '@/components/engagement';
import { MaxContentWidth } from '@/constants/theme';
import { jlptLabelForLevel } from '@/core/level/jlptLabel';
import { levelState } from '@/core/level/levelState';
import { useAllLevelsProgress } from '@/data/hooks/useAllLevelsProgress';
import { useDatabase } from '@/data/hooks/useDatabase';
import { pickActiveLevel } from '@/data/level/levelGate';
import { useSync } from '@/providers/SyncProvider';

function firstParam(value: string | string[] | undefined): string | null {
  if (Array.isArray(value)) return value[0] ?? null;
  return value ?? null;
}

function seededLevelFromParams(level: string | string[] | undefined): number | null {
  const value = Number(firstParam(level));
  return Number.isInteger(value) && value >= 1 ? value : null;
}

export default function LevelsScreen() {
  const { curriculumDb, userDb } = useDatabase();
  const params = useLocalSearchParams<{ level?: string | string[] }>();
  const seededLevel = seededLevelFromParams(params.level);
  const { levels, activeLevel, completedLevels, jlptRows, isLoading, refetch } =
    useAllLevelsProgress();
  const { appliedVersion } = useSync();
  const scrollRef = useRef<ScrollView>(null);
  const rowOffsetsRef = useRef<Partial<Record<number, number>>>({});
  const scrolledRef = useRef(false);

  useFocusEffect(
    useCallback(() => {
      refetch();
    // eslint-disable-next-line react-hooks/exhaustive-deps -- appliedVersion is an explicit reload trigger
    }, [refetch, appliedVersion]),
  );

  const handlePick = useCallback(
    (level: number) => {
      // A completed level is `level_not_pickable`; its row is disabled, so this is a no-op then.
      const result = pickActiveLevel(curriculumDb, userDb, level);
      if (result.ok) refetch();
    },
    [curriculumDb, userDb, refetch],
  );

  const initialLevel = seededLevel ?? activeLevel;

  const maybeScrollToInitialLevel = useCallback(() => {
    if (scrolledRef.current || isLoading || initialLevel === null) return;
    const y = rowOffsetsRef.current[initialLevel];
    if (y === undefined) return;
    scrolledRef.current = true;
    scrollRef.current?.scrollTo({ y, animated: false });
  }, [isLoading, initialLevel]);

  return (
    <View className="flex-1 bg-background">
      <ScreenHeader title="Levels" backAccessibilityLabel="Back to Home" backTestID="levels-back" />
      <View className="flex-1" style={{ alignSelf: 'center', maxWidth: MaxContentWidth, width: '100%' }}>
        <ScrollView
          ref={scrollRef}
          contentContainerClassName="gap-space-md px-space-lg pb-space-xl pt-space-md">
          <Text className="text-caption font-ui-medium text-muted">
            Pick a level that is not complete. Completed levels stay completed.
          </Text>
          {levels.map((summary) => (
            <View
              key={summary.level}
              onLayout={(event) => {
                rowOffsetsRef.current[summary.level] = event.nativeEvent.layout.y;
                maybeScrollToInitialLevel();
              }}>
              <LevelOverviewCard
                level={summary.level}
                jlptLabel={jlptLabelForLevel(jlptRows, summary.level)}
                state={levelState(summary.level, activeLevel ?? 1, completedLevels)}
                perCategory={summary.perCategory}
                overallPercent={summary.overallPercent}
                onPick={handlePick}
                testID={`levels-card-${summary.level}`}
              />
            </View>
          ))}
        </ScrollView>
      </View>
    </View>
  );
}

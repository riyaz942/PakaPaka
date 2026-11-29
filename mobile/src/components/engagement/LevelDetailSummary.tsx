import { Pressable, Text, View } from 'react-native';

import type { LevelState } from '@/core/level/levelState';
import type { CategoryProgress } from '@/data/hooks/levelProgressShared';
import type { LevelProgressCategory } from '@/data/hooks/useAllLevelsProgress';
import { cn } from '@/utils/cn';

import {
  LEVEL_CATEGORY_DOTS,
  LEVEL_CATEGORY_LABELS,
  LEVEL_CATEGORY_ORDER,
  LEVEL_STATE_BADGES,
  LEVEL_STATE_LABELS,
} from './levelCategories';

type LevelDetailSummaryProps = {
  level: number;
  /** Display only, from `jlptLabelForLevel`. */
  jlptLabel: string;
  state: LevelState;
  perCategory: Record<LevelProgressCategory, CategoryProgress>;
  overallPercent: number;
  /** Given only when the level can be picked (not completed, not already active). */
  onMakeActive?: () => void;
  testID?: string;
};

/** The top of the level detail screen: state, percent, the five counts and "Make active". */
export function LevelDetailSummary({
  level,
  jlptLabel,
  state,
  perCategory,
  overallPercent,
  onMakeActive,
  testID,
}: LevelDetailSummaryProps) {
  const clamped = Math.min(100, Math.max(0, overallPercent));
  const badge = LEVEL_STATE_BADGES[state];

  return (
    <View
      testID={testID}
      accessibilityLabel={`Level ${level}, ${jlptLabel}, ${LEVEL_STATE_LABELS[state].toLowerCase()}. ${clamped} percent.`}
      className="gap-space-sm rounded-radius-lg border border-border bg-surface p-space-md shadow-e1">
      <View className="flex-row items-center justify-between">
        <View className={cn('rounded-radius-full px-space-sm py-[2px]', badge.container)}>
          <Text className={cn('text-caption font-ui-bold', badge.text)}>
            {LEVEL_STATE_LABELS[state]}
          </Text>
        </View>
        <Text className="text-body-sm font-ui-extrabold text-brand-text">{`${clamped}%`}</Text>
      </View>

      <View
        accessibilityRole="progressbar"
        accessibilityLabel={`Level ${level} progress ${clamped} percent`}
        accessibilityValue={{ min: 0, max: 100, now: clamped }}
        className="h-2 overflow-hidden rounded-radius-full bg-surface-elevated">
        <View className="h-full rounded-radius-full bg-brand-500" style={{ width: `${clamped}%` }} />
      </View>

      <View className="gap-y-space-xs">
        {LEVEL_CATEGORY_ORDER.map((category) => (
          <View
            key={category}
            accessibilityRole="text"
            accessibilityLabel={`${LEVEL_CATEGORY_LABELS[category]}: ${perCategory[category].started} of ${perCategory[category].total}`}
            className="flex-row items-center justify-between">
            <View className="flex-row items-center gap-space-xs">
              <View className={`h-[7px] w-[7px] rounded-radius-full ${LEVEL_CATEGORY_DOTS[category]}`} />
              <Text className="text-caption font-ui-semibold text-secondary">
                {LEVEL_CATEGORY_LABELS[category]}
              </Text>
            </View>
            <Text className="text-caption font-ui-semibold text-muted">
              {`${perCategory[category].started}/${perCategory[category].total}`}
            </Text>
          </View>
        ))}
      </View>

      {onMakeActive ? (
        <Pressable
          accessibilityRole="button"
          accessibilityLabel="Make active"
          accessibilityHint="Makes this your active level"
          onPress={onMakeActive}
          testID="level-detail-make-active"
          className="mt-space-xs min-h-[44px] items-center justify-center rounded-radius-md bg-brand-500 px-space-md">
          <Text className="text-body-sm font-ui-bold text-on-primary">Make active</Text>
        </Pressable>
      ) : null}
    </View>
  );
}

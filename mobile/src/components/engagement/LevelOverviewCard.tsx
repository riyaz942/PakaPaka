import { Pressable, Text, View } from 'react-native';

import type { LevelState } from '@/core/level/levelState';
import type { CategoryProgress } from '@/data/hooks/levelProgressShared';
import type { LevelProgressCategory } from '@/data/hooks/useAllLevelsProgress';
import { cn } from '@/utils/cn';

import { LEVEL_CATEGORY_DOTS, LEVEL_CATEGORY_LABELS, LEVEL_CATEGORY_ORDER } from './levelCategories';

type LevelOverviewCardProps = {
  level: number;
  /** Display only, from `jlptLabelForLevel`. */
  jlptLabel: string;
  state: LevelState;
  perCategory: Record<LevelProgressCategory, CategoryProgress>;
  overallPercent: number;
  onOpen: (level: number) => void;
  testID?: string;
};

const STATE_LABELS: Record<LevelState, string> = {
  active: 'Active',
  completed: 'Completed',
  skipped: 'Skipped',
  not_started: 'Not started',
};

const STATE_BADGES: Record<LevelState, { container: string; text: string }> = {
  active: { container: 'bg-brand-500', text: 'text-on-primary' },
  completed: { container: 'bg-feedback-correct-soft', text: 'text-feedback-correct-deep' },
  skipped: { container: 'bg-surface-elevated', text: 'text-secondary' },
  not_started: { container: 'bg-surface-elevated', text: 'text-faint' },
};

function progressSummary(
  level: number,
  perCategory: Record<LevelProgressCategory, CategoryProgress>,
  overallPercent: number,
): string {
  const parts = LEVEL_CATEGORY_ORDER.map(
    (category) =>
      `${LEVEL_CATEGORY_LABELS[category]} ${perCategory[category].started} of ${perCategory[category].total}`,
  );
  return `Level ${level} progress ${overallPercent} percent. ${parts.join(', ')}`;
}

/** One row of the Levels screen: the level's state and progress. Pressing it opens the level. */
export function LevelOverviewCard({
  level,
  jlptLabel,
  state,
  perCategory,
  overallPercent,
  onOpen,
  testID,
}: LevelOverviewCardProps) {
  const clamped = Math.min(100, Math.max(0, overallPercent));
  const badge = STATE_BADGES[state];

  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel={`Level ${level}, ${jlptLabel}, ${STATE_LABELS[state].toLowerCase()}. ${clamped} percent.`}
      accessibilityHint="Opens this level"
      onPress={() => onOpen(level)}
      testID={testID}
      className={cn(
        'rounded-radius-lg border bg-surface p-space-md shadow-e1',
        state === 'active' ? 'border-2 border-brand-500' : 'border-border',
      )}>
      <View className="flex-row items-center justify-between">
        <View className="flex-row items-center gap-space-xs">
          <Text className="text-body font-ui-extrabold text-primary">{`Level ${level} · ${jlptLabel}`}</Text>
          <View className={cn('rounded-radius-full px-space-sm py-[2px]', badge.container)}>
            <Text className={cn('text-caption font-ui-bold', badge.text)}>{STATE_LABELS[state]}</Text>
          </View>
        </View>
        <Text className="text-body-sm font-ui-extrabold text-brand-text">{`${clamped}%`}</Text>
      </View>

      <View
        accessibilityRole="progressbar"
        accessibilityLabel={progressSummary(level, perCategory, clamped)}
        accessibilityValue={{ min: 0, max: 100, now: clamped }}
        className="mt-space-sm h-2 overflow-hidden rounded-radius-full bg-surface-elevated">
        <View className="h-full rounded-radius-full bg-brand-500" style={{ width: `${clamped}%` }} />
      </View>

      <View className="mt-space-sm gap-y-space-xs">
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
    </Pressable>
  );
}

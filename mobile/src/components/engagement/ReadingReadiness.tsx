import { Text, View } from 'react-native';

import { PressableScale } from '@/components/common/PressableScale';
import { ProgressFill } from '@/components/common/ProgressFill';

import type { ReadingReadinessTarget } from '@/data/hooks/useReadingReadiness';

type ReadingReadinessProps = {
  target: ReadingReadinessTarget;
  onPress: () => void;
};

/**
 * Reading readiness (FR60): frames locked passages as a destination the
 * learner is approaching — never a dead end or a shame wall.
 *
 * A plain surface card; the passage slate shows only in the label dot and the
 * progress fill, so it does not compete with the Review card's jade.
 */
export function ReadingReadiness({ target, onPress }: ReadingReadinessProps) {
  const headline = target.noProgressYet
    ? 'Your first passage unlocks as you learn'
    : `${target.title} is ${target.itemsRemainingToUnlock} ${
        target.itemsRemainingToUnlock === 1 ? 'item' : 'items'
      } away`;
  const subtitle = target.noProgressYet
    ? 'Passages open from the words you study'
    : 'Get these to Guru and the passage opens up';
  const coveragePercent = Math.min(100, Math.max(0, Math.round(target.coverage * 100)));

  return (
    <PressableScale
      focusable
      accessibilityRole="button"
      accessibilityLabel={`Reading readiness: ${headline}`}
      onPress={onPress}
      testID="reading-readiness"
      className="rounded-radius-lg border border-border bg-surface p-space-md shadow-e1">
      <View className="flex-row items-center gap-space-sm">
        <View className="h-2 w-2 rounded-radius-full bg-content-passage" />
        <Text className="text-caption font-ui-medium text-muted">Reading</Text>
      </View>
      <Text className="mt-space-sm text-body font-ui-semibold text-primary">{headline}</Text>
      <Text className="mt-space-xs text-body-sm font-ui-medium text-secondary">{subtitle}</Text>

      <View className="mt-space-sm h-2 overflow-hidden rounded-radius-full bg-surface-elevated">
        <ProgressFill
          testID="reading-readiness-progress"
          percent={coveragePercent}
          className="h-full rounded-radius-full bg-content-passage"
        />
      </View>
    </PressableScale>
  );
}

import React from 'react';
import { Pressable, Text, View } from 'react-native';

import { Icon } from '@/components/common/Icon';

type LessonSessionHeaderProps = {
  /** 1-based position of the item on screen. */
  current: number;
  total: number;
  onExitPress: () => void;
  exitAccessibilityLabel?: string;
  testID?: string;
};

/**
 * Lesson session header: close affordance, a jade progress bar (the content
 * colour stays on the glyph card), and the position counter. The whole strip is one
 * accessibility node so a screen reader reads "3 of 5" rather than walking a
 * decorative bar.
 */
export function LessonSessionHeader({
  current,
  total,
  onExitPress,
  exitAccessibilityLabel = 'End lesson',
  testID,
}: LessonSessionHeaderProps) {
  const fraction = total > 0 ? Math.min(Math.max(current / total, 0), 1) : 0;

  return (
    <View className="h-[56px] flex-row items-center gap-space-md px-space-md" testID={testID}>
      <Pressable
        accessibilityRole="button"
        accessibilityLabel={exitAccessibilityLabel}
        onPress={onExitPress}
        testID={testID ? `${testID}-exit` : undefined}
        className="min-h-[44px] min-w-[44px] items-center justify-center">
        <Icon name="close" size={22} strokeWidth={2} className="text-muted" />
      </Pressable>

      <View
        accessible
        accessibilityRole="progressbar"
        accessibilityLabel={`Lesson item ${current} of ${total}`}
        accessibilityValue={{ min: 0, max: total, now: current }}
        className="h-2 flex-1 overflow-hidden rounded-radius-full bg-surface-elevated">
        <View
          testID={testID ? `${testID}-fill` : undefined}
          style={{ width: `${fraction * 100}%` }}
          className="h-full rounded-radius-full bg-brand-500"
        />
      </View>

      <Text className="text-body-sm font-ui-medium tabular-nums text-muted">{`${current}/${total}`}</Text>
    </View>
  );
}

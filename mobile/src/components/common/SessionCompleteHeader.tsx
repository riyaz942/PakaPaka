import React from 'react';
import { Text, View } from 'react-native';
import Animated, { ZoomIn } from 'react-native-reanimated';

import { FadeSlideIn } from '@/components/common/FadeSlideIn';
import { Icon } from '@/components/common/Icon';
import { MascotCelebration, type MascotPose } from '@/components/common/MascotCelebration';
import { soft } from '@/constants/motion';
import { useReducedMotion } from '@/data/hooks/useReducedMotion';

type SessionCompleteHeaderProps = {
  title: string;
  /** The one-line tally under the title, e.g. "6 reviews · 4 min". */
  caption?: string;
  testID?: string;
  /** Alpi pose that replaces the check disc as the celebration. */
  mascot?: MascotPose;
};

/**
 * The jade check disc both session summaries open with (spec screen 13). The
 * disc is the celebration — it zooms in unless the learner asked for reduced
 * motion, and it never carries a number of its own.
 */
export function SessionCompleteHeader({ title, caption, testID, mascot }: SessionCompleteHeaderProps) {
  const { reducedMotion } = useReducedMotion();

  const disc = (
    <View
      testID="session-complete-disc"
      className="h-[72px] w-[72px] items-center justify-center rounded-radius-full bg-brand-600">
      <Icon name="correct" size={36} strokeWidth={2.6} className="text-on-primary" />
    </View>
  );

  return (
    <View className="items-center" testID={testID}>
      {mascot ? (
        <MascotCelebration pose={mascot} />
      ) : reducedMotion ? (
        disc
      ) : (
        <Animated.View entering={soft(ZoomIn)}>{disc}</Animated.View>
      )}

      <FadeSlideIn index={4} className="items-center">
        <Text
          accessibilityRole="header"
          className="mt-space-md text-center text-title-lg font-ui-semibold text-primary">
          {title}
        </Text>

        {caption ? (
          <Text className="mt-space-xs text-center text-caption font-ui-medium tabular-nums text-muted">
            {caption}
          </Text>
        ) : null}
      </FadeSlideIn>
    </View>
  );
}

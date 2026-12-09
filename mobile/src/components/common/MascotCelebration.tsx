import { Image } from 'expo-image';
import LottieView from 'lottie-react-native';
import React, { useEffect } from 'react';
import { View } from 'react-native';
import Animated, {
  Easing,
  useAnimatedStyle,
  useSharedValue,
  withDelay,
  withTiming,
} from 'react-native-reanimated';

import { useReducedMotion } from '@/data/hooks/useReducedMotion';
import '@/platform/lottieWasm';

export type MascotPose = 'goal-achieved' | 'review-complete';

const POSES = {
  'goal-achieved': {
    source: require('@/assets/images/mascot/alpi-goal-achieved.png'),
    animation: require('@/assets/images/mascot/alpi-goal-achieved.json'),
    width: 160,
    height: 138,
    loop: true,
  },
  // Plays once and holds the closing wink and thumbs-up.
  'review-complete': {
    source: require('@/assets/images/mascot/alpi-review-complete.png'),
    animation: require('@/assets/images/mascot/alpi-review-complete.json'),
    width: 225,
    height: 240,
    loop: false,
  },
} as const;

const CONFETTI_COLORS = [
  'bg-content-radical',
  'bg-content-kanji',
  'bg-content-vocabulary',
  'bg-content-grammar',
  'bg-brand-600',
  'bg-srs-guru',
];
const CONFETTI_COUNT = 18;

type MascotCelebrationProps = {
  pose: MascotPose;
};

/**
 * Alpi celebrates a finished session: the pose's Lottie plays while a
 * one-shot confetti burst falls behind. Reduced motion shows the still pose.
 */
export function MascotCelebration({ pose }: MascotCelebrationProps) {
  const { reducedMotion } = useReducedMotion();
  const { source, animation, width, height, loop } = POSES[pose];

  if (reducedMotion) {
    return (
      <Image
        testID="mascot-celebration"
        source={source}
        style={{ width, height }}
        contentFit="contain"
        accessible
        accessibilityLabel="Alpi the alpaca cheering"
      />
    );
  }

  return (
    // The confetti is absolute and centred, so it needs no wider box (a 2× box overflows phones).
    <View className="items-center justify-center" style={{ width, height }}>
      {Array.from({ length: CONFETTI_COUNT }, (_, i) => (
        <ConfettiPiece key={i} index={i} />
      ))}
      <View
        testID="mascot-celebration"
        accessible
        accessibilityRole="image"
        accessibilityLabel="Alpi the alpaca cheering">
        <LottieView
          source={animation}
          autoPlay
          loop={loop}
          style={{ width, height }}
          webStyle={{ width, height }}
        />
      </View>
    </View>
  );
}

function ConfettiPiece({ index }: { index: number }) {
  const progress = useSharedValue(0);

  // Spread the pieces evenly around the upper half, with a little jitter.
  const angle = Math.PI + (Math.PI * (index + 0.5)) / CONFETTI_COUNT;
  const distance = 90 + (index % 3) * 30;
  const dx = Math.cos(angle) * distance;
  const dy = Math.sin(angle) * distance;
  const spin = (index % 2 === 0 ? 1 : -1) * (180 + index * 20);

  useEffect(() => {
    progress.value = withDelay(
      150 + (index % 4) * 40,
      withTiming(1, { duration: 1400, easing: Easing.out(Easing.cubic) }),
    );
  }, [progress, index]);

  const style = useAnimatedStyle(() => {
    const p = progress.value;
    return {
      opacity: p === 0 ? 0 : 1 - p * p,
      transform: [
        { translateX: dx * p },
        // Burst up and out, then gravity pulls the piece down.
        { translateY: dy * p + 140 * p * p },
        { rotate: `${spin * p}deg` },
      ],
    };
  });

  return (
    <Animated.View
      className={`absolute h-2.5 w-1.5 rounded-sm ${CONFETTI_COLORS[index % CONFETTI_COLORS.length]}`}
      style={style}
    />
  );
}

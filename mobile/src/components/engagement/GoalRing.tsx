import { useEffect, useRef } from 'react';
import { Text } from 'react-native';
import Animated, {
  FadeIn,
  useAnimatedStyle,
  useSharedValue,
  withSpring,
} from 'react-native-reanimated';
import Svg, { Circle } from 'react-native-svg';

import { soft, SPRING } from '@/constants/motion';
import { getSemanticColors } from '@/constants/semantic-colors';
import { useHaptics } from '@/data/hooks/useHaptics';
import { useReducedMotion } from '@/data/hooks/useReducedMotion';
import { usePaintedColorScheme } from '@/hooks/use-painted-color-scheme';
import { cn } from '@/utils/cn';

import { AnimatedArc } from './AnimatedArc';

type GoalRingProps = {
  variant: 'small' | 'large' | 'hero';
  percent: number;
  accessibilityLabel?: string;
};

const SIZE: Record<GoalRingProps['variant'], number> = {
  small: 32,
  large: 56,
  hero: 160,
};

const FONT_SIZE: Record<GoalRingProps['variant'], number> = {
  small: 8,
  large: 14,
  hero: 34,
};

/** Band thickness, from the spec's 104px ring with an 80px well. */
const STROKE_RATIO = 0.115;

/**
 * Daily goal ring: one jade arc filling a surface-elevated track — no gradient
 * stops, because the ring measures a single thing.
 *
 * Percent is unclamped above 100. Past the goal the arc closes and the ring
 * gains a jade halo plus a "Beaten" kicker (large and hero only; the 32px session
 * variant has no room) — overshoot is the good part, so it is celebrated rather
 * than flagged. The a11y value raises `max` alongside `now` so screen readers
 * announce the true overshoot percent, never a capped one.
 */
export function GoalRing({ variant, percent, accessibilityLabel }: GoalRingProps) {
  // SVG stroke props take raw colours, so the track and arc read the hex mirror
  // of the palette rather than a NativeWind class.
  const colors = getSemanticColors(usePaintedColorScheme());
  const size = SIZE[variant];
  const displayPercent = Math.round(Math.max(0, percent));
  const beaten = displayPercent >= 100;
  const label = accessibilityLabel ?? `Goal ${displayPercent} percent`;

  const strokeWidth = Math.max(3, Math.round(size * STROKE_RATIO));
  const radius = (size - strokeWidth) / 2;
  const circumference = 2 * Math.PI * radius;
  const swept = (Math.min(displayPercent, 100) / 100) * circumference;

  // Crossing 100% while on screen (mid-session) is the moment worth marking:
  // one pulse and a success buzz. A ring that opens already past 100% stays still.
  const { reducedMotion } = useReducedMotion();
  const { play: playHaptic } = useHaptics();
  const scale = useSharedValue(1);
  const wasBeaten = useRef(beaten);
  useEffect(() => {
    if (beaten && !wasBeaten.current) {
      playHaptic('success');
      if (!reducedMotion) {
        // A kick from rest: swells about 6% and eases home.
        scale.value = withSpring(1, { ...SPRING, velocity: 2.2 });
      }
    }
    wasBeaten.current = beaten;
  }, [beaten, reducedMotion, playHaptic, scale]);
  const pulseStyle = useAnimatedStyle(() => ({ transform: [{ scale: scale.value }] }));

  return (
    <Animated.View
      accessibilityRole="progressbar"
      accessibilityLabel={label}
      accessibilityValue={{ min: 0, max: Math.max(100, displayPercent), now: displayPercent }}
      style={[{ width: size, height: size }, pulseStyle]}
      className="items-center justify-center rounded-radius-full">
      {beaten ? (
        <Animated.View
          testID="goal-ring-halo"
          pointerEvents="none"
          entering={reducedMotion ? undefined : soft(FadeIn)}
          className="absolute -inset-1 rounded-radius-full border-4 border-brand-soft-strong"
        />
      ) : null}

      <Svg
        width={size}
        height={size}
        // Absolute so the percent label centres on the ring; rotated so the arc
        // starts at 12 o'clock rather than 3 o'clock.
        style={{ position: 'absolute', transform: [{ rotate: '-90deg' }] }}>
        <Circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke={colors.surfaceElevated}
          strokeWidth={strokeWidth}
        />
        <AnimatedArc
          size={size}
          radius={radius}
          strokeWidth={strokeWidth}
          circumference={circumference}
          swept={swept}
          color={colors.brand}
        />
      </Svg>

      <Text
        style={{ fontSize: FONT_SIZE[variant], fontVariant: ['tabular-nums'] }}
        className={cn('font-ui-semibold', beaten ? 'text-brand-text' : 'text-primary')}>
        {`${displayPercent}%`}
      </Text>

      {beaten && variant !== 'small' ? (
        <Text
          testID="goal-ring-beaten-kicker"
          className="text-caption font-ui-semibold text-brand-text">
          Beaten
        </Text>
      ) : null}
    </Animated.View>
  );
}

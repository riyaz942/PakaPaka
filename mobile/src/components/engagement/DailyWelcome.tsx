import { useFocusEffect } from 'expo-router';
import LottieView from 'lottie-react-native';
import { useCallback, useState } from 'react';
import { AppState, View, useWindowDimensions } from 'react-native';

import { MaxContentWidth } from '@/constants/theme';
import { useDatabase } from '@/data/hooks/useDatabase';
import { useReducedMotion } from '@/data/hooks/useReducedMotion';
import { todayKey } from '@/data/user/cognitiveLoadRepository';
import {
  PREFERENCE_KEYS,
  getPreference,
  setPreference,
} from '@/data/user/preferencesRepository';
import '@/platform/lottieWasm';

/**
 * Alpi runs in, waves and runs out over the top of Home, once per local day on this device: on
 * the first Home focus of the day, or when the app comes back to the foreground on a new day
 * while Home is focused. The clip ends on an empty frame. Reduced motion skips it.
 */
export function DailyWelcome() {
  const { userDb } = useDatabase();
  const { reducedMotion } = useReducedMotion();
  const { width: windowWidth } = useWindowDimensions();
  const [playing, setPlaying] = useState(false);

  useFocusEffect(
    useCallback(() => {
      const check = () => {
        if (reducedMotion) return;
        const today = todayKey();
        if (getPreference(userDb, PREFERENCE_KEYS.dailyWelcomeShownOn) === today) return;
        setPreference(userDb, PREFERENCE_KEYS.dailyWelcomeShownOn, today);
        setPlaying(true);
      };
      check();
      const subscription = AppState.addEventListener('change', (next) => {
        if (next === 'active') check();
      });
      return () => subscription.remove();
    }, [userDb, reducedMotion]),
  );

  if (!playing || reducedMotion) return null;

  // The clip is 1600 × 800.
  const width = Math.min(windowWidth, MaxContentWidth);
  const height = width / 2;
  return (
    <View
      testID="daily-welcome"
      pointerEvents="none"
      importantForAccessibility="no-hide-descendants"
      accessibilityElementsHidden
      className="absolute top-0 self-center">
      <LottieView
        source={require('@/assets/images/mascot/alpi-daily-welcome.json')}
        autoPlay
        loop={false}
        onAnimationFinish={() => setPlaying(false)}
        style={{ width, height }}
        webStyle={{ width, height }}
      />
    </View>
  );
}

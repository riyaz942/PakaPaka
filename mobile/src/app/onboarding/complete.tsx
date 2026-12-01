import { router, useLocalSearchParams } from 'expo-router';
import React, { useCallback, useRef } from 'react';
import { Text, View } from 'react-native';

import { FadeSlideIn } from '@/components/common/FadeSlideIn';
import { Icon, type IconName } from '@/components/common/Icon';
import { OnboardingStep } from '@/components/common/OnboardingStep';
import { useDatabase } from '@/data/hooks/useDatabase';
import { setOnboardingCompleted } from '@/data/user/preferencesRepository';
import { cn } from '@/utils/cn';

/** v2 uses no emoji in UI, so each value prop gets a drawn line icon in the muted text colour. */
const HIGHLIGHTS = [
  {
    icon: 'lesson',
    title: 'One lesson a day',
    body: 'Built for you automatically — radicals, kanji, vocab, and grammar in the right order.',
  },
  {
    icon: 'weakness',
    title: 'Reviews that adapt',
    body: 'Spaced repetition tuned to your weak spots, not a fixed schedule.',
  },
  {
    icon: 'device',
    title: 'Yours, offline',
    body: 'Everything lives on this device. No account, no subscription, no waiting.',
  },
] as const satisfies readonly { icon: IconName; title: string; body: string }[];

export default function CompleteScreen() {
  const { userDb } = useDatabase();
  const { restored } = useLocalSearchParams<{ restored?: string }>();
  // A restored learner already has a queue and a history — "start your first
  // lesson" would be wrong, and a lesson is optional for them (Story 9.2 AC8).
  const isRestored = restored === '1';
  const submittedRef = useRef(false);

  const finish = useCallback(
    (destination: '/lesson' | '/dashboard') => {
      if (submittedRef.current) {
        return;
      }
      submittedRef.current = true;
      setOnboardingCompleted(userDb);
      // Land on the tab shell first so closing a lesson never pops to an
      // empty stack (which exits the app on Android).
      router.replace('/dashboard');
      if (destination === '/lesson') {
        router.push('/lesson');
      }
    },
    [userDb],
  );

  return (
    <OnboardingStep
      title={isRestored ? "You're back" : "You're ready"}
      description={
        isRestored
          ? 'Your backup is restored. Your reviews are waiting exactly where you left them.'
          : 'Your path is set. The fastest way to make it stick? Learn something right now.'
      }
      stepIndex={4}
      stepCount={4}
      primaryAction={
        isRestored
          ? { label: 'Continue learning', onPress: () => finish('/dashboard') }
          : { label: 'Start your first lesson', onPress: () => finish('/lesson') }
      }
      secondaryAction={
        isRestored
          ? { label: 'Start a lesson', onPress: () => finish('/lesson') }
          : { label: 'Explore on my own', onPress: () => finish('/dashboard') }
      }
      testID="complete-screen">
      <View className="rounded-radius-lg border border-border bg-surface px-space-md">
        {HIGHLIGHTS.map((highlight, index) => (
          <FadeSlideIn key={highlight.title} index={index}>
            <View
              className={cn(
                'flex-row items-start gap-space-md py-space-md',
                index < HIGHLIGHTS.length - 1 && 'border-b border-border',
              )}>
              <Icon name={highlight.icon} size={18} strokeWidth={1.5} className="mt-space-xs text-muted" />
              <View className="flex-1">
                <Text className="text-body font-ui-semibold text-primary">{highlight.title}</Text>
                <Text className="mt-space-xs text-body-sm font-ui text-muted">{highlight.body}</Text>
              </View>
            </View>
          </FadeSlideIn>
        ))}
      </View>
    </OnboardingStep>
  );
}

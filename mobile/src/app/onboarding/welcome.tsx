import { router } from 'expo-router';
import React, { useState } from 'react';
import { Text, View } from 'react-native';

import { OnboardingStep } from '@/components/common/OnboardingStep';
import { FadeSlideIn } from '@/components/common/FadeSlideIn';
import { LevelPathCard } from '@/components/onboarding/LevelPathCard';
import { useDatabase } from '@/data/hooks/useDatabase';
import { setActiveLevel, setOnboardingPath } from '@/data/user/preferencesRepository';
import { supportsThirdPartyImport } from '@/platform/capabilities';

type StartChoice = 'beginner' | 'some';

/**
 * Two level choices (spec §7.8): "New to Japanese" starts at level 1; "I know some Japanese" goes
 * to placement, which suggests a start level. No exam level is asked or stored.
 */
export default function WelcomeScreen() {
  const { userDb } = useDatabase();
  const [choice, setChoice] = useState<StartChoice | null>(null);

  const handleContinue = () => {
    if (choice === 'beginner') {
      setActiveLevel(userDb, 1);
      setOnboardingPath(userDb, 'beginner');
    } else if (choice === 'some') {
      setOnboardingPath(userDb, 'manual');
    } else {
      return;
    }
    router.push('/onboarding/intensity');
  };

  return (
    <OnboardingStep
      title="Learn Japanese for real"
      description="Kanji, vocabulary, and grammar in one app — free, offline, no account. Where should we start?"
      stepIndex={1}
      stepCount={4}
      primaryAction={{
        label: 'Continue',
        onPress: handleContinue,
        disabled: choice === null,
      }}>
      <View className="gap-space-sm">
        <FadeSlideIn index={0}>
          <LevelPathCard
            title="New to Japanese"
            description="Start at level 1 — radicals, first kanji, and grammar foundations. Your first lesson is minutes away."
            selected={choice === 'beginner'}
            onPress={() => setChoice('beginner')}
            testID="path-beginner"
          />
        </FadeSlideIn>

        <FadeSlideIn index={1}>
          <LevelPathCard
            title="I know some Japanese"
            description="Take a 1-minute check — we'll suggest a start level and skip what you already know."
            selected={choice === 'some'}
            onPress={() => setChoice('some')}
            testID="path-intermediate"
          />
        </FadeSlideIn>

        <FadeSlideIn index={2}>
          <LevelPathCard
            title="I have existing knowledge"
            description={
              supportsThirdPartyImport()
                ? "Import from WaniKani, Bunpro, or Anki — keep everything you've learned."
                : 'Restore a backup from this app — keep everything you\'ve learned.'
            }
            onPress={() => {
              setOnboardingPath(userDb, 'import');
              router.push('/onboarding/import');
            }}
            testID="path-import">
            {supportsThirdPartyImport() ? (
              <View className="mt-space-sm flex-row flex-wrap gap-space-xs">
                {['WaniKani API', 'Bunpro', 'Anki (.apkg)'].map((label) => (
                  <View
                    key={label}
                    className="rounded-radius-full border border-brand-200 bg-surface px-space-sm py-[5px]">
                    <Text className="text-overline font-ui-bold text-brand-text">{label}</Text>
                  </View>
                ))}
              </View>
            ) : null}
          </LevelPathCard>
        </FadeSlideIn>

        <FadeSlideIn index={3}>
          <Text className="text-body-sm font-ui text-muted" testID="kana-note">
            This app doesn&apos;t teach hiragana or katakana. Learn them first with another app,
            such as Kana on iOS or a free Android equivalent.
          </Text>
        </FadeSlideIn>
      </View>
    </OnboardingStep>
  );
}

import { router } from 'expo-router';
import { useEffect, useState } from 'react';
import { ScrollView, Text, View } from 'react-native';
import Animated, { LinearTransition } from 'react-native-reanimated';
import { SafeAreaView } from 'react-native-safe-area-context';

import clip from '@/assets/images/mascot/alpi-review-complete.json';
import { Button } from '@/components/common/Button';
import { FadeSlideIn } from '@/components/common/FadeSlideIn';
import { SessionCompleteHeader } from '@/components/common/SessionCompleteHeader';
import { SessionSummaryCard, ShadowModeComparison } from '@/components/engagement';
import { soft } from '@/constants/motion';
import { MaxContentWidth } from '@/constants/theme';
import { useReducedMotion } from '@/data/hooks/useReducedMotion';
import { useShadowMode } from '@/data/hooks/useShadowMode';
import { useReviewSession } from '@/providers/ReviewSessionProvider';
import { formatMinutes } from '@/utils/timeFormat';

/** Length of Alpi's Review Complete clip. */
export const CLIP_MS = ((clip.op - clip.ip) / clip.fr) * 1000;

export default function ReviewSummaryScreen() {
  const { sessionSummary } = useReviewSession();
  const { isEnabled: shadowModeEnabled } = useShadowMode();
  const { reducedMotion } = useReducedMotion();
  const [clipDone, setClipDone] = useState(false);

  // Alpi has the screen to itself until the thumbs-up; then the cards and Done come in.
  useEffect(() => {
    const timer = setTimeout(() => setClipDone(true), CLIP_MS);
    return () => clearTimeout(timer);
  }, []);
  const showDetails = clipDone || reducedMotion || sessionSummary.itemsReviewed === 0;

  const actualMinutes = formatMinutes(sessionSummary.durationMs);
  const reviewWord = sessionSummary.itemsReviewed === 1 ? 'review' : 'reviews';

  return (
    <SafeAreaView className="flex-1 bg-background">
      <View className="w-full flex-1 self-center" style={{ maxWidth: MaxContentWidth }}>
        <ScrollView
          className="flex-1 px-space-md"
          contentContainerClassName="grow justify-center gap-space-lg py-space-lg">
          {sessionSummary.itemsReviewed > 0 ? (
            <>
              {/* Starts centred on the screen, then slides up when the cards arrive. */}
              <Animated.View layout={soft(LinearTransition)}>
                <SessionCompleteHeader
                  title="Session complete"
                  caption={`${sessionSummary.itemsReviewed} ${reviewWord} · ${actualMinutes} min`}
                  mascot="review-complete"
                />
              </Animated.View>
              {showDetails ? (
                <SessionSummaryCard
                  domainCounts={sessionSummary.domainCounts}
                  itemsReviewed={sessionSummary.itemsReviewed}
                  correctCount={sessionSummary.correctCount}
                  goalPercent={sessionSummary.goalPercent}
                  goalDeltaPercent={sessionSummary.goalDeltaPercent}
                  slipped={sessionSummary.slipped}
                />
              ) : null}
              {showDetails && shadowModeEnabled ? (
                <FadeSlideIn index={4}>
                  <ShadowModeComparison
                    domainCounts={sessionSummary.domainCounts}
                    itemsReviewed={sessionSummary.itemsReviewed}
                    correctCount={sessionSummary.correctCount}
                    durationMs={sessionSummary.durationMs}
                  />
                </FadeSlideIn>
              ) : null}
            </>
          ) : (
            <View
              className="items-center gap-space-sm"
              accessibilityRole="text"
              accessibilityLabel="No items reviewed this session">
              <Text className="text-title-lg font-ui-semibold text-primary">
                Session summary
              </Text>
              <Text className="text-body text-secondary">No items reviewed this session</Text>
            </View>
          )}
        </ScrollView>

        {showDetails ? (
          <FadeSlideIn index={5} className="px-space-md pb-space-md pt-space-sm">
            <Button
              label="Done"
              onPress={() => {
                // A page loaded directly (a web reload) has no stack to dismiss.
                if (router.canDismiss()) {
                  router.dismissAll();
                } else {
                  router.replace('/dashboard');
                }
              }}
              variant="primary"
              accessibilityLabel="Done, return to home"
            />
          </FadeSlideIn>
        ) : null}
      </View>
    </SafeAreaView>
  );
}

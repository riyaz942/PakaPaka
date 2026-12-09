import { Text, View } from 'react-native';

import { FadeSlideIn } from '@/components/common/FadeSlideIn';
import { GlyphText } from '@/components/common/GlyphText';
import { Icon } from '@/components/common/Icon';
import { AccuracyRing } from '@/components/engagement/AccuracyRing';
import { CONTENT_TYPE_ACCENT, CONTENT_TYPE_LABEL } from '@/constants/contentType';
import type { ItemType } from '@/data/curriculum/itemRepository';
import type { SlippedItem } from '@/providers/ReviewSessionProvider';
import { cn } from '@/utils/cn';
import type { DomainCounts } from '@/utils/timeFormat';

type SessionSummaryCardProps = {
  domainCounts: DomainCounts;
  itemsReviewed: number;
  /** Answered right on the first attempt — retries never count here. */
  correctCount: number;
  /** Today's goal ring percent after this session (unclamped). */
  goalPercent?: number | null;
  /** The share of today's goal this session alone added. */
  goalDeltaPercent?: number | null;
  /** Items this session pushed back down a stage. */
  slipped?: SlippedItem[];
};

export function goalStateLine(goalPercent: number): string {
  if (goalPercent >= 100) {
    const overshoot = Math.round(goalPercent) - 100;
    return overshoot > 0 ? `Goal met — +${overshoot}% overshoot` : 'Goal met';
  }
  return `${Math.round(goalPercent)}% of today's goal`;
}

/** Tile order, so a session always reads in the same sequence. */
const TILE_ORDER: ItemType[] = ['radical', 'kanji', 'vocabulary', 'grammar'];

const TILE_LABEL: Record<ItemType, string> = {
  radical: 'Radicals',
  kanji: 'Kanji',
  vocabulary: 'Vocab',
  grammar: 'Grammar',
};

/**
 * One line however many items dropped. Naming every slipped form would turn the
 * end of a session into a list of failures.
 */
export function slippedLine(slipped: SlippedItem[]): string {
  const [first, ...rest] = slipped;
  const others =
    rest.length === 1 ? ' and 1 other' : rest.length > 1 ? ` and ${rest.length} others` : '';
  return `${first.primaryForm}${others} slipped — queued sooner next time.`;
}

/**
 * The post-session card stack (spec screen 13): first-try accuracy, what the
 * session put on today's goal, per-type counts, and the one honest note about
 * anything that slid backwards. The check disc and title live in
 * `SessionCompleteHeader` — this is everything below them.
 */
export function SessionSummaryCard({
  domainCounts,
  itemsReviewed,
  correctCount,
  goalPercent = null,
  goalDeltaPercent = null,
  slipped = [],
}: SessionSummaryCardProps) {
  const accuracy = itemsReviewed > 0 ? (100 * correctCount) / itemsReviewed : 0;
  const clampedGoal = goalPercent === null ? 0 : Math.min(Math.round(goalPercent), 100);

  return (
    <View className="gap-space-sm">
      <FadeSlideIn index={0}>
        <View
          accessible
          accessibilityLabel={`First-try accuracy: ${correctCount} of ${itemsReviewed} right the first time`}
          className="flex-row items-center gap-space-sm rounded-radius-lg border border-border bg-surface px-space-md py-space-sm shadow-e1">
          <AccuracyRing percent={accuracy} size={48} testID="session-accuracy-ring" />
          <View className="flex-1">
            <Text className="text-body-sm font-ui-semibold text-primary">First-try accuracy</Text>
            <Text className="mt-space-xs text-caption font-ui-medium tabular-nums text-muted">
              {`${correctCount} of ${itemsReviewed} right the first time`}
            </Text>
          </View>
        </View>
      </FadeSlideIn>

      {goalPercent !== null ? (
        <FadeSlideIn index={1}>
          <View
            accessible
            accessibilityLabel={`Goal contribution: this session added ${Math.round(goalDeltaPercent ?? 0)} percent. ${goalStateLine(goalPercent)}`}
            testID="session-goal-state"
            className="gap-space-xs rounded-radius-lg border border-border bg-surface px-space-md py-space-sm shadow-e1">
            {/* A plain surface like the accuracy card: jade stays on the bar, so
              the card does not compete with the Done button below. */}
            <Text className="text-caption font-ui-medium text-muted">
              Goal contribution
            </Text>
            <View className="flex-row items-baseline gap-space-sm">
              {goalDeltaPercent !== null ? (
                <Text className="text-body-lg font-ui-semibold tabular-nums text-primary">
                  {`+${Math.round(goalDeltaPercent)}%`}
                </Text>
              ) : null}
              <Text className="text-body-sm font-ui-medium tabular-nums text-secondary">
                {goalStateLine(goalPercent)}
              </Text>
            </View>
            {/* The bar fills against the goal itself, so a beaten goal reads as a
              full bar rather than running off the card. */}
            <View className="h-1.5 overflow-hidden rounded-radius-full bg-surface-elevated">
              <View
                testID="session-goal-bar-fill"
                style={{ width: `${clampedGoal}%` }}
                className="h-full rounded-radius-full bg-brand-500"
              />
            </View>
          </View>
        </FadeSlideIn>
      ) : null}

      <FadeSlideIn index={2} className="flex-row gap-space-sm">
        {TILE_ORDER.filter((itemType) => domainCounts[itemType] > 0).map((itemType) => {
          const accent = CONTENT_TYPE_ACCENT[itemType];
          return (
            <View
              key={itemType}
              accessible
              accessibilityLabel={`${CONTENT_TYPE_LABEL[itemType]}: ${domainCounts[itemType]} items reviewed`}
              testID={`session-count-${itemType}`}
              className={cn('flex-1 items-center rounded-radius-md p-space-xs', accent.soft)}>
              <Text className={cn('text-body-lg font-ui-semibold tabular-nums', accent.deep)}>
                {domainCounts[itemType]}
              </Text>
              <Text className={cn('text-caption font-ui-semibold', accent.deep)}>
                {TILE_LABEL[itemType]}
              </Text>
            </View>
          );
        })}
      </FadeSlideIn>

      {slipped.length > 0 ? (
        <FadeSlideIn index={3}>
          <View
            accessible
            accessibilityLabel={slippedLine(slipped)}
            testID="session-slipped-note"
            className="flex-row items-center gap-space-sm rounded-radius-md bg-feedback-incorrect-soft px-space-md py-space-sm">
            <Icon name="weakness" size={16} strokeWidth={2} className="text-feedback-incorrect" />
            <Text className="flex-1 text-caption font-ui-semibold text-feedback-incorrect-deep">
              {/* The line opens on the first slipped form; it may be one no font can draw. */}
              <GlyphText className="text-caption font-jp-bold text-feedback-incorrect-deep">
                {slipped[0].primaryForm}
              </GlyphText>
              {slippedLine(slipped).slice(slipped[0].primaryForm.length)}
            </Text>
          </View>
        </FadeSlideIn>
      ) : null}
    </View>
  );
}

import { router } from 'expo-router';
import React, { useCallback, useEffect, useMemo, useState } from 'react';
import { ScrollView, Text, View } from 'react-native';

import { GlyphText } from '@/components/common/GlyphText';
import { Button } from '@/components/common/Button';
import { ContentTypeBadge } from '@/components/common/ContentTypeBadge';
import { FadeSlideIn } from '@/components/common/FadeSlideIn';
import { LevelPicker } from '@/components/common/LevelPicker';
import { ProgressFill } from '@/components/common/ProgressFill';
import { OnboardingStep } from '@/components/common/OnboardingStep';
import { StepperRow } from '@/components/common/StepperRow';
import { CONTENT_TYPE_ACCENT, CONTENT_TYPE_LABEL } from '@/constants/contentType';
import { jlptLabelForLevel } from '@/core/level/jlptLabel';
import { levelRanges, type LevelRange } from '@/core/level/levelRanges';
import {
  resolvePlacementOutcomes,
  samplePlacementItems,
  suggestPlacementStartLevel,
  type PlacementAnswer,
  type PlacementCellOutcome,
  type PlacementSampleItem,
} from '@/core/placement/placementEngine';
import { ITEM_TYPES, listItemsByLevelAndType } from '@/data/curriculum/itemRepository';
import { getJlptEquivalence, getMaxLevel } from '@/data/curriculum/levelRepository';
import { useDatabase } from '@/data/hooks/useDatabase';
import { markLevelsKnown } from '@/data/level/levelGate';
import { bulkSetStudyStatusKnown } from '@/data/user/itemStudyStatusRepository';
import { listItemIdsForLevelRange } from '@/data/user/placementRepository';
import { setActiveLevel } from '@/data/user/preferencesRepository';
import { cn } from '@/utils/cn';
import { heroFontClassForWeight } from '@/utils/heroGlyphFont';

/** Ids for a hand-adjusted count: the computed ones first, then the next candidates. */
function knownIdsForCount(outcome: PlacementCellOutcome, count: number): string[] {
  return [...outcome.knownIds, ...outcome.extraIds].slice(0, count);
}

/** Adjustments are keyed per cell — one stepper per level range *and* item type. */
function cellKey(outcome: PlacementCellOutcome): string {
  return `${outcome.rangeStart}:${outcome.itemType}`;
}

function rangeText(range: LevelRange): string {
  return `${range.firstLevel}–${range.lastLevel}`;
}

export default function PlacementScreen() {
  const { curriculumDb, userDb } = useDatabase();

  const ladder = useMemo(() => {
    const maxLevel = getMaxLevel(curriculumDb);
    return { maxLevel, ranges: levelRanges(maxLevel), jlptRows: getJlptEquivalence(curriculumDb) };
  }, [curriculumDb]);
  const rangeByStart = useMemo(
    () => new Map(ladder.ranges.map((range) => [range.firstLevel, range])),
    [ladder.ranges],
  );
  const rangeStarts = useMemo(() => ladder.ranges.map((range) => range.firstLevel), [ladder.ranges]);
  const labelForRange = (rangeStart: number) => {
    const range = rangeByStart.get(rangeStart);
    return range ? `Levels ${rangeText(range)}` : `Level ${rangeStart}`;
  };

  // Ranges are picked by their first level; untouched endpoints start at levels 1–10.
  const [fromLevel, setFromLevel] = useState(1);
  const [toOverride, setToOverride] = useState<number | null>(null);
  const toLevel = toOverride ?? fromLevel;

  const [started, setStarted] = useState(false);
  const [answers, setAnswers] = useState<PlacementAnswer[]>([]);
  const [adjustedCounts, setAdjustedCounts] = useState<Record<string, number>>({});
  const [applyError, setApplyError] = useState<string | null>(null);

  const testedRanges = useMemo(
    () =>
      ladder.ranges.filter(
        (range) => range.firstLevel >= fromLevel && range.firstLevel <= Math.max(fromLevel, toLevel),
      ),
    [fromLevel, ladder.ranges, toLevel],
  );

  const itemsByRange = useMemo(() => {
    const byRange = new Map<number, PlacementSampleItem[]>();
    for (const range of testedRanges) {
      const rangeItems: PlacementSampleItem[] = [];
      for (let level = range.firstLevel; level <= range.lastLevel; level++) {
        for (const itemType of ITEM_TYPES) {
          for (const item of listItemsByLevelAndType(curriculumDb, level, itemType)) {
            rangeItems.push({
              id: item.id,
              itemType: item.itemType,
              rangeStart: range.firstLevel,
              primaryForm: item.primaryForm,
              meaning: item.meaning,
              sortOrder: item.sortOrder,
            });
          }
        }
      }
      byRange.set(range.firstLevel, rangeItems);
    }
    return byRange;
  }, [curriculumDb, testedRanges]);

  const sample = useMemo(() => samplePlacementItems(itemsByRange), [itemsByRange]);

  const firstTested = testedRanges[0] ?? null;
  const lastTested = testedRanges[testedRanges.length - 1] ?? null;
  const testedSpan =
    firstTested && lastTested ? `${firstTested.firstLevel}–${lastTested.lastLevel}` : '';

  const finished = sample.length > 0 && answers.length >= sample.length;
  const current = finished ? null : sample[answers.length] ?? null;

  const outcomes = useMemo(
    () => (finished ? resolvePlacementOutcomes(itemsByRange, answers) : []),
    [answers, finished, itemsByRange],
  );

  const startLevel = useMemo(
    () =>
      finished
        ? suggestPlacementStartLevel([...itemsByRange.keys()], answers, ladder.maxLevel)
        : fromLevel,
    [answers, finished, fromLevel, itemsByRange, ladder.maxLevel],
  );

  // Cells grouped under their range for display. Ranges below the start level are marked known
  // whole, so only the ranges from the start level up keep their steppers.
  const outcomesByRange = useMemo(() => {
    const grouped = new Map<number, PlacementCellOutcome[]>();
    for (const outcome of outcomes) {
      if (outcome.rangeStart < startLevel) continue;
      const bucket = grouped.get(outcome.rangeStart);
      if (bucket) {
        bucket.push(outcome);
      } else {
        grouped.set(outcome.rangeStart, [outcome]);
      }
    }
    return [...grouped];
  }, [outcomes, startLevel]);

  const lowerLevelCount = useMemo(
    () =>
      startLevel > 1
        ? listItemIdsForLevelRange(curriculumDb, 1, Math.min(startLevel, ladder.maxLevel + 1) - 1)
            .length
        : 0,
    [curriculumDb, ladder.maxLevel, startLevel],
  );

  const countFor = (outcome: PlacementCellOutcome): number =>
    adjustedCounts[cellKey(outcome)] ?? outcome.knownIds.length;

  /**
   * Levels below `start` complete with no level test (spec §7.4), the ids the learner kept in the
   * ranges from `start` up become known, and lessons start at `start`.
   */
  const applyStart = useCallback(
    (start: number, knownIds: string[]): boolean => {
      const lastKnown = Math.min(start, ladder.maxLevel + 1) - 1;
      if (lastKnown >= 1) {
        const marked = markLevelsKnown(curriculumDb, userDb, 1, lastKnown);
        if (!marked.ok) {
          setApplyError('Could not save your starting point. Try again.');
          return false;
        }
      }
      bulkSetStudyStatusKnown(userDb, knownIds);
      if (start <= ladder.maxLevel) {
        setActiveLevel(userDb, start);
      }
      return true;
    },
    [curriculumDb, ladder.maxLevel, userDb],
  );

  // No items to check (empty range) — mark the levels below it and move on.
  useEffect(() => {
    if (testedRanges.length > 0 && sample.length === 0 && applyStart(fromLevel, [])) {
      router.replace('/onboarding/complete');
    }
  }, [applyStart, fromLevel, testedRanges.length, sample.length]);

  const selectFrom = (rangeStart: number) => {
    setFromLevel(rangeStart);
    if (toOverride !== null && toOverride < rangeStart) {
      setToOverride(rangeStart);
    }
  };

  // "Test up to" never sits below "Test from" — those ranges render disabled
  // rather than snapping back silently, so the limit is visible before the tap.
  const disabledToRanges = useMemo(
    () => rangeStarts.filter((rangeStart) => rangeStart < fromLevel),
    [fromLevel, rangeStarts],
  );

  const answer = (known: boolean) => {
    if (!current) {
      return;
    }
    setAnswers((previous) => [
      ...previous,
      { itemId: current.id, itemType: current.itemType, rangeStart: current.rangeStart, known },
    ]);
  };

  const handleConfirm = () => {
    const knownIds = outcomesByRange.flatMap(([, cells]) =>
      cells.flatMap((outcome) => knownIdsForCount(outcome, countFor(outcome))),
    );
    if (applyStart(startLevel, knownIds)) {
      router.push('/onboarding/complete');
    }
  };

  const handleStartFresh = () => {
    if (applyStart(fromLevel, [])) {
      router.push('/onboarding/complete');
    }
  };

  if (sample.length === 0) {
    return null;
  }

  const errorText = applyError ? (
    <Text className="text-caption font-ui-medium text-danger" testID="placement-error">
      {applyError}
    </Text>
  ) : null;

  if (!started) {
    return (
      <OnboardingStep
        title="Which levels should we check?"
        description="Pick the span you want tested. We sample a few items from every range of 10 levels in it."
        stepIndex={3}
        stepCount={4}
        primaryAction={{ label: 'Start quick check', onPress: () => setStarted(true) }}
        testID="placement-range">
        <View className="gap-space-lg">
          <View>
            <Text className="text-label font-ui-semibold text-primary">Test from</Text>
            <LevelPicker
              levels={rangeStarts}
              selectedLevel={fromLevel}
              onSelect={selectFrom}
              labelForLevel={labelForRange}
              accessibilityLabel="Test from levels"
              testID="placement-range-from"
            />
          </View>

          <View>
            <Text className="text-label font-ui-semibold text-primary">Test up to</Text>
            <LevelPicker
              levels={rangeStarts}
              selectedLevel={toLevel}
              onSelect={setToOverride}
              labelForLevel={labelForRange}
              accessibilityLabel="Test up to levels"
              disabledLevels={disabledToRanges}
              testID="placement-range-to"
            />
          </View>

          <Text className="text-caption font-ui-medium text-muted" testID="placement-range-summary">
            {`Levels ${testedSpan} · ${sample.length} cards`}
          </Text>
          {errorText}
        </View>
      </OnboardingStep>
    );
  }

  if (finished) {
    return (
      <OnboardingStep
        title="Here's your starting point"
        description="Anything marked known stays out of your lessons and reviews — adjust whatever looks off, nothing is locked in."
        stepIndex={3}
        stepCount={4}
        primaryAction={{ label: 'Sounds right', onPress: handleConfirm }}
        secondaryAction={{ label: 'Start from scratch instead', onPress: handleStartFresh }}
        testID="placement-summary">
        {/*
          Scrolls: a wide test is one card per range with a stepper per item
          type, so the summary runs well past a phone screen and the steppers
          past the fold were unreachable.
        */}
        <ScrollView
          className="flex-1"
          contentContainerClassName="gap-space-sm pb-space-md"
          showsVerticalScrollIndicator
          testID="placement-summary-scroll">
          {/*
            Leads the summary: it is the reassurance that makes the estimate
            below safe to accept, so it cannot sit past the fold.
          */}
          <FadeSlideIn index={0}>
            <View className="rounded-radius-lg border border-brand-200 bg-brand-soft px-space-md py-space-sm">
              <Text
                className="text-body font-ui-semibold text-brand-text"
                testID="placement-start-level">
                {startLevel > ladder.maxLevel
                  ? 'Every level is marked known'
                  : `Start at Level ${startLevel} · ${jlptLabelForLevel(ladder.jlptRows, startLevel)}`}
              </Text>
            </View>
          </FadeSlideIn>

          <FadeSlideIn index={1}>
            <Text className="text-caption font-ui-medium text-muted">
              You can change your mind any time. The Levels screen lets you pick another level. Browse filters by Known, In progress and
              Not started, and every item&rsquo;s page lets you set its status yourself.
            </Text>
          </FadeSlideIn>

          {outcomesByRange.map(([rangeStart, cells], index) => (
            <FadeSlideIn key={rangeStart} index={index + 2}>
              <View className="rounded-radius-lg border border-border bg-surface px-space-md py-space-sm">
                <Text className="text-body font-ui-semibold text-primary">
                  {labelForRange(rangeStart)}
                </Text>

                {cells.map((outcome) => {
                  const maxCount = outcome.knownIds.length + outcome.extraIds.length;
                  const count = countFor(outcome);
                  return (
                    <StepperRow
                      key={outcome.itemType}
                      label={CONTENT_TYPE_LABEL[outcome.itemType]}
                      // Denominator is what the stepper can actually reach: items
                      // answered "not yet" are ruled out, not merely unselected.
                      description={`${count} of ${maxCount} marked as known`}
                      value={count}
                      onValueChange={(value) =>
                        setAdjustedCounts((previous) => ({
                          ...previous,
                          [cellKey(outcome)]: value,
                        }))
                      }
                      // ~5% jumps: single steps are unusable against these counts.
                      step={Math.max(1, Math.round(maxCount / 20))}
                      max={maxCount}
                      unitLabel={`${labelForRange(rangeStart)} ${outcome.itemType} items known`}
                      testID={`placement-known-count-${rangeStart}-${outcome.itemType}`}
                    />
                  );
                })}
              </View>
            </FadeSlideIn>
          ))}

          {lowerLevelCount > 0 ? (
            <FadeSlideIn index={outcomesByRange.length + 2}>
              <View className="rounded-radius-lg border border-border bg-surface p-space-md">
                <Text className="text-title-lg font-ui-semibold tabular-nums text-primary">
                  {lowerLevelCount}
                </Text>
                <Text className="mt-space-xs text-body-sm font-ui text-muted">
                  {`items in levels 1–${Math.min(startLevel - 1, ladder.maxLevel)} marked as known, so nothing blocks your path.`}
                </Text>
              </View>
            </FadeSlideIn>
          ) : null}

          {errorText}
        </ScrollView>
      </OnboardingStep>
    );
  }

  return (
    <OnboardingStep
      title="Quick check"
      description={`A ${sample.length}-card pass over levels ${testedSpan} — be honest, it only tunes your starting point.`}
      stepIndex={3}
      stepCount={4}
      primaryAction={{
        label: `Skip check (${sample.length - answers.length} left)`,
        onPress: handleStartFresh,
        variant: 'ghost',
      }}
      testID="placement-screen">
      <View className="flex-1">
        <View
          accessibilityRole="progressbar"
          accessibilityLabel={`Card ${answers.length + 1} of ${sample.length}`}
          className="h-1.5 overflow-hidden rounded-radius-full bg-surface-elevated">
          <ProgressFill
            percent={(answers.length / sample.length) * 100}
            className="h-full rounded-radius-full bg-brand-500"
          />
        </View>

        {current ? (
          <FadeSlideIn key={current.id} className="mt-space-xl flex-1">
            <View
              className={cn(
                'items-center rounded-radius-xl px-space-lg py-space-2xl',
                CONTENT_TYPE_ACCENT[current.itemType].soft,
              )}
              testID={`placement-card-${current.id}`}>
              <ContentTypeBadge itemType={current.itemType} className="bg-surface" />
              <GlyphText
                className={cn(
                  'mt-space-lg text-[64px] leading-[1.1]',
                  heroFontClassForWeight(current.primaryForm, 'medium'),
                  CONTENT_TYPE_ACCENT[current.itemType].deep,
                )}>
                {current.primaryForm}
              </GlyphText>
              <Text className="mt-space-sm text-body-sm font-ui-medium text-secondary">
                Do you know this one?
              </Text>
            </View>

            <View className="mt-space-lg flex-row gap-space-sm">
              <View className="flex-1">
                <Button
                  label="Not yet"
                  variant="secondary"
                  onPress={() => answer(false)}
                  testID="placement-answer-unknown"
                />
              </View>
              <View className="flex-1">
                <Button
                  label="Know it"
                  onPress={() => answer(true)}
                  testID="placement-answer-known"
                />
              </View>
            </View>
          </FadeSlideIn>
        ) : null}
      </View>
    </OnboardingStep>
  );
}

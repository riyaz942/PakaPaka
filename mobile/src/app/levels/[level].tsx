import { type Href, router, useFocusEffect, useLocalSearchParams } from 'expo-router';
import { useCallback, useMemo } from 'react';
import { SectionList, Text, View } from 'react-native';

import { ContentListRow } from '@/components/common/ContentListRow';
import { ScreenHeader } from '@/components/common/ScreenHeader';
import { SRSStagePill } from '@/components/common/SRSStageIndicator';
import { LevelDetailSummary } from '@/components/engagement';
import {
  LEVEL_CATEGORY_LABELS,
  LEVEL_CATEGORY_ORDER,
} from '@/components/engagement/levelCategories';
import { MaxContentWidth, Spacing } from '@/constants/theme';
import { useWideLayout } from '@/hooks/useWideLayout';
import { jlptLabelForLevel } from '@/core/level/jlptLabel';
import { levelState } from '@/core/level/levelState';
import { getMaxLevel } from '@/data/curriculum/levelRepository';
import type { CurriculumListItem } from '@/data/curriculum/itemRepository';
import type { PassageListItem } from '@/data/curriculum/passageRepository';
import {
  type LevelProgressCategory,
  useAllLevelsProgress,
} from '@/data/hooks/useAllLevelsProgress';
import { useDatabase } from '@/data/hooks/useDatabase';
import { useLevelContents } from '@/data/hooks/useLevelContents';
import { pickActiveLevel } from '@/data/level/levelGate';
import { listKnownItemIds } from '@/data/user/itemStudyStatusRepository';
import { getSrsStatesForItems } from '@/data/user/srsStateRepository';
import { useSync } from '@/providers/SyncProvider';

const WIDE_MAX_WIDTH = 1100;
const WIDE_SUMMARY_WIDTH = 320;

type LevelRow =
  | { kind: 'item'; item: CurriculumListItem }
  | { kind: 'passage'; passage: PassageListItem };

type LevelSection = {
  category: LevelProgressCategory;
  title: string;
  data: LevelRow[];
};

function firstParam(value: string | string[] | undefined): string | null {
  if (Array.isArray(value)) return value[0] ?? null;
  return value ?? null;
}

/** An integer 1..max, or null for anything else (non-numeric, 0, negative, too large). */
function parseLevel(raw: string | null, maxLevel: number): number | null {
  if (raw === null || !/^\d+$/.test(raw)) return null;
  const value = Number(raw);
  return value >= 1 && value <= maxLevel ? value : null;
}

export default function LevelDetailScreen() {
  const { curriculumDb, userDb } = useDatabase();
  const params = useLocalSearchParams<{ level?: string | string[] }>();
  const level = parseLevel(firstParam(params.level), getMaxLevel(curriculumDb));
  const wide = useWideLayout();
  const { levels, activeLevel, completedLevels, jlptRows, isLoading, refetch } =
    useAllLevelsProgress();
  const { itemsByType, passages } = useLevelContents(level);
  const { appliedVersion } = useSync();

  useFocusEffect(
    useCallback(() => {
      refetch();
      // eslint-disable-next-line react-hooks/exhaustive-deps -- appliedVersion is an explicit reload trigger
    }, [refetch, appliedVersion]),
  );

  const summary = level === null ? undefined : levels.find((entry) => entry.level === level);

  const handleMakeActive = useCallback(() => {
    if (level === null) return;
    const result = pickActiveLevel(curriculumDb, userDb, level);
    if (result.ok) refetch();
  }, [curriculumDb, userDb, level, refetch]);

  const sections = useMemo<LevelSection[]>(
    () =>
      LEVEL_CATEGORY_ORDER.map((category) => {
        const data: LevelRow[] =
          category === 'passage'
            ? passages.map((passage) => ({ kind: 'passage', passage }))
            : itemsByType[category].map((item) => ({ kind: 'item', item }));
        return {
          category,
          title: `${LEVEL_CATEGORY_LABELS[category]} · ${data.length}`,
          data,
        };
      }),
    [itemsByType, passages],
  );

  // Data is still loading: show nothing rather than flashing "not found". Once a level's summary
  // is in hand, a refetch (focus, Make active) keeps showing it.
  if (isLoading && summary === undefined) {
    return <View className="flex-1 bg-background" />;
  }

  if (level === null || summary === undefined) {
    return (
      <View className="flex-1 bg-background">
        <ScreenHeader
          title="Level"
          backAccessibilityLabel="Back to Levels"
          backTestID="level-detail-back"
        />
        <View testID="level-detail-not-found" className="items-center p-space-xl">
          <Text className="text-body font-ui-semibold text-secondary">Level not found</Text>
        </View>
      </View>
    );
  }

  const jlptLabel = jlptLabelForLevel(jlptRows, level);
  const state = levelState(level, activeLevel ?? 1, completedLevels);
  const canMakeActive = state !== 'completed' && state !== 'active';
  // Read on every render so a refetch (focus, sync) also refreshes the stages; batched queries.
  const itemIds = Object.values(itemsByType).flatMap((items) => items.map((item) => item.id));
  const stateByItemId = getSrsStatesForItems(userDb, itemIds);
  const knownIds = listKnownItemIds(userDb, itemIds);

  const summaryBlock = (
    <LevelDetailSummary
      level={level}
      jlptLabel={jlptLabel}
      state={state}
      perCategory={summary.perCategory}
      overallPercent={summary.overallPercent}
      onMakeActive={canMakeActive ? handleMakeActive : undefined}
      testID="level-detail-summary"
    />
  );

  const list = (
    <SectionList<LevelRow, LevelSection>
      sections={sections}
      keyExtractor={(row) => (row.kind === 'item' ? `item-${row.item.id}` : `passage-${row.passage.id}`)}
      ListHeaderComponent={wide ? null : <View className="pb-space-md">{summaryBlock}</View>}
      contentContainerStyle={{
        paddingHorizontal: Spacing.four,
        paddingTop: Spacing.three,
        paddingBottom: Spacing.five,
      }}
      stickySectionHeadersEnabled={false}
      // A tall desktop window shows far more than the default 10 rows at once.
      initialNumToRender={40}
      renderSectionHeader={({ section }) => (
        <Text
          testID={`level-detail-section-${section.category}`}
          accessibilityRole="header"
          className="bg-background pb-space-xs pt-space-md text-body-sm font-ui-bold text-secondary">
          {section.title}
        </Text>
      )}
      renderItem={({ item: row }) => {
        if (row.kind === 'item') {
          // Burning also marks an item known, so Burned wins; otherwise a known item is never
          // reviewed, so "Known" wins over any stage it still has.
          const srsStage = stateByItemId.get(row.item.id)?.srsStageLabel;
          const known = srsStage !== 'burned' && knownIds.has(row.item.id);
          const stage = known ? undefined : srsStage;
          const statusLabel = known ? 'Known' : stage ? undefined : 'Not started';
          return (
            <ContentListRow
              rowType={row.item.itemType}
              glyph={row.item.primaryForm}
              title={row.item.meaning}
              caption={LEVEL_CATEGORY_LABELS[row.item.itemType]}
              trailing={
                stage ? (
                  <SRSStagePill stage={stage} testID={`level-detail-item-${row.item.id}-stage`} />
                ) : undefined
              }
              trailingLabel={statusLabel}
              trailingTestID={`level-detail-item-${row.item.id}-status`}
              dimmed={known || stage === 'burned'}
              onPress={() =>
                router.push({
                  pathname: '/item/[id]',
                  params: { id: row.item.id },
                } as Href)
              }
              accessibilityLabel={`${LEVEL_CATEGORY_LABELS[row.item.itemType]}: ${row.item.primaryForm}, ${row.item.meaning}, ${stage ?? statusLabel?.toLowerCase()}`}
              testID={`level-detail-item-${row.item.id}`}
            />
          );
        }
        return (
          <ContentListRow
            rowType="passage"
            title={row.passage.title}
            caption={`${row.passage.questionCount} questions`}
            onPress={() =>
              router.push({
                pathname: '/passage/[id]',
                params: { id: row.passage.id },
              } as Href)
            }
            accessibilityLabel={`Passage: ${row.passage.title}, ${row.passage.questionCount} questions`}
            testID={`level-detail-passage-${row.passage.id}`}
          />
        );
      }}
    />
  );

  return (
    <View className="flex-1 bg-background">
      <ScreenHeader
        title={`Level ${level} · ${jlptLabel}`}
        backAccessibilityLabel="Back to Levels"
        backTestID="level-detail-back"
      />
      {wide ? (
        <View
          className="flex-1 flex-row gap-space-lg px-space-lg pt-space-md"
          style={{ alignSelf: 'center', maxWidth: WIDE_MAX_WIDTH, width: '100%' }}>
          <View style={{ width: WIDE_SUMMARY_WIDTH }}>{summaryBlock}</View>
          <View className="flex-1">{list}</View>
        </View>
      ) : (
        <View
          className="flex-1"
          style={{ alignSelf: 'center', maxWidth: MaxContentWidth, width: '100%' }}>
          {list}
        </View>
      )}
    </View>
  );
}

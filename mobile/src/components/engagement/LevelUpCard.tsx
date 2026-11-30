import { Modal, Text, View } from 'react-native';

import { Button } from '@/components/common/Button';
import type { ItemType } from '@/data/curriculum/itemRepository';
import type { JlptEquivalenceRow } from '@/data/curriculum/levelRepository';

type LevelUpCardProps = {
  /** The completed level. */
  level: number;
  /** Where lessons now come from; null after the last level. */
  nextLevel: number | null;
  nextCounts: Record<ItemType, number> | null;
  /** JLPT rows whose last level was passed with this card (display only). */
  passedRanges: readonly JlptEquivalenceRow['jlpt'][];
  onDismiss: () => void;
};

const COUNT_ROWS: { type: ItemType; label: string; dot: string }[] = [
  { type: 'radical', label: 'radicals', dot: 'bg-content-radical' },
  { type: 'kanji', label: 'kanji', dot: 'bg-content-kanji' },
  { type: 'vocabulary', label: 'words', dot: 'bg-content-vocabulary' },
  { type: 'grammar', label: 'grammar points', dot: 'bg-content-grammar' },
];

/** The full-screen level-up moment on the next Home visit after a completion (spec §7.4). */
export function LevelUpCard({
  level,
  nextLevel,
  nextCounts,
  passedRanges,
  onDismiss,
}: LevelUpCardProps) {
  return (
    <Modal visible animationType="fade" onRequestClose={onDismiss}>
      <View
        accessibilityViewIsModal
        testID="level-up-card"
        className="flex-1 items-center justify-center bg-background px-space-lg">
        <View className="w-full max-w-lg items-center gap-space-md rounded-radius-xl bg-surface p-space-lg shadow-e2">
          <View className="h-24 w-24 items-center justify-center rounded-radius-full bg-brand-soft">
            <Text className="text-display font-jp-hero-bold text-brand-text">{level}</Text>
          </View>
          <Text
            accessibilityRole="header"
            className="text-center text-title-lg font-ui-extrabold text-primary">
            {`Level ${level} complete`}
          </Text>
          {passedRanges.map((range) => (
            <Text key={range} className="text-center text-body font-ui-bold text-brand-text">
              {`You have passed the ${range} range`}
            </Text>
          ))}
          {nextLevel !== null && nextCounts !== null ? (
            <View className="w-full gap-space-xs">
              <Text className="text-body-sm font-ui-bold text-secondary">
                {`Level ${nextLevel} brings`}
              </Text>
              {COUNT_ROWS.map((row) => (
                <View key={row.type} className="flex-row items-center gap-space-xs">
                  <View className={`h-[7px] w-[7px] rounded-radius-full ${row.dot}`} />
                  <Text className="text-body-sm font-ui-semibold text-secondary">
                    {`${nextCounts[row.type]} ${row.label}`}
                  </Text>
                </View>
              ))}
            </View>
          ) : null}
          <Button
            label="Continue"
            onPress={onDismiss}
            accessibilityLabel={`Close the level ${level} complete card`}
            testID="level-up-dismiss"
            className="w-full"
          />
        </View>
      </View>
    </Modal>
  );
}

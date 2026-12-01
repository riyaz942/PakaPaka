import { Modal, Text, View } from 'react-native';

import { Button } from '@/components/common/Button';

type LevelChangeNoticeProps = {
  /** The top level in the installed curriculum. */
  maxLevel: number;
  /** The learner's level after the conversion. */
  startLevel: number;
  /** The JLPT range lines from `jlptRangeLines`. Display text only; empty hides the group. */
  rangeLines: readonly string[];
  onDismiss: () => void;
};

/** The one-time notice for a learner converted from the JLPT levels. Shown on Home before the level-up card. */
export function LevelChangeNotice({
  maxLevel,
  startLevel,
  rangeLines,
  onDismiss,
}: LevelChangeNoticeProps) {
  return (
    <Modal visible animationType="fade" onRequestClose={onDismiss}>
      <View
        accessibilityViewIsModal
        testID="level-change-notice"
        className="flex-1 items-center justify-center bg-background px-space-lg">
        <View className="w-full max-w-lg gap-space-md rounded-radius-xl bg-surface p-space-lg shadow-e2">
          <Text
            accessibilityRole="header"
            className="text-center text-title-lg font-ui-semibold text-primary">
            Levels have changed
          </Text>
          <Text className="text-body text-secondary">
            {`We moved from JLPT levels to our own numbered levels, 1–${maxLevel}, like WaniKani.`}
          </Text>
          <Text className="text-body text-secondary">
            Each level teaches radicals, then kanji, then vocabulary, with grammar and reading in the
            same level.
          </Text>
          {rangeLines.length > 0 ? (
            <View className="gap-space-xs">
              <Text className="text-body-sm font-ui-semibold text-secondary">JLPT is still a guide:</Text>
              {rangeLines.map((line) => (
                <Text key={line} className="text-body-sm font-ui-semibold text-secondary">
                  {line}
                </Text>
              ))}
            </View>
          ) : null}
          <Text className="text-body text-secondary">
            Each item page shows its level and JLPT range.
          </Text>
          <Text className="text-body font-ui-semibold text-brand-text">
            {`Your progress is kept. You start at Level ${startLevel}.`}
          </Text>
          <Button
            label="Got it"
            onPress={onDismiss}
            accessibilityLabel="Close the levels have changed notice"
            testID="level-change-notice-dismiss"
            className="w-full"
          />
        </View>
      </View>
    </Modal>
  );
}

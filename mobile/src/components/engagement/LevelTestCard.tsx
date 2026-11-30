import { ActionCard } from '@/components/engagement/ActionCard';
import { LEVEL_TEST_PASSAGES } from '@/core/level/levelState';

type LevelTestCardProps = {
  level: number;
  /** Passages of the level. */
  passageCount: number;
  passedCount: number;
  onPress: () => void;
};

/** Home's "Level test" card, next to Learn (spec §7.4). */
export function LevelTestCard({ level, passageCount, passedCount, onPress }: LevelTestCardProps) {
  const copy = `Level ${level} test — pass ${LEVEL_TEST_PASSAGES} of these ${passageCount} passages. ${passedCount} passed.`;
  return (
    <ActionCard
      title="Level test"
      subtitle={copy}
      glyph="試"
      onPress={onPress}
      accessibilityLabel={copy}
      testID="home-level-test-card"
    />
  );
}

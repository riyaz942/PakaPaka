import { fireEvent, render, screen } from '@testing-library/react-native';

import { LevelUpCard } from './LevelUpCard';

const NEXT_COUNTS = { radical: 4, kanji: 30, vocabulary: 52, grammar: 6 };

describe('LevelUpCard', () => {
  it('names the completed level and counts the next level’s new items', () => {
    render(
      <LevelUpCard
        level={5}
        nextLevel={6}
        nextCounts={NEXT_COUNTS}
        passedRanges={[]}
        onDismiss={() => {}}
      />,
    );

    expect(screen.getByText('Level 5 complete')).toBeTruthy();
    expect(screen.getByText('Level 6 brings')).toBeTruthy();
    expect(screen.getByText('4 radicals')).toBeTruthy();
    expect(screen.getByText('30 kanji')).toBeTruthy();
    expect(screen.getByText('52 words')).toBeTruthy();
    expect(screen.getByText('6 grammar points')).toBeTruthy();
    expect(screen.queryByText(/You have passed the/)).toBeNull();
  });

  it('says the learner has passed a JLPT range when the level crosses one', () => {
    render(
      <LevelUpCard
        level={8}
        nextLevel={9}
        nextCounts={NEXT_COUNTS}
        passedRanges={['N5']}
        onDismiss={() => {}}
      />,
    );
    expect(screen.getByText('You have passed the N5 range')).toBeTruthy();
  });

  it('shows no next-level counts after the last level', () => {
    render(
      <LevelUpCard level={60} nextLevel={null} nextCounts={null} passedRanges={[]} onDismiss={() => {}} />,
    );
    expect(screen.getByText('Level 60 complete')).toBeTruthy();
    expect(screen.queryByText(/brings/)).toBeNull();
  });

  it('dismisses from a labelled button', () => {
    const onDismiss = jest.fn();
    render(
      <LevelUpCard level={5} nextLevel={6} nextCounts={NEXT_COUNTS} passedRanges={[]} onDismiss={onDismiss} />,
    );
    fireEvent.press(screen.getByRole('button', { name: 'Close the level 5 complete card' }));
    expect(onDismiss).toHaveBeenCalled();
  });
});

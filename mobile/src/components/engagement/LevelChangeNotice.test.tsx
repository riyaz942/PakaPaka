import { fireEvent, render, screen } from '@testing-library/react-native';

import { LevelChangeNotice } from './LevelChangeNotice';

const RANGE_LINES = ['Levels 1–16: N5 range', 'Levels 17–22: N4 range', 'Levels 23–60: beyond N4'];

describe('LevelChangeNotice', () => {
  it('says the levels changed, shows the ranges and the start level', () => {
    render(
      <LevelChangeNotice maxLevel={60} startLevel={5} rangeLines={RANGE_LINES} onDismiss={() => {}} />,
    );

    expect(screen.getByText('Levels have changed')).toBeTruthy();
    expect(
      screen.getByText('We moved from JLPT levels to our own numbered levels, 1–60, like WaniKani.'),
    ).toBeTruthy();
    expect(
      screen.getByText(
        'Each level teaches radicals, then kanji, then vocabulary, with grammar and reading in the same level.',
      ),
    ).toBeTruthy();
    expect(screen.getByText('JLPT is still a guide:')).toBeTruthy();
    for (const line of RANGE_LINES) expect(screen.getByText(line)).toBeTruthy();
    expect(screen.getByText('Each item page shows its level and JLPT range.')).toBeTruthy();
    expect(screen.getByText('Your progress is kept. You start at Level 5.')).toBeTruthy();
  });

  it('shows no range text when there are no ranges, and the rest stays', () => {
    render(<LevelChangeNotice maxLevel={60} startLevel={1} rangeLines={[]} onDismiss={() => {}} />);

    expect(screen.queryByText('JLPT is still a guide:')).toBeNull();
    expect(screen.getByText('Levels have changed')).toBeTruthy();
    expect(screen.getByText('Your progress is kept. You start at Level 1.')).toBeTruthy();
  });

  it('dismisses from a labelled button', () => {
    const onDismiss = jest.fn();
    render(
      <LevelChangeNotice maxLevel={60} startLevel={5} rangeLines={RANGE_LINES} onDismiss={onDismiss} />,
    );

    fireEvent.press(screen.getByRole('button', { name: 'Close the levels have changed notice' }));

    expect(onDismiss).toHaveBeenCalledTimes(1);
  });
});

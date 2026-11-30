import { fireEvent, render, screen } from '@testing-library/react-native';

import { LevelOverviewCard } from './LevelOverviewCard';

const PER_CATEGORY = {
  radical: { started: 20, total: 25 },
  kanji: { started: 10, total: 32 },
  vocabulary: { started: 15, total: 41 },
  grammar: { started: 4, total: 16 },
  passage: { started: 1, total: 3 },
};

describe('LevelOverviewCard', () => {
  it('renders the level, its JLPT label and its four item category counts, without passages', () => {
    render(
      <LevelOverviewCard
        level={4}
        jlptLabel="N5 range"
        state="not_started"
        perCategory={PER_CATEGORY}
        overallPercent={42}
        onOpen={() => {}}
      />,
    );

    expect(screen.getByText('Level 4 · N5 range')).toBeTruthy();
    expect(screen.getByText('Radicals')).toBeTruthy();
    expect(screen.getByText('20/25')).toBeTruthy();
    expect(screen.getByText('10/32')).toBeTruthy();
    expect(screen.getByText('15/41')).toBeTruthy();
    expect(screen.getByText('4/16')).toBeTruthy();
    expect(screen.queryByText('Passages')).toBeNull();
    expect(screen.queryByText('1/3')).toBeNull();
  });

  it.each([
    ['active', 'Active'],
    ['completed', 'Completed'],
    ['skipped', 'Skipped'],
    ['not_started', 'Not started'],
  ] as const)('shows the %s state as "%s"', (state, label) => {
    render(
      <LevelOverviewCard
        level={4}
        jlptLabel="N5 range"
        state={state}
        perCategory={PER_CATEGORY}
        overallPercent={42}
        onOpen={() => {}}
      />,
    );
    expect(screen.getByText(label)).toBeTruthy();
  });

  it('a completed row is pressable and calls onOpen with its level', () => {
    const onOpen = jest.fn();
    render(
      <LevelOverviewCard
        level={3}
        jlptLabel="N5 range"
        state="completed"
        perCategory={PER_CATEGORY}
        overallPercent={100}
        onOpen={onOpen}
        testID="levels-card-3"
      />,
    );

    const row = screen.getByTestId('levels-card-3');
    expect(row.props.accessibilityState).not.toEqual(expect.objectContaining({ disabled: true }));
    fireEvent.press(row);
    expect(onOpen).toHaveBeenCalledTimes(1);
    expect(onOpen).toHaveBeenCalledWith(3);
  });

  it.each(['active', 'completed', 'skipped', 'not_started'] as const)(
    'every state calls onOpen with its level (%s)',
    (state) => {
      const onOpen = jest.fn();
      render(
        <LevelOverviewCard
          level={5}
          jlptLabel="N5 range"
          state={state}
          perCategory={PER_CATEGORY}
          overallPercent={10}
          onOpen={onOpen}
          testID="levels-card-5"
        />,
      );

      const row = screen.getByTestId('levels-card-5');
      expect(row.props.accessibilityHint).toBe('Opens this level');
      fireEvent.press(row);
      expect(onOpen).toHaveBeenCalledWith(5);
    },
  );

  it('exposes a progressbar with the composed accessibility value', () => {
    render(
      <LevelOverviewCard
        level={4}
        jlptLabel="N5 range"
        state="active"
        perCategory={PER_CATEGORY}
        overallPercent={42}
        onOpen={() => {}}
      />,
    );

    const bar = screen.getByLabelText(/Level 4 progress 42 percent\./);
    expect(bar.props.accessibilityValue).toEqual({ min: 0, max: 100, now: 42 });
  });
});

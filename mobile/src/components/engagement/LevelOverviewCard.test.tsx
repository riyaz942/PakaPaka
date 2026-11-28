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
  it('renders the level, its JLPT label and all five category counts', () => {
    render(
      <LevelOverviewCard
        level={4}
        jlptLabel="N5 range"
        state="not_started"
        perCategory={PER_CATEGORY}
        overallPercent={42}
        onPick={() => {}}
      />,
    );

    expect(screen.getByText('Level 4 · N5 range')).toBeTruthy();
    expect(screen.getByText('Radicals')).toBeTruthy();
    expect(screen.getByText('20/25')).toBeTruthy();
    expect(screen.getByText('10/32')).toBeTruthy();
    expect(screen.getByText('15/41')).toBeTruthy();
    expect(screen.getByText('4/16')).toBeTruthy();
    expect(screen.getByText('1/3')).toBeTruthy();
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
        onPick={() => {}}
      />,
    );
    expect(screen.getByText(label)).toBeTruthy();
  });

  it('a completed row is disabled and does not call onPick', () => {
    const onPick = jest.fn();
    render(
      <LevelOverviewCard
        level={3}
        jlptLabel="N5 range"
        state="completed"
        perCategory={PER_CATEGORY}
        overallPercent={100}
        onPick={onPick}
        testID="levels-card-3"
      />,
    );

    const row = screen.getByTestId('levels-card-3');
    expect(row.props.accessibilityState).toEqual(expect.objectContaining({ disabled: true }));
    fireEvent.press(row);
    expect(onPick).not.toHaveBeenCalled();
  });

  it('a skipped row is a button that calls onPick with its level', () => {
    const onPick = jest.fn();
    render(
      <LevelOverviewCard
        level={5}
        jlptLabel="N5 range"
        state="skipped"
        perCategory={PER_CATEGORY}
        overallPercent={10}
        onPick={onPick}
        testID="levels-card-5"
      />,
    );

    const row = screen.getByRole('button', { name: /Level 5, N5 range, skipped/ });
    expect(row.props.accessibilityState).toEqual(expect.objectContaining({ disabled: false }));
    fireEvent.press(screen.getByTestId('levels-card-5'));
    expect(onPick).toHaveBeenCalledWith(5);
  });

  it('exposes a progressbar with the composed accessibility value', () => {
    render(
      <LevelOverviewCard
        level={4}
        jlptLabel="N5 range"
        state="active"
        perCategory={PER_CATEGORY}
        overallPercent={42}
        onPick={() => {}}
      />,
    );

    const bar = screen.getByLabelText(/Level 4 progress 42 percent\./);
    expect(bar.props.accessibilityValue).toEqual({ min: 0, max: 100, now: 42 });
  });
});

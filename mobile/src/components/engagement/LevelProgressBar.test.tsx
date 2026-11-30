import { render, screen } from '@testing-library/react-native';

import { LevelProgressBar } from './LevelProgressBar';

// Reduced motion draws the rings and bars at their final value at once.
jest.mock('@/data/hooks/useReducedMotion', () => ({
  useReducedMotion: () => ({ reducedMotion: true }),
}));

const BASE_PROPS = {
  level: 4,
  jlptLabel: 'N5 range',
  perType: {
    kanji: { started: 10, total: 32 },
    vocabulary: { started: 15, total: 41 },
    grammar: { started: 4, total: 16 },
  },
  overallPercent: 29,
};

describe('LevelProgressBar', () => {
  it('renders level label, counts, and percent', () => {
    render(<LevelProgressBar {...BASE_PROPS} />);

    expect(screen.getByText('Level 4 · N5 range')).toBeTruthy();
    expect(screen.getByText('Kanji 10/32')).toBeTruthy();
    expect(screen.getByText('Grammar 4/16')).toBeTruthy();
    expect(screen.getByText('Vocab 15/41')).toBeTruthy();
  });

  it('exposes progressbar accessibility value matching overallPercent', () => {
    render(<LevelProgressBar {...BASE_PROPS} />);

    const bar = screen.getByLabelText('Level 4 progress 29 percent. Kanji 10 of 32, Vocab 15 of 41, Grammar 4 of 16');
    expect(bar.props.accessibilityValue).toEqual({ min: 0, max: 100, now: 29 });
  });
});

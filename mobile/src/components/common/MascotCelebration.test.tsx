import { render, screen } from '@testing-library/react-native';

import { MascotCelebration } from './MascotCelebration';

let mockReducedMotion = false;
jest.mock('@/data/hooks/useReducedMotion', () => ({
  useReducedMotion: () => ({ reducedMotion: mockReducedMotion }),
}));

describe('MascotCelebration', () => {
  it('plays the Alpi Lottie with a confetti burst', () => {
    mockReducedMotion = false;
    const { toJSON } = render(<MascotCelebration pose="review-complete" />);

    expect(screen.getByLabelText('Alpi the alpaca cheering')).toBeTruthy();
    expect(screen.getByTestId('mock-lottie-view')).toBeTruthy();
    expect(JSON.stringify(toJSON())).toContain('bg-content-kanji');
  });

  it('shows the still pose with no confetti under reduced motion', () => {
    mockReducedMotion = true;
    const { toJSON } = render(<MascotCelebration pose="goal-achieved" />);

    expect(screen.getByLabelText('Alpi the alpaca cheering')).toBeTruthy();
    expect(screen.queryByTestId('mock-lottie-view')).toBeNull();
    expect(JSON.stringify(toJSON())).not.toContain('bg-content-kanji');
  });
});

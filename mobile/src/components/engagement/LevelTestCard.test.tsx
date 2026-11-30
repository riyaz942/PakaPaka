import { fireEvent, render, screen } from '@testing-library/react-native';

import { LevelTestCard } from './LevelTestCard';

// PressableScale reads the reduced-motion preference from the user database.
jest.mock('@/data/hooks/useReducedMotion', () => ({
  useReducedMotion: () => ({ reducedMotion: true }),
}));

describe('LevelTestCard', () => {
  it('shows the fixed level test copy (spec §7.4)', () => {
    render(<LevelTestCard level={4} passageCount={3} passedCount={1} onPress={() => {}} />);
    expect(screen.getByText('Level 4 test — pass 2 of these 3 passages. 1 passed.')).toBeTruthy();
  });

  it('is a labelled button that opens the test', () => {
    const onPress = jest.fn();
    render(<LevelTestCard level={4} passageCount={3} passedCount={0} onPress={onPress} />);

    const card = screen.getByRole('button', {
      name: 'Level 4 test — pass 2 of these 3 passages. 0 passed.',
    });
    fireEvent.press(card);
    expect(onPress).toHaveBeenCalled();
  });
});

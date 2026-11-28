import { fireEvent, render, screen } from '@testing-library/react-native';

import { LevelPicker } from './LevelPicker';

describe('LevelPicker', () => {
  it('shows one radio per level with its label', () => {
    render(
      <LevelPicker
        levels={[1, 11, 21]}
        selectedLevel={11}
        onSelect={() => {}}
        labelForLevel={(level) => `Level ${level}`}
      />,
    );

    expect(screen.getByText('Level 1')).toBeTruthy();
    const selected = screen.getByRole('radio', { name: 'Level 11' });
    expect(selected.props.accessibilityState).toEqual(
      expect.objectContaining({ selected: true, checked: true, disabled: false }),
    );
  });

  it('calls onSelect with the level number', () => {
    const onSelect = jest.fn();
    render(<LevelPicker levels={[1, 11]} selectedLevel={null} onSelect={onSelect} />);
    fireEvent.press(screen.getByTestId('level-option-11'));
    expect(onSelect).toHaveBeenCalledWith(11);
  });

  it('a disabled level does not call onSelect', () => {
    const onSelect = jest.fn();
    render(
      <LevelPicker levels={[1, 11]} selectedLevel={1} onSelect={onSelect} disabledLevels={[11]} />,
    );
    const option = screen.getByTestId('level-option-11');
    expect(option.props.accessibilityState).toEqual(expect.objectContaining({ disabled: true }));
    fireEvent.press(option);
    expect(onSelect).not.toHaveBeenCalled();
  });
});

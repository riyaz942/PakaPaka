import { render, screen } from '@testing-library/react-native';

import { SectionStepper } from './SectionStepper';

const SECTIONS = ['Intro', 'Mnemonic', 'Examples'] as const;

describe('SectionStepper', () => {
  it('raises the active segment on a neutral surface and leaves the rest flat', () => {
    render(<SectionStepper sections={SECTIONS} activeIndex={1} testID="stepper" />);

    expect(screen.getByTestId('stepper-1').props.className).toContain('bg-surface-elevated');
    expect(screen.getByTestId('stepper-0').props.className).not.toContain('bg-surface-elevated');
    expect(screen.getByText('Mnemonic').props.className).toContain('text-primary');
    expect(screen.getByText('Intro').props.className).toContain('text-muted');
  });

  it('announces position rather than making a screen reader walk three pills', () => {
    render(<SectionStepper sections={SECTIONS} activeIndex={2} />);
    expect(screen.getByLabelText('Section 3 of 3: Examples')).toBeTruthy();
  });
});

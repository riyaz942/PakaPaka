import { fireEvent, render, screen } from '@testing-library/react-native';
import React from 'react';

import { ClearProgressSheet } from './ClearProgressSheet';

const SIGNED_IN_LINE =
  'Your synced copy will be erased too, and your other devices will be cleared the next time they sync. If you are offline now, your synced copy is erased the next time this device syncs.';

const baseProps = {
  visible: true,
  signedIn: false,
  busy: false,
  error: null as string | null,
  onConfirm: jest.fn(),
  onCancel: jest.fn(),
};

function typePhrase(text: string) {
  fireEvent.changeText(screen.getByTestId('clear-progress-input'), text);
}

describe('ClearProgressSheet', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  it('shows the title, the warning and a labelled input', () => {
    render(<ClearProgressSheet {...baseProps} />);

    expect(screen.getByText('Clear progress?')).toBeTruthy();
    expect(
      screen.getByText(
        'This erases all your progress on this device. You cannot undo it. Back up first if you want to keep it.',
      ),
    ).toBeTruthy();
    expect(screen.getByLabelText('Type clear my progress to confirm')).toBeTruthy();
  });

  it('hides the synced-copy line when signed out', () => {
    render(<ClearProgressSheet {...baseProps} signedIn={false} />);

    expect(screen.queryByText(/Your synced copy will be erased too/)).toBeNull();
  });

  it('shows the synced-copy line when signed in', () => {
    render(<ClearProgressSheet {...baseProps} signedIn />);

    expect(screen.getByText(SIGNED_IN_LINE)).toBeTruthy();
  });

  it('keeps confirm disabled until the phrase matches, then calls onConfirm once', () => {
    const onConfirm = jest.fn();
    render(<ClearProgressSheet {...baseProps} onConfirm={onConfirm} />);

    fireEvent.press(screen.getByTestId('clear-progress-confirm'));
    expect(onConfirm).not.toHaveBeenCalled();

    typePhrase('clear my progres');
    fireEvent.press(screen.getByTestId('clear-progress-confirm'));
    expect(onConfirm).not.toHaveBeenCalled();

    typePhrase('  Clear My Progress ');
    fireEvent.press(screen.getByTestId('clear-progress-confirm'));
    expect(onConfirm).toHaveBeenCalledTimes(1);
  });

  it('disables both buttons and says "Clearing…" while busy', () => {
    const onConfirm = jest.fn();
    const onCancel = jest.fn();
    render(<ClearProgressSheet {...baseProps} busy onConfirm={onConfirm} onCancel={onCancel} />);

    typePhrase('clear my progress');
    expect(screen.getByText('Clearing…')).toBeTruthy();
    fireEvent.press(screen.getByTestId('clear-progress-confirm'));
    fireEvent.press(screen.getByTestId('clear-progress-cancel'));
    expect(onConfirm).not.toHaveBeenCalled();
    expect(onCancel).not.toHaveBeenCalled();
  });

  it('shows the error text', () => {
    render(<ClearProgressSheet {...baseProps} error="x" />);

    expect(screen.getByText('x')).toBeTruthy();
  });

  it('calls onCancel from the cancel button', () => {
    const onCancel = jest.fn();
    render(<ClearProgressSheet {...baseProps} onCancel={onCancel} />);

    fireEvent.press(screen.getByTestId('clear-progress-cancel'));
    expect(onCancel).toHaveBeenCalledTimes(1);
  });

  it('shows an empty input after the sheet closes and opens again', () => {
    const { rerender } = render(<ClearProgressSheet {...baseProps} />);
    typePhrase('clear my progress');
    expect(screen.getByTestId('clear-progress-input').props.value).toBe('clear my progress');

    rerender(<ClearProgressSheet {...baseProps} visible={false} />);
    rerender(<ClearProgressSheet {...baseProps} visible />);

    expect(screen.getByTestId('clear-progress-input').props.value).toBe('');
  });
});

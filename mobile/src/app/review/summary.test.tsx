import { act, fireEvent, render, screen } from '@testing-library/react-native';
import { router } from 'expo-router';

import ReviewSummaryScreen, { CLIP_MS } from './summary';

const mockSessionSummary = {
  domainCounts: { radical: 0, kanji: 8, vocabulary: 5, grammar: 2 },
  itemsReviewed: 15,
  correctCount: 13,
  durationMs: 12 * 60_000,
  sessionEndAt: new Date('2026-06-29T12:00:00.000Z').getTime(),
  goalPercent: 120,
  goalDeltaPercent: 18,
  slipped: [] as { itemId: string; primaryForm: string; from: string; to: string }[],
};

let mockShadowModeEnabled = false;

jest.mock('expo-router', () => ({
  router: { dismissAll: jest.fn(), canDismiss: jest.fn(), replace: jest.fn() },
}));

let mockReducedMotion = true;
jest.mock('@/data/hooks/useReducedMotion', () => ({
  useReducedMotion: () => ({ reducedMotion: mockReducedMotion }),
}));

jest.mock('@/providers/ReviewSessionProvider', () => ({
  useReviewSession: () => ({ sessionSummary: mockSessionSummary }),
}));

jest.mock('@/data/hooks/useShadowMode', () => ({
  useShadowMode: () => ({ isEnabled: mockShadowModeEnabled }),
}));

describe('ReviewSummaryScreen', () => {
  beforeEach(() => {
    mockReducedMotion = true;
    mockShadowModeEnabled = false;
    mockSessionSummary.goalPercent = 120;
    mockSessionSummary.slipped = [];
  });

  it('shows the cards and Done only after Alpi finishes the clip', () => {
    mockReducedMotion = false;
    jest.useFakeTimers();
    render(<ReviewSummaryScreen />);

    expect(screen.getByText('Session complete')).toBeTruthy();
    expect(screen.queryByText('13 of 15 right the first time')).toBeNull();
    expect(screen.queryByLabelText('Done, return to home')).toBeNull();

    act(() => jest.advanceTimersByTime(CLIP_MS));
    expect(screen.getByText('13 of 15 right the first time')).toBeTruthy();
    expect(screen.getByLabelText('Done, return to home')).toBeTruthy();
    jest.useRealTimers();
  });

  it('never renders streak UI (R2 / UX-DR27)', () => {
    render(<ReviewSummaryScreen />);

    expect(screen.queryByTestId('streak-celebration')).toBeNull();
    expect(screen.queryByText(/day streak/)).toBeNull();
  });

  it('heads the screen with the session tally, no multi-app comparison', () => {
    render(<ReviewSummaryScreen />);

    expect(screen.getByText('Session complete')).toBeTruthy();
    expect(screen.getByText('15 reviews · 12 min')).toBeTruthy();
    expect(screen.queryByText(/separate apps/)).toBeNull();
  });

  it('offers no share action or share card', () => {
    render(<ReviewSummaryScreen />);

    expect(screen.queryByLabelText('Share session summary')).toBeNull();
    expect(screen.queryByTestId('post-session-share-card')).toBeNull();
  });

  it('shows overshoot goal state, never a streak row', () => {
    mockSessionSummary.goalPercent = 120;
    render(<ReviewSummaryScreen />);

    expect(screen.getByTestId('session-goal-state')).toHaveTextContent(
      /Goal met — \+20% overshoot/,
    );
  });

  it('shows calm partial-goal state when under 100%', () => {
    mockSessionSummary.goalPercent = 60;
    render(<ReviewSummaryScreen />);

    expect(screen.getByTestId('session-goal-state')).toHaveTextContent(
      /60% of today's goal/,
    );
  });

  it('shows first-try accuracy so retried items are not counted as correct', () => {
    render(<ReviewSummaryScreen />);

    expect(screen.getByText('13 of 15 right the first time')).toBeTruthy();
  });

  it('flags an item that slipped a stage in this session', () => {
    mockSessionSummary.slipped = [
      { itemId: '1', primaryForm: '七', from: 'guru', to: 'apprentice' },
    ];
    render(<ReviewSummaryScreen />);

    expect(screen.getByTestId('session-slipped-note')).toHaveTextContent(
      /七 slipped — queued sooner next time\./,
    );
  });

  it('renders exactly today behavior (no comparison block) when shadow mode is off', () => {
    render(<ReviewSummaryScreen />);

    expect(screen.queryByText('Shadow mode — compare your session')).toBeNull();
  });

  it('renders the comparison block when shadow mode is enabled and items were reviewed', () => {
    mockShadowModeEnabled = true;
    render(<ReviewSummaryScreen />);

    expect(screen.getByText('Shadow mode — compare your session')).toBeTruthy();
    expect(screen.getByText('Retention: 87%')).toBeTruthy();
  });

  it('does not render the comparison block when shadow mode is enabled but no items were reviewed', () => {
    mockShadowModeEnabled = true;
    mockSessionSummary.itemsReviewed = 0;
    mockSessionSummary.correctCount = 0;

    render(<ReviewSummaryScreen />);

    expect(screen.queryByText('Shadow mode — compare your session')).toBeNull();
    expect(screen.getByText('No items reviewed this session')).toBeTruthy();

    // restore for other tests
    mockSessionSummary.itemsReviewed = 15;
    mockSessionSummary.correctCount = 13;
  });
});

describe('ReviewSummaryScreen — Done button', () => {
  beforeEach(() => jest.clearAllMocks());

  it('dismisses the review stack when there is one to dismiss', () => {
    (router.canDismiss as jest.Mock).mockReturnValue(true);
    render(<ReviewSummaryScreen />);

    fireEvent.press(screen.getByLabelText('Done, return to home'));

    expect(router.dismissAll).toHaveBeenCalled();
    expect(router.replace).not.toHaveBeenCalled();
  });

  it('goes to the tab shell when the page was loaded directly (nothing to dismiss, e.g. a web reload)', () => {
    (router.canDismiss as jest.Mock).mockReturnValue(false);
    render(<ReviewSummaryScreen />);

    fireEvent.press(screen.getByLabelText('Done, return to home'));

    expect(router.dismissAll).not.toHaveBeenCalled();
    expect(router.replace).toHaveBeenCalledWith('/dashboard');
  });
});
